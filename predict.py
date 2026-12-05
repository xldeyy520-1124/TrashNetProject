import argparse
from pathlib import Path

import numpy as np
import tensorflow as tf
from PIL import Image, ImageOps

from project import IMAGE_SIZE, LABELS, default_model


class Classifier:
    def __init__(self, path):
        self.model = tf.keras.models.load_model(path, compile=False)
        if self.model.output_shape[-1] != len(LABELS):
            raise ValueError("The model must have one output per TrashNet class.")

    def predict(self, image):
        # Resize RGB pixels and leave normalization to the model.
        rgb = ImageOps.exif_transpose(image).convert("RGB")
        pixels = tf.image.resize(np.asarray(rgb), IMAGE_SIZE, method="bilinear")
        scores = self.model(pixels[None, ...], training=False).numpy()[0]
        return dict(zip(LABELS, map(float, scores), strict=True))


def main():
    parser = argparse.ArgumentParser(description="Classify a single waste photo.")
    parser.add_argument("image", type=Path)
    parser.add_argument("--model", type=Path, default=default_model())
    args = parser.parse_args()
    with Image.open(args.image) as image:
        scores = Classifier(args.model).predict(image)
    for label, score in sorted(scores.items(), key=lambda item: -item[1])[:3]:
        print(f"{label:10} {score:.1%}")


if __name__ == "__main__":
    main()
