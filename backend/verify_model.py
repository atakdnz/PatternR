"""
Verify model by testing on validation data the same way it was trained
"""
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

import tensorflow as tf
from tensorflow import keras
import json

# Load model
print("Loading model...")
model = keras.models.load_model('texture_classifier_model.keras')

with open('categories.json', 'r') as f:
    categories = json.load(f)

print(f"Model loaded. {len(categories)} categories.")

# Create validation dataset the same way as training
dataset_dir = "dtd/images"

val_ds = tf.keras.preprocessing.image_dataset_from_directory(
    dataset_dir,
    validation_split=0.2,
    subset="validation",
    seed=123,
    image_size=(224, 224),
    batch_size=32
)

print("\nEvaluating model on validation set...")
results = model.evaluate(val_ds)

print(f"\nValidation Loss: {results[0]:.4f}")
print(f"Validation Accuracy: {results[1]:.4f} ({results[1]*100:.2f}%)")

# Test a single batch
print("\nTesting single batch predictions...")
for images, labels in val_ds.take(1):
    predictions = model.predict(images, verbose=0)
    predicted_classes = tf.argmax(predictions, axis=1).numpy()

    print(f"\nBatch size: {len(images)}")
    print(f"First 10 predictions vs actual:")
    for i in range(min(10, len(images))):
        pred_cat = categories[predicted_classes[i]]
        actual_cat = categories[int(labels[i])]
        match = "✓" if pred_cat == actual_cat else "✗"
        print(f"  Predicted: {pred_cat:20s} | Actual: {actual_cat:20s} | {match}")

    correct = sum(predicted_classes == labels.numpy())
    print(f"\nBatch accuracy: {correct}/{len(images)} = {correct/len(images)*100:.1f}%")
