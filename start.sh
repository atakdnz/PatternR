#!/bin/bash

echo "Starting DTD Texture Classifier..."
echo ""
echo "Backend will start on http://localhost:5000"
echo "Frontend will start on http://localhost:3000"
echo ""

# Start backend in background
cd backend
python3 app.py &
BACKEND_PID=$!
cd ..

# Wait for backend to start
sleep 3

# Start frontend
cd frontend
npm start &
FRONTEND_PID=$!
cd ..

echo ""
echo "Servers started!"
echo "Backend PID: $BACKEND_PID"
echo "Frontend PID: $FRONTEND_PID"
echo ""
echo "To stop the servers, run:"
echo "kill $BACKEND_PID $FRONTEND_PID"
echo ""

# Wait for user interrupt
wait
