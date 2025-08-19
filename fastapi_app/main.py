from fastapi import FastAPI, File, UploadFile
from detection import YOLOv8Detector
import cv2
import numpy as np
from fastapi.responses import JSONResponse
import os

app = FastAPI(title="Drone Monitoring API")

detector = YOLOv8Detector(model_path='yolov8n.pt')

@app.post("/api/detect")
async def detect_objects(file: UploadFile = File(...)):
    """Detect objects in uploaded image or video frame."""
    os.makedirs('uploads', exist_ok=True)
    file_path = os.path.join('uploads', file.filename)
    
    with open(file_path, 'wb') as f:
        f.write(await file.read())
    
    # Read image/video
    frame = cv2.imread(file_path)
    if frame is None:
        # Try as video
        cap = cv2.VideoCapture(file_path)
        ret, frame = cap.read()
        cap.release()
        if not ret:
            return JSONResponse({'error': 'Invalid file format'}, status_code=400)
    
    # Detect objects
    detections = detector.detect(frame)
    return JSONResponse({
        'detections': detections,
        'message': 'Detection completed'
    })

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}