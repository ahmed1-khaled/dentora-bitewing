"""Rebuild the Bitewing validation figures from the committed JSON report.

Run from the repository root:
    python scripts/plot_bitewing_validation.py

This script only visualizes saved evaluation metrics. It does not train a model
or rerun inference over radiographs.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "reports" / "full-image-validation-v3-vs-v5.json"
ASSETS = ROOT / "assets"

NAVY = "#14243A"
BLUE = "#3267D6"
TEAL = "#0B9A8F"
INK = "#25344A"
MUTED = "#65758B"
GRID = "#E5EAF1"
PAPER = "#F5F7FB"
WHITE = "#FFFFFF"


def load_report(path: Path = REPORT_PATH) -> dict:
    if not path.is_file():
        raise FileNotFoundError(f"Validation report not found: {path}")
    report = json.loads(path.read_text(encoding="utf-8"))
    required = ("selected_champion_reference", "latest_trained_candidate")
    for key in required:
        evaluation = report.get(key, {}).get("evaluation", {})
        if not evaluation.get("confidence_metrics") or not evaluation.get("best_full_image_metrics"):
            raise ValueError(f"Missing evaluation metrics in report section: {key}")
    return report


def extract_model(report: dict, key: str, name: str, color: str) -> dict:
    evaluation = report[key]["evaluation"]
    pairs = sorted(
        ((float(t), float(m["f1"])) for t, m in evaluation["confidence_metrics"].items()),
        key=lambda item: item[0],
    )
    thresholds = np.asarray([p[0] for p in pairs], dtype=float)
    f1 = np.asarray([p[1] for p in pairs], dtype=float)
    if len(thresholds) < 2 or np.any(np.diff(thresholds) <= 0):
        raise ValueError(f"Invalid confidence thresholds in {key}")
    threshold = float(evaluation["best_validation_confidence"])
    if not np.any(np.isclose(thresholds, threshold)):
        raise ValueError(f"Selected threshold {threshold} is not present in {key}")
    return {
        "name": name, "color": color, "threshold": threshold,
        "thresholds": thresholds, "f1": f1,
        "best": evaluation["best_full_image_metrics"],
    }


def style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 11,
        "axes.titlesize": 14, "axes.titleweight": "bold",
        "axes.labelsize": 11, "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5, "text.color": INK,
        "axes.labelcolor": MUTED, "xtick.color": MUTED,
        "ytick.color": MUTED, "figure.facecolor": PAPER,
        "axes.facecolor": WHITE, "savefig.facecolor": PAPER,
        "svg.fonttype": "none",
    })


def header(fig: plt.Figure, title: str, subtitle: str) -> None:
    fig.text(.075, .945, "DENTORA  /  BITEWING MODEL EVALUATION",
             color=TEAL, fontsize=9, fontweight="bold", va="top")
    fig.text(.075, .895, title, color=NAVY, fontsize=21,
             fontweight="bold", va="top")
    fig.text(.075, .845, subtitle, color=MUTED, fontsize=10.5, va="top")


def save_threshold_figure(models: list[dict], report: dict) -> None:
    fig = plt.figure(figsize=(14.5, 8.2), facecolor=PAPER)
    images = report["latest_trained_candidate"]["evaluation"].get("images", 110)
    regions = report["latest_trained_candidate"]["evaluation"].get("ground_truth_caries_polygons", 492)
    header(fig, "F1 across confidence thresholds",
           f"Full-image, box-level validation  •  {images} radiographs  •  {regions} annotated caries regions")
    ax = fig.add_axes([.095, .19, .84, .59])

    for model in models:
        ax.plot(model["thresholds"], model["f1"], color=model["color"],
                linewidth=3, solid_capstyle="round", label=model["name"], zorder=3)
        ax.axvline(model["threshold"], color=model["color"], linewidth=1.3,
                   linestyle=(0, (4, 4)), alpha=.52, zorder=1)
        ax.scatter([model["threshold"]], [model["best"]["f1"]], s=118,
                   facecolor=WHITE, edgecolor=model["color"], linewidth=2.6, zorder=5)

    v3, v5 = models
    ax.annotate(
        f"V3 selected  ·  {v3['threshold']:.2f}\nF1 = {v3['best']['f1']:.3f}",
        xy=(v3["threshold"], v3["best"]["f1"]), xytext=(.105, .817),
        fontsize=9.5, color=BLUE, fontweight="bold",
        arrowprops={"arrowstyle": "-", "color": BLUE, "lw": 1.1},
        bbox={"boxstyle": "round,pad=.38", "fc": WHITE, "ec": "#D8E3F6", "lw": .8})
    ax.annotate(
        f"V5 experimental  ·  {v5['threshold']:.2f}\nF1 = {v5['best']['f1']:.3f}",
        xy=(v5["threshold"], v5["best"]["f1"]), xytext=(.285, .808),
        fontsize=9.5, color=TEAL, fontweight="bold",
        arrowprops={"arrowstyle": "-", "color": TEAL, "lw": 1.1},
        bbox={"boxstyle": "round,pad=.38", "fc": WHITE, "ec": "#CDEAE6", "lw": .8})

    # The x-limits explicitly include every saved threshold; this fixes the old clipping.
    ax.set_xlim(.05, .50)
    ax.set_ylim(.53, .84)
    ax.set_xticks(np.arange(.05, .501, .05))
    ax.set_yticks(np.arange(.55, .841, .05))
    ax.set_xlabel("Confidence threshold", labelpad=10)
    ax.set_ylabel("F1 score", labelpad=10)
    ax.grid(axis="y", color=GRID, linewidth=.9)
    ax.grid(axis="x", color=GRID, linewidth=.5, alpha=.55)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#D6DEE9")
    ax.tick_params(length=0, pad=7)
    ax.legend(loc="lower left", frameon=False, ncol=2,
              bbox_to_anchor=(0, -.19), fontsize=9.5)
    fig.text(.075, .065,
             "Thresholds were selected on this same development-validation split. "
             "This is not independent test or clinical-accuracy evidence.",
             color=MUTED, fontsize=8.8, va="bottom")
    fig.text(.925, .065, "SOURCE  ·  SAVED VALIDATION JSON", color=MUTED,
             fontsize=8, fontweight="bold", ha="right", va="bottom")
    fig.savefig(ASSETS / "bitewing-f1-thresholds.png", dpi=260,
                bbox_inches="tight", pad_inches=.22)
    fig.savefig(ASSETS / "bitewing-threshold-comparison.svg",
                bbox_inches="tight", pad_inches=.22)
    plt.close(fig)


def save_operating_figure(models: list[dict], report: dict) -> None:
    fig = plt.figure(figsize=(14.5, 8.2), facecolor=PAPER)
    images = report["latest_trained_candidate"]["evaluation"].get("images", 110)
    regions = report["latest_trained_candidate"]["evaluation"].get("ground_truth_caries_polygons", 492)
    header(fig, "Selected operating-point comparison",
           "V3 has the higher F1 and recall; V5 trades recall for slightly higher precision.")

    cards = [
        (.075, .22, str(images), "VALIDATION IMAGES"),
        (.315, .22, str(regions), "ANNOTATED REGIONS"),
        (.555, .17, f"{models[0]['best']['f1']:.3f}", "V3 SELECTED F1"),
        (.745, .18, f"{models[1]['best']['f1']:.3f}", "V5 EXPERIMENTAL F1"),
    ]
    for x, width, value, label in cards:
        fig.patches.append(plt.Rectangle((x, .705), width, .095,
                                         transform=fig.transFigure, facecolor=WHITE,
                                         edgecolor="#E3E9F2", linewidth=.9, zorder=0))
        fig.text(x + .015, .760, value, color=NAVY, fontsize=17,
                 fontweight="bold", va="center")
        fig.text(x + .015, .726, label, color=MUTED, fontsize=7.5,
                 fontweight="bold", va="center")

    ax = fig.add_axes([.09, .22, .48, .40])
    names = ["Precision", "Recall", "F1"]
    x = np.arange(3)
    width = .31
    for offset, model in zip((-width / 2, width / 2), models):
        values = [model["best"][key.lower()] for key in names]
        bars = ax.bar(x + offset, values, width, color=model["color"],
                      label=model["name"], zorder=3, linewidth=0)
        ax.bar_label(bars, labels=[f"{v:.1%}" for v in values],
                     padding=4, fontsize=8.5, color=INK, fontweight="bold")
    ax.set_xticks(x, names)
    ax.set_ylim(0, 1.08)
    ticks = np.arange(0, 1.01, .2)
    ax.set_yticks(ticks, [f"{v:.0%}" for v in ticks])
    ax.set_ylabel("Score", labelpad=8)
    ax.grid(axis="y", color=GRID, linewidth=.85, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#D6DEE9")
    ax.tick_params(length=0, pad=7)
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax.set_title("Metric scores at selected thresholds", loc="left",
                 pad=14, color=NAVY)

    ax2 = fig.add_axes([.635, .245, .29, .34])
    ax2.axis("off")
    ax2.set_title("Detection counts", loc="left", pad=14, color=NAVY)
    rows = [[m["name"], f"{m['threshold']:.2f}", str(m["best"]["tp"]),
             str(m["best"]["fp"]), str(m["best"]["fn"])] for m in models]
    table = ax2.table(cellText=rows, colLabels=["Checkpoint", "Conf.", "TP", "FP", "FN"],
                      cellLoc="center", colLoc="center", loc="center",
                      colWidths=[.31, .14, .13, .13, .13])
    table.auto_set_font_size(False)
    table.set_fontsize(8.8)
    table.scale(1, 2)
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor("#E2E8F0")
        cell.set_linewidth(.7)
        if row == 0:
            cell.set_facecolor("#EDF2F8")
            cell.set_text_props(color=NAVY, weight="bold")
        else:
            cell.set_facecolor(WHITE)
            cell.set_text_props(color=INK, weight="normal")
    table[(1, 0)].set_text_props(color=BLUE, weight="bold")
    table[(2, 0)].set_text_props(color=TEAL, weight="bold")

    fig.text(.635, .215,
             "TP: matched regions   •   FP: unmatched predictions   •   FN: missed labelled regions",
             color=MUTED, fontsize=7.7, va="top")
    fig.text(.075, .105,
             "V3: 402 TP / 121 FP / 90 FN     •     V5: 384 TP / 101 FP / 108 FN",
             color=INK, fontsize=9.2, fontweight="bold", va="center")
    fig.text(.075, .065,
             "Box-level full-image metrics from a segmentation model using greedy centroid-in-box matching. "
             "Thresholds were selected on the same development-validation split.",
             color=MUTED, fontsize=8.1, va="bottom")
    fig.savefig(ASSETS / "bitewing-operating-point-comparison.png", dpi=260,
                bbox_inches="tight", pad_inches=.22)
    fig.savefig(ASSETS / "bitewing-operating-point-comparison.svg",
                bbox_inches="tight", pad_inches=.22)
    plt.close(fig)


def generate_charts(repo_root: Path = ROOT) -> dict[str, Path]:
    global REPORT_PATH, ASSETS
    repo_root = Path(repo_root)
    REPORT_PATH = repo_root / "reports" / "full-image-validation-v3-vs-v5.json"
    ASSETS = repo_root / "assets"
    ASSETS.mkdir(parents=True, exist_ok=True)
    report = load_report(REPORT_PATH)
    models = [
        extract_model(report, "selected_champion_reference", "V3 · selected", BLUE),
        extract_model(report, "latest_trained_candidate", "V5 · experimental", TEAL),
    ]
    style()
    save_threshold_figure(models, report)
    save_operating_figure(models, report)
    return {
        "threshold_png": ASSETS / "bitewing-f1-thresholds.png",
        "threshold_svg": ASSETS / "bitewing-threshold-comparison.svg",
        "operating_point_png": ASSETS / "bitewing-operating-point-comparison.png",
        "operating_point_svg": ASSETS / "bitewing-operating-point-comparison.svg",
    }


if __name__ == "__main__":
    for name, path in generate_charts().items():
        print(f"Saved {name}: {path}")
