# DTD Texture Classifier - Complete Setup Guide

## Quick Start (Automated)

### Windows
```bash
setup.bat
```

### Mac/Linux
```bash
chmod +x setup.sh
./setup.sh
```

---

## Manual Setup

### Prerequisites
- Python 3.8 or higher
- Node.js 16 or higher
- pip and npm installed
- At least 2GB free disk space (for dataset and model)

### Step 1: Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### Step 2: Download DTD Dataset

```bash
cd backend
python download_dataset.py
```

This will download ~600MB of texture images (47 categories, ~5,640 images).

### Step 3: Train the Model

```bash
cd backend
python train_model.py
```

Training will take 5-15 minutes depending on your hardware:
- With GPU: ~5-7 minutes
- Without GPU: ~10-15 minutes

Expected accuracy: 60-70% validation accuracy

### Step 4: Install Frontend Dependencies

```bash
cd frontend
npm install
```

### Step 5: Start the Application

Open two terminal windows:

**Terminal 1 - Backend:**
```bash
cd backend
python app.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm start
```

The app will open automatically at http://localhost:3000

---

## Using the App

1. **Upload a texture image**: Drag and drop or click to browse
2. **Classify**: Click "Classify Texture" button
3. **View results**: See top 3 predictions with confidence scores
4. **Explore examples**: View similar textures from the dataset

---

## Troubleshooting

### Backend Issues

**Problem:** Model not found error
- **Solution:** Run `python train_model.py` first

**Problem:** TensorFlow installation fails
- **Solution:** Try `pip install tensorflow-cpu` for CPU-only version

**Problem:** Download fails
- **Solution:** Check internet connection or download manually from https://www.robots.ox.ac.uk/~vgg/data/dtd/

### Frontend Issues

**Problem:** Cannot connect to backend
- **Solution:** Ensure backend is running on port 5000

**Problem:** npm install fails
- **Solution:** Delete `node_modules` and `package-lock.json`, then retry

**Problem:** Port 3000 already in use
- **Solution:** Set PORT environment variable: `PORT=3001 npm start`

---

## File Structure

```
PatternR/
├── backend/
│   ├── app.py                     # Flask API server
│   ├── train_model.py             # Model training script
│   ├── download_dataset.py        # Dataset downloader
│   ├── requirements.txt           # Python dependencies
│   ├── dtd/                       # Downloaded dataset
│   ├── texture_classifier_model.keras  # Trained model
│   └── categories.json            # Texture categories
├── frontend/
│   ├── src/
│   │   ├── App.js                 # Main React component
│   │   ├── App.css                # Styles
│   │   └── index.js               # Entry point
│   ├── public/
│   │   └── index.html
│   └── package.json
└── README.md
```

---

## DTD Texture Categories (47 total)

banded, blotchy, braided, bubbly, bumpy, chequered, cobwebbed, cracked, crosshatched, crystalline, dotted, fibrous, flecked, freckled, gauzy, grid, grooved, honeycombed, interlaced, knitted, lacelike, lined, marbled, matted, meshed, paisley, perforated, pitted, pleated, polka-dotted, porous, potholed, scaly, smeared, spiralled, sprinkled, stained, stratified, striped, studded, swirly, veined, waffled, woven, wrinkled, zigzagged

---

## Technical Details

### Model Architecture
- Base: MobileNetV2 (pre-trained on ImageNet)
- Transfer Learning: Frozen base + custom classification head
- Input: 224x224 RGB images
- Output: 47 texture categories

### Data Augmentation
- Random horizontal flip
- Random rotation (±20%)
- Random zoom (±20%)

### Performance
- Validation Accuracy: 60-70%
- Inference Time: ~100-200ms per image
- Model Size: ~14MB

---

## API Endpoints

### POST /api/classify
Upload an image for classification
- **Input:** multipart/form-data with 'image' field
- **Output:** JSON with predictions and example images

### GET /api/categories
Get all texture categories
- **Output:** JSON array of category names

### GET /api/health
Health check endpoint
- **Output:** JSON with server status

### GET /api/example/:image_path
Serve example images from dataset
- **Output:** Image file
