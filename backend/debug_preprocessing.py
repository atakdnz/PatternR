"""
Compare preprocessing between training and inference
"""
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

import tensorflow as tf
from tensorflow import keras
import numpy as np
from PIL import Image
import json

# Load model
model = keras.models.load_model('texture_classifier_model.keras')

with open('categories.json', 'r') as f:
    categories = json.load(f)

# Method 1: How we preprocess in Flask API
def preprocess_api_style(image_path):
    img = Image.open(image_path)
    if img.mode != 'RGB':
        img = img.convert('RGB')
    img = img.resize((224, 224))
    img_array = np.array(img)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = tf.keras.applications.mobilenet_v2.preprocess_input(img_array)
    return img_array

# Method 2: How training loads images
def preprocess_training_style(image_path):
    img = tf.io.read_file(image_path)
    img = tf.image.decode_jpeg(img, channels=3)
    img = tf.image.resize(img, [224, 224])
    img = tf.expand_dims(img, 0)
    # Training uses image_dataset_from_directory which rescales to [0,1] by default
    # Then MobileNetV2's preprocess_input is applied during model forward pass
    return img

# Test on a single image
test_image = "dtd/images/dotted/dotted_0001.jpg"

print("Testing preprocessing methods on:", test_image)
print("=" * 70)

# Method 1 - API style
print("\nMethod 1: Flask API preprocessing")
img1 = preprocess_api_style(test_image)
pred1 = model.predict(img1, verbose=0)[0]
top_idx1 = np.argmax(pred1)
print(f"Top prediction: {categories[top_idx1]} ({pred1[top_idx1]*100:.1f}%)")
print(f"Image value range: [{img1.min():.2f}, {img1.max():.2f}]")
print(f"Image shape: {img1.shape}")
print(f"Image dtype: {img1.dtype}")

# Method 2 - Training style (without additional preprocessing)
print("\nMethod 2: Training-style preprocessing (no preprocess_input)")
img2 = preprocess_training_style(test_image).numpy()
pred2 = model.predict(img2, verbose=0)[0]
top_idx2 = np.argmax(pred2)
print(f"Top prediction: {categories[top_idx2]} ({pred2[top_idx2]*100:.1f}%)")
print(f"Image value range: [{img2.min():.2f}, {img2.max():.2f}]")
print(f"Image shape: {img2.shape}")
print(f"Image dtype: {img2.dtype}")

# Method 3 - With proper rescaling
print("\nMethod 3: Training-style with rescaling to [0,255]")
img3 = preprocess_training_style(test_image).numpy() * 255.0
pred3 = model.predict(img3, verbose=0)[0]
top_idx3 = np.argmax(pred3)
print(f"Top prediction: {categories[top_idx3]} ({pred3[top_idx3]*100:.1f}%)")
print(f"Image value range: [{img3.min():.2f}, {img3.max():.2f}]")

print("\n" + "=" * 70)
print("Expected category: dotted")
