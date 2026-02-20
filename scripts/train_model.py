import argparse
import os
import torch
from torch.utils.data import DataLoader, random_split
from src.ml.classifier import MotifClassifier
from src.ml.dataset import MarginaliaDataset
from src.ml.trainer import MotifTrainer
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TrainScript")

def main():
    parser = argparse.ArgumentParser(description="Train Motif Classifier")
    parser.add_argument("--data", type=str, default="data/crops/manifest.json", help="Path to manifest.json")
    parser.add_argument("--epochs", type=int, default=10, help="Number of epochs")
    parser.add_argument("--output", type=str, default="models/best_model.pth", help="Path to save best model")
    args = parser.parse_args()

    if not os.path.exists(args.data):
        logger.error(f"Manifest not found: {args.data}")
        return

    # Load dataset
    full_dataset = MarginaliaDataset(args.data, transform=MarginaliaDataset.get_default_transforms(train=True))
    
    if len(full_dataset) < 10:
        logger.warning(f"Dataset too small for training (size={len(full_dataset)}). Skipping.")
        return

    # Split into train/val
    train_size = int(0.8 * len(full_dataset))
    val_size = len(full_dataset) - train_size
    train_ds, val_ds = random_split(full_dataset, [train_size, val_size])
    
    # Update val transform to non-training
    val_ds.dataset.transform = MarginaliaDataset.get_default_transforms(train=False)

    train_loader = DataLoader(train_ds, batch_size=4, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=4, shuffle=False)

    # Initialize model and trainer
    classifier = MotifClassifier()
    # Ensure head is trainable
    for param in classifier.model.parameters():
        param.requires_grad = False
    for param in classifier.model.classifier.parameters():
        param.requires_grad = True

    trainer = MotifTrainer(classifier.model, train_loader, val_loader)
    
    logger.info(f"Starting training on {len(train_ds)} samples, validating on {len(val_ds)} samples...")
    trainer.train(epochs=args.epochs, model_save_path=args.output)
    logger.info("Training complete.")

if __name__ == "__main__":
    main()
