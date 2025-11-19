"""
Test model predictions on sample images from the dataset
"""
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

import tensorflow as tf
from tensorflow import keras
import numpy as np
from PIL import Image
import json
from pathlib import Path
import random

# Load model and categories
print("Loading model...")
model = keras.models.load_model('texture_classifier_model.keras')

with open('categories.json', 'r') as f:
    categories = json.load(f)

print(f"Model loaded. {len(categories)} categories.\n")

def preprocess_image(image_path):
    """Preprocess image for prediction"""
    img = Image.open(image_path)

    if img.mode != 'RGB':
        img = img.convert('RGB')

    img = img.resize((224, 224))
    img_array = np.array(img, dtype=np.float32)
    img_array = np.expand_dims(img_array, axis=0)

    return img_array

def test_category(category_name, num_samples=3):
    """Test predictions for a specific category"""
    category_dir = Path(f"dtd/images/{category_name}")

    if not category_dir.exists():
        print(f"Category {category_name} not found")
        return

    images = list(category_dir.glob("*.jpg"))
    samples = random.sample(images, min(num_samples, len(images)))

    print(f"Testing category: {category_name.upper()}")
    print("=" * 60)

    for img_path in samples:
        img_array = preprocess_image(img_path)
        predictions = model.predict(img_array, verbose=0)[0]

        # Get top 3
        top_indices = np.argsort(predictions)[-3:][::-1]

        print(f"\nImage: {img_path.name}")
        for i, idx in enumerate(top_indices, 1):
            pred_category = categories[idx]
            confidence = predictions[idx] * 100
            marker = "[CORRECT]" if pred_category == category_name else "[WRONG]  "
            print(f"  {marker} #{i}: {pred_category:20s} {confidence:5.1f}%")

    print("\n")

# Test a few categories
test_categories = ['dotted', 'banded', 'striped', 'woven', 'grid']

for cat in test_categories:
    test_category(cat, num_samples=2)

# Print prediction statistics
print("\n" + "=" * 60)
print("PREDICTION STATISTICS")
print("=" * 60)

# Test all categories - get accuracy
correct = 0
total = 0

for category in categories[:10]:  # Test first 10 categories
    category_dir = Path(f"dtd/images/{category}")
    if not category_dir.exists():
        continue

    images = list(category_dir.glob("*.jpg"))
    samples = random.sample(images, min(5, len(images)))

    for img_path in samples:
        img_array = preprocess_image(img_path)
        predictions = model.predict(img_array, verbose=0)[0]
        predicted_idx = np.argmax(predictions)
        predicted_category = categories[predicted_idx]

        if predicted_category == category:
            correct += 1
        total += 1

print(f"Accuracy on {total} random samples: {correct/total*100:.1f}%")
