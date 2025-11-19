"""
Flask API for texture classification
"""
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import tensorflow as tf
from tensorflow import keras
import numpy as np
from PIL import Image
import io
import json
from pathlib import Path
import random

app = Flask(__name__)
CORS(app)

# Load model and categories
MODEL_PATH = 'texture_classifier_model.keras'
CATEGORIES_PATH = 'categories.json'

model = None
categories = None

def load_model_and_categories():
    """Load the trained model and categories"""
    global model, categories

    if not Path(MODEL_PATH).exists():
        print("ERROR: Model not found. Run train_model.py first!")
        return False

    if not Path(CATEGORIES_PATH).exists():
        print("ERROR: Categories not found. Run train_model.py first!")
        return False

    print("Loading model...")
    model = keras.models.load_model(MODEL_PATH)
    print("Model loaded successfully!")

    with open(CATEGORIES_PATH, 'r') as f:
        categories = json.load(f)
    print(f"Loaded {len(categories)} categories")

    return True

def preprocess_image(image_bytes):
    """Preprocess image for prediction"""
    img = Image.open(io.BytesIO(image_bytes))

    # Convert to RGB if needed
    if img.mode != 'RGB':
        img = img.convert('RGB')

    # Resize
    img = img.resize((224, 224))

    # Convert to array (keep in [0, 255] range - model handles preprocessing internally)
    img_array = np.array(img, dtype=np.float32)
    img_array = np.expand_dims(img_array, axis=0)

    return img_array

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'model_loaded': model is not None,
        'categories_count': len(categories) if categories else 0
    })

@app.route('/api/classify', methods=['POST'])
def classify():
    """Classify uploaded texture image"""
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400

    image_file = request.files['image']

    if image_file.filename == '':
        return jsonify({'error': 'No image selected'}), 400

    try:
        # Read and preprocess image
        image_bytes = image_file.read()
        img_array = preprocess_image(image_bytes)

        # Predict
        predictions = model.predict(img_array, verbose=0)[0]

        # Get top 3 predictions
        top_indices = np.argsort(predictions)[-3:][::-1]

        results = []
        for idx in top_indices:
            results.append({
                'category': categories[idx],
                'confidence': float(predictions[idx])
            })

        # Get example images for top category
        top_category = categories[top_indices[0]]
        example_images = get_example_images(top_category, count=3)

        return jsonify({
            'predictions': results,
            'examples': example_images
        })

    except Exception as e:
        print(f"Error during classification: {e}")
        return jsonify({'error': str(e)}), 500

def get_example_images(category, count=3):
    """Get example images from the dataset for a category"""
    category_dir = Path(f"dtd/images/{category}")

    if not category_dir.exists():
        return []

    # Get random sample of images
    images = list(category_dir.glob("*.jpg"))
    sample = random.sample(images, min(count, len(images)))

    return [str(img.relative_to('dtd/images')) for img in sample]

@app.route('/api/example/<path:image_path>')
def get_example_image(image_path):
    """Serve example images from dataset"""
    return send_from_directory('dtd/images', image_path)

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get all available texture categories"""
    return jsonify({'categories': categories})

if __name__ == '__main__':
    if load_model_and_categories():
        print("\nStarting Flask server on http://localhost:5000")
        print("API endpoints:")
        print("  POST /api/classify - Upload image for classification")
        print("  GET /api/categories - Get all texture categories")
        print("  GET /api/health - Health check")
        app.run(debug=True, port=5000)
    else:
        print("Failed to load model. Please run train_model.py first.")
