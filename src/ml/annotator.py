import os
import json
import logging
from typing import List, Dict, Any
from src.ml.schema import MarginaliaDetection, MotifType

logger = logging.getLogger("Annotator")

class AnnotationManager:
    """
    Manages metadata and manifests for labeled training data.
    """

    def __init__(self, crops_dir: str = "data/crops"):
        self.crops_dir = crops_dir
        os.makedirs(crops_dir, exist_ok=True)

    def generate_manifest(self, detections: List[Dict[str, Any]], manifest_path: str = "data/crops/manifest.json") -> str:
        """
        Gathers list of exported crops and their labels into a JSON manifest.
        """
        os.makedirs(os.path.dirname(manifest_path), exist_ok=True)
        
        with open(manifest_path, "w") as f:
            json.dump(detections, f, indent=2)
            
        logger.info(f"Generated manifest with {len(detections)} items at {manifest_path}")
        return manifest_path

    def load_manifest(self, manifest_path: str) -> List[Dict[str, Any]]:
        """
        Load an existing manifest.
        """
        if not os.path.exists(manifest_path):
            return []
            
        with open(manifest_path, "r") as f:
            return json.load(f)

    def update_label(self, manifest_path: str, crop_path: str, new_label: MotifType):
        """
        Update the label for a specific crop in the manifest.
        """
        data = self.load_manifest(manifest_path)
        updated = False
        for item in data:
            if item.get("crop_path") == crop_path:
                item["label"] = str(new_label)
                updated = True
                break
        
        if updated:
            self.generate_manifest(data, manifest_path)
            logger.info(f"Updated label for {crop_path} to {new_label}")
        else:
            logger.warning(f"Crop path {crop_path} not found in manifest")
