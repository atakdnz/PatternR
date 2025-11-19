#!/bin/bash

echo "========================================"
echo "DTD Texture Classifier - Setup Script"
echo "========================================"
echo ""

echo "[1/5] Checking prerequisites..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi

if ! command -v node &> /dev/null; then
    echo "ERROR: Node.js is not installed"
    echo "Please install Node.js 16+ from https://nodejs.org/"
    exit 1
fi

echo "Prerequisites OK!"
echo ""

echo "[2/5] Installing Python dependencies..."
cd backend
pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install Python dependencies"
    exit 1
fi
echo ""

echo "[3/5] Downloading DTD dataset..."
python3 download_dataset.py
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to download dataset"
    exit 1
fi
echo ""

echo "[4/5] Training model (this may take 10-15 minutes)..."
python3 train_model.py
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to train model"
    exit 1
fi
cd ..
echo ""

echo "[5/5] Installing frontend dependencies..."
cd frontend
npm install
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install frontend dependencies"
    exit 1
fi
cd ..
echo ""

echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "To start the application:"
echo "1. Open terminal 1 and run: cd backend && python3 app.py"
echo "2. Open terminal 2 and run: cd frontend && npm start"
echo ""
echo "Or use ./start.sh to launch both automatically"
echo ""
