from __future__ import annotations

import argparse
from pathlib import Path

import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator


def build_model(class_count: int) -> tf.keras.Model:
    model = models.Sequential(
        [
            layers.Input(shape=(64, 64, 3)),
            layers.Conv2D(32, (3, 3), activation="relu"),
            layers.MaxPooling2D((2, 2)),
            layers.Conv2D(64, (3, 3), activation="relu"),
            layers.MaxPooling2D((2, 2)),
            layers.Flatten(),
            layers.Dense(64, activation="relu"),
            layers.Dense(class_count, activation="softmax"),
        ]
    )
    model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])
    return model


def main() -> None:
    parser = argparse.ArgumentParser(description="Train and export the wafer CNN classifier.")
    parser.add_argument("--dataset", type=Path, required=True, help="Directory containing the nine class folders")
    parser.add_argument("--epochs", type=int, default=12)
    args = parser.parse_args()

    if not args.dataset.is_dir():
        raise FileNotFoundError(f"Dataset directory not found: {args.dataset}")

    tf.keras.utils.set_random_seed(42)
    datagen = ImageDataGenerator(rescale=1.0 / 255, validation_split=0.2)
    train_gen = datagen.flow_from_directory(
        args.dataset,
        target_size=(64, 64),
        batch_size=32,
        class_mode="categorical",
        subset="training",
        shuffle=True,
        seed=42,
    )
    model = build_model(train_gen.num_classes)
    model.fit(train_gen, epochs=args.epochs)

    model_dir = Path(__file__).resolve().parent / "model"
    model_dir.mkdir(exist_ok=True)
    model_path = model_dir / "wafer_cnn.keras"
    model.save(model_path)
    print(f"Saved model: {model_path}")
    print(f"Class indices: {train_gen.class_indices}")


if __name__ == "__main__":
    main()
