# Project Memory - DTD Texture Pattern Recognition

## Project Overview
Web-based texture classification application using the Describable Textures Dataset (DTD). Classifies texture images into 47 categories with confidence scores.

## Technology Stack
- **Backend**: Python 3, Flask, TensorFlow 2.20.0, MobileNetV2
- **Frontend**: React 18, Axios
- **Dataset**: DTD (5,640 images across 47 texture categories)

## Project Structure
```
PatternR/
├── backend/
│   ├── app.py                          # Flask API server (port 5000)
│   ├── train_model.py                  # Model training script
│   ├── download_dataset.py             # DTD dataset downloader
│   ├── test_model.py                   # Model testing utility
│   ├── verify_model.py                 # Validation accuracy checker
│   ├── debug_preprocessing.py          # Preprocessing debugger
│   ├── requirements.txt                # Python dependencies
│   ├── dtd/                           # Dataset (gitignored)
│   ├── texture_classifier_model.keras # Trained model (gitignored)
│   └── categories.json                # 47 texture categories (gitignored)
├── frontend/
│   ├── src/
│   │   ├── App.js                     # Main React component
│   │   ├── App.css                    # Styling
│   │   └── index.js                   # Entry point
│   ├── public/index.html
│   └── package.json
├── setup.bat / setup.sh               # Automated setup scripts
├── start.bat / start.sh               # Launch scripts
├── QUICKSTART.md                      # Quick start guide
├── SETUP_GUIDE.md                     # Detailed setup guide
└── README.md                          # Main documentation
```

## Model Architecture
- **Base Model**: MobileNetV2 (pre-trained on ImageNet, frozen weights)
- **Transfer Learning**: Custom classification head
- **Input Size**: 224×224 RGB images
- **Output**: 47 texture categories
- **Feature Extraction**: 1,280 features from MobileNetV2
- **Classification Head**: GlobalAveragePooling2D → Dropout(0.2) → Dense(47, softmax)

## Data Preprocessing Pipeline

### Training (train_model.py)
1. Load images using `image_dataset_from_directory`
2. Resize to 224×224
3. Images in [0, 255] range
4. Data augmentation:
   - Random horizontal flip
   - Random rotation (±20%)
   - Random zoom (±20%)
5. MobileNetV2 preprocessing built into model (converts [0,255] → [-1,1])
6. Train/validation split: 80/20
7. Batch size: 32

### Inference (app.py)
1. Convert to RGB if needed
2. Resize to 224×224
3. Convert to float32 array
4. Keep in [0, 255] range (model handles internal preprocessing)
5. Add batch dimension

## Critical Implementation Details

### ⚠️ IMPORTANT: Preprocessing Issue (FIXED)
**Problem**: Model was double-preprocessing images, causing wrong predictions.

**Root Cause**:
- Training: Images loaded as [0,255] → model applies MobileNetV2 preprocessing internally
- Initial API: Applied `preprocess_input` BEFORE sending to model (double preprocessing)

**Solution**:
- Remove `tf.keras.applications.mobilenet_v2.preprocess_input` from app.py
- Send images in [0,255] range directly to model
- Model handles preprocessing internally via layer at line 87 in train_model.py

**Code Change** (app.py line 50-65):
```python
# CORRECT (current implementation):
img_array = np.array(img, dtype=np.float32)  # Keep [0, 255]
img_array = np.expand_dims(img_array, axis=0)

# WRONG (previous implementation):
# img_array = tf.keras.applications.mobilenet_v2.preprocess_input(img_array)
```

## Model Performance
- **Training Accuracy**: 79.19%
- **Validation Accuracy**: 63.39%
- **Test Accuracy** (random samples): ~84%
- **Training Time**: 10-15 minutes (CPU), 5-7 minutes (GPU)
- **Inference Time**: 100-200ms per image
- **Model Size**: ~14MB

### Performance Notes
- 63% accuracy is good for 47-way fine-grained classification
- Random guessing would be ~2%
- Many categories are visually similar (e.g., "lined" vs "striped", "bumpy" vs "wrinkled")

## API Endpoints

### POST /api/classify
- **Input**: multipart/form-data with 'image' field
- **Output**: JSON with top-3 predictions and example images
```json
{
  "predictions": [
    {"category": "dotted", "confidence": 0.945},
    {"category": "polka-dotted", "confidence": 0.044},
    {"category": "perforated", "confidence": 0.008}
  ],
  "examples": ["dotted/dotted_0001.jpg", ...]
}
```

### GET /api/categories
- **Output**: JSON array of 47 category names

### GET /api/health
- **Output**: Server status and model info

### GET /api/example/:image_path
- **Output**: Example image file from dataset

## Setup Instructions

### Quick Setup (Windows)
```bash
setup.bat      # One-time setup
start.bat      # Launch app
```

### Quick Setup (Mac/Linux)
```bash
chmod +x setup.sh start.sh
./setup.sh     # One-time setup
./start.sh     # Launch app
```

### Manual Setup
1. Install Python 3.8+ and Node.js 16+
2. Backend: `cd backend && pip install -r requirements.txt`
3. Download dataset: `python download_dataset.py` (~600MB)
4. Train model: `python train_model.py` (~10-15 min)
5. Frontend: `cd frontend && npm install`
6. Start backend: `python app.py` (port 5000)
7. Start frontend: `npm start` (port 3000)

## 47 DTD Texture Categories
banded, blotchy, braided, bubbly, bumpy, chequered, cobwebbed, cracked, crosshatched, crystalline, dotted, fibrous, flecked, freckled, gauzy, grid, grooved, honeycombed, interlaced, knitted, lacelike, lined, marbled, matted, meshed, paisley, perforated, pitted, pleated, polka-dotted, porous, potholed, scaly, smeared, spiralled, sprinkled, stained, stratified, striped, studded, swirly, veined, waffled, woven, wrinkled, zigzagged

## Known Issues & Limitations
1. **No GPU support by default** - trains on CPU (slow but works)
2. **No feature selection** - uses all 1,280 features from MobileNetV2
3. **npm vulnerabilities** - acceptable for local dev, fix before production deployment
4. **Windows-specific scripts** - bat files for Windows, sh files for Mac/Linux
5. **Large dataset** - 600MB download required

## Future Enhancements (Not Implemented)
- [ ] Feature selection (PCA, L1 regularization)
- [ ] GPU acceleration documentation
- [ ] Model fine-tuning (unfreeze base model layers)
- [ ] Confidence threshold filtering
- [ ] Batch image classification
- [ ] Export predictions to CSV
- [ ] Confusion matrix visualization
- [ ] Feature importance analysis
- [ ] Docker containerization
- [ ] Production deployment guide

## Testing & Debugging

### Test Model Performance
```bash
cd backend
python test_model.py       # Test on specific categories
python verify_model.py     # Validate on full validation set
python debug_preprocessing.py  # Debug preprocessing pipeline
```

### Common Issues

**Issue**: Model predicts same category for all images with low confidence
- **Cause**: Preprocessing mismatch
- **Fix**: Ensure images sent to model are in [0,255] range, not preprocessed

**Issue**: TensorFlow version error
- **Fix**: Use tensorflow>=2.20.0 (latest available)

**Issue**: Frontend can't connect to backend
- **Fix**: Ensure backend running on port 5000, check CORS settings

## Git Repository
- Repository initialized with .gitignore
- Excluded: dataset (dtd/), model files (*.keras), node_modules/, Python cache
- Clean codebase without external references

## Development Notes
- Project created: 2025-11-19
- Python version tested: 3.13
- Node version tested: Latest
- TensorFlow version: 2.20.0
- React version: 18.2.0
