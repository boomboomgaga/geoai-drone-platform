from ultralytics import YOLO

class YOLOv8Detector:
    """YOLOv8-based detection for solar faults, traffic, crowd, and SAR."""
    def __init__(self, model_path='yolov8n.pt'):
        self.model = YOLO(model_path)

    def detect(self, frame):
        """Detect objects in a frame."""
        results = self.model(frame)
        detections = []
        for result in results:
            for box in result.boxes:
                if box.cls in [0, 1, 2]:  # Class 0: solar fault, 1: person, 2: vehicle
                    detections.append({
                        'bbox': box.xyxy.tolist(),
                        'conf': box.conf.item(),
                        'class': {0: 'solar_fault', 1: 'person', 2: 'vehicle'}.get(int(box.cls), 'unknown')
                    })
        return detections