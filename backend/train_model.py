"""
Train texture classification model using transfer learning with MobileNetV2
"""
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # Reduce TF warnings

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.applications import MobileNetV2
from pathlib import Path
import numpy as np
import json

print("TensorFlow version:", tf.__version__)
print("GPU Available:", tf.config.list_physical_devices('GPU'))

# Configuration
IMG_SIZE = 224
BATCH_SIZE = 32
EPOCHS = 10

def create_dataset():
    """Create training dataset from DTD"""
    dataset_dir = Path("dtd/images")

    if not dataset_dir.exists():
        print("ERROR: DTD dataset not found. Run download_dataset.py first!")
        return None, None, None

    # Get all categories
    categories = sorted([d.name for d in dataset_dir.iterdir() if d.is_dir()])
    print(f"Found {len(categories)} categories: {categories[:5]}...")

    # Create dataset
    data_dir = str(dataset_dir)

    train_ds = tf.keras.preprocessing.image_dataset_from_directory(
        data_dir,
        validation_split=0.2,
        subset="training",
        seed=123,
        image_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE
    )

    val_ds = tf.keras.preprocessing.image_dataset_from_directory(
        data_dir,
        validation_split=0.2,
        subset="validation",
        seed=123,
        image_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE
    )

    # Optimize performance
    AUTOTUNE = tf.data.AUTOTUNE
    train_ds = train_ds.cache().prefetch(buffer_size=AUTOTUNE)
    val_ds = val_ds.cache().prefetch(buffer_size=AUTOTUNE)

    return train_ds, val_ds, categories

def create_model(num_classes):
    """Create model using MobileNetV2 transfer learning"""

    # Data augmentation
    data_augmentation = keras.Sequential([
        layers.RandomFlip("horizontal"),
        layers.RandomRotation(0.2),
        layers.RandomZoom(0.2),
    ])

    # Preprocessing
    preprocess_input = tf.keras.applications.mobilenet_v2.preprocess_input

    # Base model
    base_model = MobileNetV2(
        input_shape=(IMG_SIZE, IMG_SIZE, 3),
        include_top=False,
        weights='imagenet'
    )
    base_model.trainable = False  # Freeze base model

    # Build model
    inputs = keras.Input(shape=(IMG_SIZE, IMG_SIZE, 3))
    x = data_augmentation(inputs)
    x = preprocess_input(x)
    x = base_model(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.2)(x)
    outputs = layers.Dense(num_classes, activation='softmax')(x)

    model = keras.Model(inputs, outputs)

    return model

def train():
    """Train the model"""
    print("Creating dataset...")
    train_ds, val_ds, categories = create_dataset()

    if train_ds is None:
        return

    print(f"\nTraining model for {len(categories)} texture categories...")

    # Create model
    model = create_model(len(categories))

    # Compile
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.001),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )

    # Callbacks
    callbacks = [
        keras.callbacks.EarlyStopping(
            monitor='val_accuracy',
            patience=3,
            restore_best_weights=True
        ),
        keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=2,
            verbose=1
        )
    ]

    # Train
    print("\nStarting training...")
    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=EPOCHS,
        callbacks=callbacks,
        verbose=1
    )

    # Save model
    model.save('texture_classifier_model.keras')
    print("\nModel saved as 'texture_classifier_model.keras'")

    # Save categories
    with open('categories.json', 'w') as f:
        json.dump(categories, f)
    print("Categories saved as 'categories.json'")

    # Print final metrics
    final_train_acc = history.history['accuracy'][-1]
    final_val_acc = history.history['val_accuracy'][-1]
    print(f"\nFinal Training Accuracy: {final_train_acc:.2%}")
    print(f"Final Validation Accuracy: {final_val_acc:.2%}")

if __name__ == "__main__":
    train()
