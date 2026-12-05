import argparse
import json
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import tensorflow as tf
from sklearn.metrics import ConfusionMatrixDisplay, classification_report
from sklearn.model_selection import train_test_split

from project import ARTIFACTS, DATA_DIR, IMAGE_SIZE, LABELS, SEED, image_files


def split_entries(samples):
    # Use stratified splits so each subset represents all six classes.
    entries = [(str(path), index) for index, files in enumerate(samples.values()) for path in files]
    train, held_out = train_test_split(
        entries, test_size=0.30, random_state=SEED, stratify=[label for _, label in entries]
    )
    validation, test = train_test_split(
        held_out, test_size=0.50, random_state=SEED, stratify=[label for _, label in held_out]
    )
    return train, validation, test


def make_dataset(entries, batch_size, training=False):
    paths, labels = zip(*entries)
    dataset = tf.data.Dataset.from_tensor_slices((list(paths), list(labels)))
    if training:
        dataset = dataset.shuffle(len(entries), seed=SEED)

    def decode(path, label):
        image = tf.io.decode_jpeg(tf.io.read_file(path), channels=3)
        return tf.image.resize(image, IMAGE_SIZE), label

    return dataset.map(decode, num_parallel_calls=tf.data.AUTOTUNE).batch(batch_size).prefetch(1)


def build_model(name, weights):
    backbone, preprocess = {
        "MobileNetV2": (tf.keras.applications.MobileNetV2, tf.keras.applications.mobilenet_v2.preprocess_input),
        "ResNet50": (tf.keras.applications.ResNet50, tf.keras.applications.resnet50.preprocess_input),
    }[name]
    base = backbone(weights=weights, include_top=False, input_shape=(*IMAGE_SIZE, 3))
    base.trainable = False
    inputs = tf.keras.Input((*IMAGE_SIZE, 3))
    augmented = tf.keras.layers.RandomFlip("horizontal")(inputs)
    # Both backbone preprocessors take RGB data in the original pixel range.
    features = base(preprocess(augmented), training=False)
    pooled = tf.keras.layers.GlobalAveragePooling2D()(features)
    outputs = tf.keras.layers.Dense(len(LABELS), activation="softmax")(
        tf.keras.layers.Dropout(0.3)(pooled)
    )
    model = tf.keras.Model(inputs, outputs)
    model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    return model


def save_charts(histories, comparison, output):
    figure, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    for axis, metric in zip(axes, ("accuracy", "loss"), strict=True):
        for name, history in histories.items():
            epochs = range(1, len(history[metric]) + 1)
            axis.plot(epochs, history[metric], label=f"{name} train")
            axis.plot(epochs, history[f"val_{metric}"], "--", label=f"{name} validation")
        axis.set(xlabel="Epoch", ylabel=metric.capitalize())
        axis.legend(fontsize=8)
    figure.savefig(output / "training_curves.png", dpi=150)
    plt.close(figure)

    figure, axes = plt.subplots(1, 2, figsize=(9, 4), layout="constrained")
    for axis, key, title in zip(
        axes, ("validation_accuracy", "seconds"), ("Validation accuracy", "Training seconds"), strict=True
    ):
        bars = axis.bar(list(comparison), [row[key] for row in comparison.values()])
        axis.set_title(title)
        axis.bar_label(bars, fmt="%.2f")
        axis.margins(y=0.15)
    figure.savefig(output / "backbone_comparison.png", dpi=150)
    plt.close(figure)


def train(args):
    tf.keras.utils.set_random_seed(SEED)
    samples = image_files(args.data)
    if args.images_per_class:
        # Keep smoke tests small and reproducible.
        rng = np.random.default_rng(SEED)
        samples = {
            label: sorted(rng.choice(files, size=min(len(files), args.images_per_class), replace=False))
            for label, files in samples.items()
        }
    training, validation, test = split_entries(samples)
    train_ds = make_dataset(training, args.batch_size, training=True)
    val_ds = make_dataset(validation, args.batch_size)
    test_ds = make_dataset(test, args.batch_size)
    args.output.mkdir(parents=True, exist_ok=True)

    histories, comparison = {}, {}
    best_model, best_name, best_accuracy = None, None, -1
    for name in args.backbones:
        model = build_model(name, None if args.weights == "none" else args.weights)
        start = time.perf_counter()
        history = model.fit(
            train_ds, validation_data=val_ds, epochs=args.epochs,
            callbacks=[tf.keras.callbacks.EarlyStopping(
                monitor="val_accuracy", mode="max", patience=3, restore_best_weights=True
            )],
            shuffle=False,
            verbose=2,
        )
        elapsed = time.perf_counter() - start
        accuracy = model.evaluate(val_ds, verbose=0, return_dict=True)["accuracy"]
        histories[name] = history.history
        comparison[name] = {"validation_accuracy": accuracy, "seconds": elapsed}
        if accuracy > best_accuracy:
            best_model, best_name, best_accuracy = model, name, accuracy

    # Select on validation accuracy before evaluating the held-out test set.
    actual = [label for _, label in test]
    predicted = best_model.predict(test_ds, verbose=0).argmax(axis=1)
    labels = list(range(len(LABELS)))
    report = classification_report(
        actual, predicted, labels=labels, target_names=LABELS, zero_division=0
    )
    figure, axis = plt.subplots(figsize=(7, 6), layout="constrained")
    ConfusionMatrixDisplay.from_predictions(
        actual, predicted, labels=labels, display_labels=LABELS, ax=axis, xticks_rotation=30
    )
    figure.savefig(args.output / "confusion_matrix.png", dpi=150)
    plt.close(figure)
    save_charts(histories, comparison, args.output)
    (args.output / "classification_report.txt").write_text(report, encoding="utf-8")
    summary = {
        "selected_backbone": best_name,
        "weights": args.weights,
        "seed": SEED,
        "images_per_class_limit": args.images_per_class,
        "split_sizes": {"train": len(training), "validation": len(validation), "test": len(test)},
        "comparison": comparison,
        "test_accuracy": float(np.mean(predicted == actual)),
    }
    (args.output / "metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    pending_model = args.output / "trashnet.pending.keras"
    best_model.save(pending_model)
    pending_model.replace(args.output / "trashnet.keras")
    print(report)
    print(f"Saved model and evaluation outputs to {args.output}")


def main():
    parser = argparse.ArgumentParser(description="Train and evaluate TrashNet classifiers.")
    parser.add_argument("--data", type=Path, default=DATA_DIR)
    parser.add_argument("--output", type=Path, default=ARTIFACTS)
    parser.add_argument("--epochs", type=int, default=12)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--backbones", nargs="+", choices=["MobileNetV2", "ResNet50"],
                        default=["MobileNetV2", "ResNet50"])
    parser.add_argument("--weights", choices=["imagenet", "none"], default="imagenet")
    parser.add_argument("--images-per-class", type=int)
    args = parser.parse_args()
    if args.epochs < 1 or args.batch_size < 1:
        parser.error("Epochs and batch size must be positive.")
    if args.images_per_class is not None and args.images_per_class < 10:
        parser.error("Use at least 10 images per class for stratified splitting.")
    if args.output.resolve() == ARTIFACTS and (args.weights == "none" or args.images_per_class):
        parser.error("Use a separate --output directory for smoke tests.")
    train(args)


if __name__ == "__main__":
    main()

