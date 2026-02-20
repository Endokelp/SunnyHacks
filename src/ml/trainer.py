import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
import logging
import os
from typing import Dict, Any, List

logger = logging.getLogger("MotifTrainer")

class MotifTrainer:
    """
    Handles fine-tuning of the MotifClassifier.
    """

    def __init__(self, model: nn.Module, train_loader: DataLoader, 
                 val_loader: DataLoader, device: str = "cpu"):
        self.model = model
        self.train_loader = train_loader
        self.val_loader = val_loader
        self.device = torch.device(device)
        self.model.to(self.device)
        
        # Loss and optimizer
        self.criterion = nn.CrossEntropyLoss()
        # Only train the head
        self.optimizer = optim.Adam(self.model.classifier.parameters(), lr=0.001)

    def train(self, epochs: int = 20, model_save_path: str = "models/best_model.pth") -> Dict[str, List[float]]:
        os.makedirs(os.path.dirname(model_save_path), exist_ok=True)
        
        history = {"train_loss": [], "val_acc": []}
        best_val_acc = 0.0

        for epoch in range(epochs):
            # Training phase
            self.model.train()
            running_loss = 0.0
            for images, labels in self.train_loader:
                images, labels = images.to(self.device), labels.to(self.device)
                
                self.optimizer.zero_grad()
                outputs = self.model(images)
                loss = self.criterion(outputs, labels)
                loss.backward()
                self.optimizer.step()
                
                running_loss += loss.item() * images.size(0)
            
            epoch_loss = running_loss / len(self.train_loader.dataset)
            history["train_loss"].append(epoch_loss)

            # Validation phase
            val_acc = self.validate()
            history["val_acc"].append(val_acc)
            
            logger.info(f"Epoch {epoch+1}/{epochs} - Loss: {epoch_loss:.4f} - Val Acc: {val_acc:.4f}")
            
            if val_acc > best_val_acc:
                best_val_acc = val_acc
                torch.save(self.model.state_dict(), model_save_path)
                logger.info(f"Saved new best model with accuracy: {best_val_acc:.4f}")

        return history

    def validate(self) -> float:
        self.model.eval()
        correct = 0
        total = 0
        with torch.no_grad():
            for images, labels in self.val_loader:
                images, labels = images.to(self.device), labels.to(self.device)
                outputs = self.model(images)
                _, predicted = torch.max(outputs.data, 1)
                total += labels.size(0)
                correct += (predicted == labels).sum().item()
        
        return correct / total if total > 0 else 0.0
