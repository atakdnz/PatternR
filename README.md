# DTD Texture Pattern Recognition App

A web-based application for classifying texture patterns using the Describable Textures Dataset (DTD).

## Features
- Upload texture images via drag-and-drop or file picker
- Real-time classification into 47 texture categories
- Top-3 predictions with confidence scores
- View example images from predicted categories

## Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- pip and npm

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
python download_dataset.py
python train_model.py
python app.py
```

### Frontend Setup
```bash
cd frontend
npm install
npm start
```

The app will be available at http://localhost:3000

## DTD Categories
The model classifies textures into 47 categories including: banded, blotchy, braided, bubbly, bumpy, chequered, cobwebbed, cracked, crosshatched, crystalline, dotted, fibrous, flecked, freckled, gauzy, grid, grooved, honeycombed, interlaced, knitted, lacelike, lined, marbled, matted, meshed, paisley, perforated, pitted, pleated, polka-dotted, porous, potholed, scaly, smeared, spiralled, sprinkled, stained, stratified, striped, studded, swirly, veined, waffled, woven, wrinkled, zigzagged.
