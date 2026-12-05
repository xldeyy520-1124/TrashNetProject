from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT.parent / "dataset-resized"
ARTIFACTS = ROOT / "artifacts"
LEGACY_MODEL = ROOT.parent / "\u5783\u573e\u5206\u7c7b" / "garbage_model.keras"
LABELS = ("cardboard", "glass", "metal", "paper", "plastic", "trash")
IMAGE_SIZE = (224, 224)
SEED = 42


def image_files(data_dir=DATA_DIR):
    """Return images in the same order as the model's output classes."""
    samples = {label: sorted((data_dir / label).glob("*.jpg")) for label in LABELS}
    missing = [label for label, files in samples.items() if not files]
    if missing:
        raise FileNotFoundError(f"No JPG files for {', '.join(missing)} in {data_dir}")
    return samples


def default_model():
    trained = ARTIFACTS / "trashnet.keras"
    return trained if trained.is_file() else LEGACY_MODEL
