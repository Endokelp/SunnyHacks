import logging
import os
from typing import List, Dict, Any, Optional
from src.data.storage import DatabaseManager
from src.ml.margin_detector import MarginDetector
from src.ml.classifier import MotifClassifier
from src.ml.schema import InferenceResult, MarginaliaDetection, MotifClassification

logger = logging.getLogger("MLPipeline")

class MLPipeline:
    """
    End-to-end pipeline connecting detection, classification, and storage.
    """

    def __init__(self, db: DatabaseManager, model_path: Optional[str] = None, image_root: str = "data/images"):
        self.db = db
        self.detector = MarginDetector(output_dir=os.path.join(image_root, "crops"))
        self.classifier = MotifClassifier(model_path=model_path)
        self.image_root = image_root

    def process_folio(self, folio_id: int, image_path: str) -> List[InferenceResult]:
        """
        Run the full ML pipeline on a single folio image.
        1. Detect marginalia regions
        2. Crop and save detected regions
        3. Classify each crop
        4. Store results in database
        """
        logger.info(f"Processing folio {folio_id} with ML pipeline: {image_path}")
        
        # 1. Detect
        detections = self.detector.detect(image_path)
        if not detections:
            logger.info(f"No marginalia detected on folio {folio_id}")
            return []

        # 2. Crop and save
        self.detector.crop_and_save(image_path, detections, str(folio_id))
        
        results = []
        for det in detections:
            # 3. Classify
            if det.crop_path and os.path.exists(det.crop_path):
                classification = self.classifier.predict(det.crop_path)
                
                # 4. Store
                m_id = self.db.insert_marginalia(
                    folio_id=folio_id,
                    bbox_x=det.bbox_x,
                    bbox_y=det.bbox_y,
                    bbox_w=det.bbox_w,
                    bbox_h=det.bbox_h,
                    confidence=det.confidence,
                    crop_path=det.crop_path
                )
                
                self.db.insert_label(
                    marginalia_id=m_id,
                    motif_type=classification.motif_type,
                    confidence=classification.confidence,
                    model_version=classification.model_version
                )
                
                det.folio_id = folio_id
                classification.marginalia_id = m_id
                
                results.append(InferenceResult(
                    detection=det,
                    classifications=[classification]
                ))
        
        logger.info(f"Folio {folio_id} processing complete: {len(results)} marginalia stored.")
        return results

    def process_all_folios(self) -> int:
        """
        Run pipeline on all folios in the database that have locally downloaded images.
        """
        # Get all folios from DB
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT id, parent_id, folio_number FROM folios")
        folios = cursor.fetchall()
        
        count = 0
        for f_id, ark_id, folio_number in folios:
            # Construct expected local path matching ImageDownloader logic:
            # {folio_number.replace(' ', '_').replace('.', '')}.jpg
            filename = f"{folio_number.replace(' ', '_').replace('.', '')}.jpg"
            
            image_path = os.path.join(self.image_root, ark_id, filename)
            
            if os.path.exists(image_path):
                results = self.process_folio(f_id, image_path)
                count += len(results)
            else:
                logger.debug(f"Skipping folio {f_id}: image not found at {image_path}")
                
        return count
