import os
import cv2
import numpy as np
import logging
from typing import List, Tuple, Optional
from src.ml.schema import MarginaliaDetection

logger = logging.getLogger("MarginDetector")

class MarginDetector:
    """
    Rule-based margin detector using OpenCV.
    Identifies illustrations in the margin regions of manuscript folios.
    """

    def __init__(self, margin_pct: float = 0.25, min_area: int = 2000, 
                 max_area: int = 200000, output_dir: str = "data/crops"):
        self.margin_pct = margin_pct
        self.min_area = min_area
        self.max_area = max_area
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def detect(self, image_path: str) -> List[MarginaliaDetection]:
        """
        Detect marginalia regions in a manuscript folio image.
        """
        if not os.path.exists(image_path):
            logger.error(f"Image not found: {image_path}")
            return []

        img = cv2.imread(image_path)
        if img is None:
            logger.error(f"Failed to load image: {image_path}")
            return []

        h, w = img.shape[:2]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Preprocessing
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY_INV, 15, 2
        )

        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        logger.info(f"Total contours found: {len(contours)}")
        
        detections = []
        for cnt in contours:
            x, y, bw, bh = cv2.boundingRect(cnt)
            area = bw * bh
            
            # Filter by area
            if area < self.min_area or area > self.max_area:
                continue
                
            # Filter by margin zone
            if not self._is_in_margin((x, y, bw, bh), (h, w)):
                continue
                
            # Filter by aspect ratio (reject too thin/wide)
            aspect_ratio = bw / float(bh)
            if aspect_ratio < 0.2 or aspect_ratio > 5.0:
                continue
            
            logger.info(f"Accepted detection: bbox({x}, {y}, {bw}, {bh}) area={area}")
            # Basic confidence based on area relative to max expected
            confidence = min(1.0, area / 50000.0)
            
            detections.append(MarginaliaDetection(
                bbox_x=x,
                bbox_y=y,
                bbox_w=bw,
                bbox_h=bh,
                confidence=confidence
            ))

        # Merge overlapping boxes
        merged_detections = self._merge_overlapping(detections)
        
        return merged_detections

    def crop_and_save(self, image_path: str, detections: List[MarginaliaDetection], 
                      folio_id: str) -> List[str]:
        """
        Crop detected regions and save to disk.
        """
        if not detections:
            return []

        img = cv2.imread(image_path)
        if img is None:
            return []

        h, w = img.shape[:2]
        ms_dir = os.path.join(self.output_dir, str(folio_id))
        os.makedirs(ms_dir, exist_ok=True)

        crop_paths = []
        for i, det in enumerate(detections):
            # Add 10px padding
            pad = 10
            x1 = max(0, det.bbox_x - pad)
            y1 = max(0, det.bbox_y - pad)
            x2 = min(w, det.bbox_x + det.bbox_w + pad)
            y2 = min(h, det.bbox_y + det.bbox_h + pad)
            
            crop = img[y1:y2, x1:x2]
            filename = f"crop_{i}.jpg"
            filepath = os.path.join(ms_dir, filename)
            
            cv2.imwrite(filepath, crop)
            det.crop_path = filepath
            crop_paths.append(filepath)

        return crop_paths

    def _is_in_margin(self, bbox: Tuple[int, int, int, int], 
                      img_shape: Tuple[int, int]) -> bool:
        """
        Check if the bounding box center is in the margin region.
        """
        x, y, bw, bh = bbox
        ih, iw = img_shape
        
        cx, cy = x + bw / 2, y + bh / 2
        
        margin_w = iw * self.margin_pct
        margin_h = ih * self.margin_pct
        
        # Check if in outer margins
        is_left = cx < margin_w
        is_right = cx > (iw - margin_w)
        is_top = cy < margin_h
        is_bottom = cy > (ih - margin_h)
        
        return is_left or is_right or is_top or is_bottom

    def _merge_overlapping(self, detections: List[MarginaliaDetection], 
                           iou_threshold: float = 0.3) -> List[MarginaliaDetection]:
        """
        Merge overlapping detections using a simple greedy approach.
        """
        if not detections:
            return []

        # Sort by confidence
        sorted_dets = sorted(detections, key=lambda d: d.confidence, reverse=True)
        keep = []
        
        while sorted_dets:
            curr = sorted_dets.pop(0)
            keep.append(curr)
            
            remaining = []
            for other in sorted_dets:
                if self._compute_iou(curr, other) < iou_threshold:
                    remaining.append(other)
            sorted_dets = remaining
            
        return keep

    def _compute_iou(self, d1: MarginaliaDetection, d2: MarginaliaDetection) -> float:
        """Compute Intersection over Union of two bounding boxes."""
        x1_1, y1_1 = d1.bbox_x, d1.bbox_y
        x2_1, y2_1 = x1_1 + d1.bbox_w, y1_1 + d1.bbox_h
        
        x1_2, y1_2 = d2.bbox_x, d2.bbox_y
        x2_2, y2_2 = x1_2 + d2.bbox_w, y1_2 + d2.bbox_h
        
        # Intersection
        xi1 = max(x1_1, x1_2)
        yi1 = max(y1_1, y1_2)
        xi2 = min(x2_1, x2_2)
        yi2 = min(y2_1, y2_2)
        
        inter_area = max(0, xi2 - xi1) * max(0, yi2 - yi1)
        
        # Union
        area1 = d1.bbox_w * d1.bbox_h
        area2 = d2.bbox_w * d2.bbox_h
        union_area = area1 + area2 - inter_area
        
        return inter_area / union_area if union_area > 0 else 0
