import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import logging
from typing import List, Tuple, Optional
from src.ml.schema import MotifType, MotifClassification

logger = logging.getLogger("MotifClassifier")

class MotifClassifier:
    """
    Motif classifier using pretrained EfficientNet-B0.
    """

    def __init__(self, model_path: Optional[str] = None, device: str = "cpu"):
        self.device = torch.device(device)
        self.motif_types = list(MotifType)
        
        # Load pretrained EfficientNet-B0
        self.model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)
        
        # Replace the classifier head
        num_ftrs = self.model.classifier[1].in_features
        self.model.classifier[1] = nn.Linear(num_ftrs, len(self.motif_types))
        
        if model_path and os.path.exists(model_path):
            logger.info(f"Loading weights from {model_path}")
            self.model.load_state_dict(torch.load(model_path, map_location=self.device))
            
        self.model.to(self.device)
        self.model.eval()
        
        # Standard ImageNet transforms
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])

    def predict(self, image_path: str) -> MotifClassification:
        """
        Predict the motif type for a single image crop.
        """
        img_tensor = self._preprocess(image_path).to(self.device)
        
        with torch.no_grad():
            outputs = self.model(img_tensor)
            probs = torch.nn.functional.softmax(outputs[0], dim=0)
            conf, idx = torch.max(probs, 0)
            
        return MotifClassification(
            motif_type=self.motif_types[idx.item()],
            confidence=conf.item(),
            model_version="v0.1-pretrained"
        )

    def predict_batch(self, image_paths: List[str]) -> List[MotifClassification]:
        """
        Predict motif types for a batch of image crops.
        """
        if not image_paths:
            return []
            
        tensors = [self._preprocess(p) for p in image_paths]
        batch_tensor = torch.cat(tensors).to(self.device)
        
        with torch.no_grad():
            outputs = self.model(batch_tensor)
            probs = torch.nn.functional.softmax(outputs, dim=1)
            confs, indices = torch.max(probs, 1)
            
        results = []
        for conf, idx in zip(confs, indices):
            results.append(MotifClassification(
                motif_type=self.motif_types[idx.item()],
                confidence=conf.item(),
                model_version="v0.1-pretrained"
            ))
        return results

    def get_top_k(self, image_path: str, k: int = 3) -> List[Tuple[MotifType, float]]:
        """
        Return the top-k predictions with confidence scores.
        """
        img_tensor = self._preprocess(image_path).to(self.device)
        
        with torch.no_grad():
            outputs = self.model(img_tensor)
            probs = torch.nn.functional.softmax(outputs[0], dim=0)
            confs, indices = torch.topk(probs, k)
            
        results = []
        for conf, idx in zip(confs, indices):
            results.append((self.motif_types[idx.item()], conf.item()))
        return results

    def _preprocess(self, image_path: str) -> torch.Tensor:
        """
        Load and preprocess image for EfficientNet.
        """
        img = Image.open(image_path).convert("RGB")
        return self.transform(img).unsqueeze(0)
