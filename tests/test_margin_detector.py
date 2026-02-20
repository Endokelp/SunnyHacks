import os
import cv2
import numpy as np
import pytest
from src.ml.margin_detector import MarginDetector
from src.ml.schema import MarginaliaDetection

@pytest.fixture
def detector():
    return MarginDetector(output_dir="data/test_crops")

@pytest.fixture
def sample_image():
    # Use existing image if available, else skip
    base_dir = "data/images/b18035723"
    if os.path.exists(base_dir):
        # Prefer 2.jpg as it is known to have detections for testing
        preferred = os.path.join(base_dir, "2.jpg")
        if os.path.exists(preferred):
            return os.path.abspath(preferred)
            
        images = [f for f in os.listdir(base_dir) if f.endswith(".jpg")]
        if images:
            return os.path.abspath(os.path.join(base_dir, images[0]))
    return None

def test_detect_returns_list(detector, sample_image):
    if not sample_image:
        pytest.skip("No sample image found")
    
    detections = detector.detect(sample_image)
    assert isinstance(detections, list)
    # 2.jpg is known to have detections
    if "2.jpg" in sample_image:
        assert len(detections) > 0
    
    for det in detections:
        assert isinstance(det, MarginaliaDetection)
        assert det.bbox_w > 0
        assert det.bbox_h > 0

def test_is_in_margin(detector):
    # Image 1000x1000, margin 0.25 -> 250px
    img_shape = (1000, 1000)
    
    # In left margin (x=50, center x=100)
    assert detector._is_in_margin((50, 500, 100, 100), img_shape) is True
    # In center (center x=550)
    assert detector._is_in_margin((500, 500, 100, 100), img_shape) is False
    # In right margin (center x=850)
    assert detector._is_in_margin((800, 500, 100, 100), img_shape) is True

def test_crop_and_save(detector, sample_image, tmp_path):
    if not sample_image:
        pytest.skip("No sample image found")
        
    detector.output_dir = str(tmp_path)
    detections = detector.detect(sample_image)
    
    # Ensure we have at least one detection to test cropping
    if not detections:
        detections = [MarginaliaDetection(bbox_x=10, bbox_y=10, bbox_w=50, bbox_h=50, confidence=0.5)]
        
    crop_paths = detector.crop_and_save(sample_image, detections, "test_folio")
    assert len(crop_paths) == len(detections)
    for path in crop_paths:
        assert os.path.exists(path)
        img = cv2.imread(path)
        assert img is not None
        assert img.size > 0

def test_empty_image(detector, tmp_path):
    # Create white image
    img_path = str(tmp_path / "white.jpg")
    img = np.ones((500, 500, 3), dtype=np.uint8) * 255
    cv2.imwrite(img_path, img)
    
    detections = detector.detect(img_path)
    assert len(detections) == 0
