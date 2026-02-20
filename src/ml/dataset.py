import os
import json
import torch
from torch.utils.data import Dataset
from torchvision import transforms
from PIL import Image
from typing import List, Tuple, Optional, Callable
from src.ml.schema import MotifType

class MarginaliaDataset(Dataset):
    """
    PyTorch Dataset for labeled marginalia illustrations.
    """

    def __init__(self, manifest_path: str, transform: Optional[Callable] = None):
        self.manifest_path = manifest_path
        self.transform = transform or self.get_default_transforms(train=False)
        self.motif_types = list(MotifType)
        
        if not os.path.exists(manifest_path):
            self.items = []
        else:
            with open(manifest_path, "r") as f:
                self.items = json.load(f)
        
        # Filter items that actually exist on disk
        self.items = [item for item in self.items if os.path.exists(item.get("crop_path", ""))]

    def __len__(self) -> int:
        return len(self.items)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, int]:
        item = self.items[idx]
        image = Image.open(item["crop_path"]).convert("RGB")
        
        if self.transform:
            image = self.transform(image)
            
        label_str = item.get("label", "other")
        try:
            label_idx = self.motif_types.index(MotifType(label_str))
        except (ValueError, KeyError):
            label_idx = self.motif_types.index(MotifType.OTHER)
            
        return image, label_idx

    @staticmethod
    def get_default_transforms(train: bool = True) -> Callable:
        """
        Returns standard ImageNet-style transforms for EfficientNet.
        """
        if train:
            return transforms.Compose([
                transforms.Resize((224, 224)),
                transforms.RandomHorizontalFlip(),
                transforms.RandomRotation(15),
                transforms.ColorJitter(brightness=0.1, contrast=0.1),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
            ])
        else:
            return transforms.Compose([
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
            ])
