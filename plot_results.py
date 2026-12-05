"""Export slide-ready figures from the saved training run."""

import json
import shutil

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import tensorflow as tf
from sklearn.metrics import confusion_matrix

from project import ARTIFACTS, LABELS, SEED, image_files
from train import make_dataset, split_entries

OUTPUT = ARTIFACTS / "ppt"
BLUE = "#20626b"
NAVY = "#17323d"


def save(figure, filename):
    figure.savefig(OUTPUT / filename, dpi=200, facecolor="white")
    plt.close(figure)


def compare_models(metrics):
    comparison = metrics["comparison"]
    names = list(comparison)
    figure, axes = plt.subplots(1, 2, figsize=(12.8, 7.2), layout="constrained")
    figure.suptitle("Backbone comparison", fontweight="bold")
    for axis, key, label in zip(
        axes,
        ("validation_accuracy", "seconds"),
        ("Best validation accuracy", "Training time"),
        strict=True,
    ):
        accuracy = key == "validation_accuracy"
        values = [comparison[name][key] * (100 if accuracy else 1) for name in names]
        bars = axis.bar(names, values, color=["#658da1", BLUE], width=.56)
        axis.set(title=label, ylim=(0, 105 if accuracy else max(values) * 1.16))
        axis.bar_label(bars, labels=[f"{v:.2f}%" if accuracy else f"{v:.1f} s" for v in values],
                       padding=5, fontweight="bold")
        axis.set_ylabel("Percent" if accuracy else "Seconds")
        axis.spines[["top", "right"]].set_visible(False)
    save(figure, "02_backbone_comparison.png")


def evaluate_saved_model(metrics):
    # Use the same split and preprocessing as train.py.
    if metrics["seed"] != SEED or metrics["images_per_class_limit"] is not None:
        raise ValueError("These figures require the full-data run with the project seed.")
    train, validation, test = split_entries(image_files())
    expected = metrics["split_sizes"]
    if (len(train), len(validation), len(test)) != tuple(
        expected[key] for key in ("train", "validation", "test")
    ):
        raise ValueError("Local data no longer matches the recorded split sizes.")
    actual = np.array([label for _, label in test])
    model = tf.keras.models.load_model(ARTIFACTS / "trashnet.keras", compile=False)
    predicted = model.predict(make_dataset(test, 32), verbose=0).argmax(axis=1)
    if not np.isclose(np.mean(actual == predicted), metrics["test_accuracy"]):
        raise ValueError("Recomputed accuracy differs from the saved training run.")
    return confusion_matrix(actual, predicted, labels=range(len(LABELS)))


def plot_evaluation(matrix, backbone):
    support = matrix.sum(axis=1)
    rates = matrix / support[:, None]
    correct = matrix.trace()
    total = matrix.sum()

    figure, axis = plt.subplots(figsize=(12.8, 7.2), layout="constrained")
    figure.suptitle(f"{backbone} test confusion matrix", fontweight="bold")
    axis.set_title(f"{correct}/{total} correct  |  {correct / total:.2%} test accuracy")
    axis.imshow(rates, cmap="Blues", vmin=0, vmax=1)
    axis.set(xticks=range(len(LABELS)), yticks=range(len(LABELS)),
             xticklabels=LABELS, yticklabels=LABELS,
             xlabel="Predicted class", ylabel="True class")
    for (row, col), count in np.ndenumerate(matrix):
        rate = rates[row, col]
        axis.text(col, row, f"{count}\n{rate:.0%}", ha="center", va="center",
                  fontsize=12, color="white" if rate > .55 else NAVY)
    save(figure, "03_test_confusion_matrix.png")

    figure, axis = plt.subplots(figsize=(12.8, 7.2), layout="constrained")
    recall = rates.diagonal()
    bars = axis.barh(LABELS, recall * 100, color=[BLUE if label != "trash" else "#b45634" for label in LABELS])
    axis.invert_yaxis()
    axis.bar_label(bars, labels=[
        f"{rate:.1%}  ({count}/{size})"
        for rate, count, size in zip(recall, matrix.diagonal(), support, strict=True)
    ], padding=7)
    axis.set(xlim=(0, 116), xticks=range(0, 101, 20), xlabel="Recall (%)",
             title=f"{backbone} test recall by class")
    axis.spines[["top", "right"]].set_visible(False)
    save(figure, "04_test_recall.png")


def main():
    metrics = json.loads((ARTIFACTS / "metrics.json").read_text(encoding="utf-8"))
    matrix = evaluate_saved_model(metrics)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 15, "axes.titlesize": 17, "figure.titlesize": 24})
    # The original run saved the curves as an image but did not save the epoch values.
    shutil.copyfile(ARTIFACTS / "training_curves.png", OUTPUT / "01_training_curves.png")
    compare_models(metrics)
    plot_evaluation(matrix, metrics["selected_backbone"])
    print(f"Exported four figures to {OUTPUT}")


if __name__ == "__main__":
    main()
