import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
import pytest
from src.ml.trainer import MotifTrainer

class MockModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.fc = nn.Linear(10, 2)
        # Mock what trainer expects
        self.classifier = nn.Sequential(nn.Linear(10, 2))
    
    def forward(self, x):
        return self.classifier(x)

@pytest.fixture
def mock_data():
    x = torch.randn(10, 10)
    y = torch.randint(0, 2, (10,))
    ds = TensorDataset(x, y)
    return DataLoader(ds, batch_size=2)

def test_trainer_init(mock_data):
    model = MockModel()
    trainer = MotifTrainer(model, mock_data, mock_data, device="cpu")
    assert trainer.model is not None
    assert isinstance(trainer.optimizer, torch.optim.Adam)

def test_validate(mock_data):
    model = MockModel()
    trainer = MotifTrainer(model, mock_data, mock_data, device="cpu")
    acc = trainer.validate()
    assert 0 <= acc <= 1.0

def test_train_loop(mock_data, tmp_path):
    model = MockModel()
    trainer = MotifTrainer(model, mock_data, mock_data, device="cpu")
    save_path = str(tmp_path / "model.pth")
    history = trainer.train(epochs=1, model_save_path=save_path)
    
    assert "train_loss" in history
    assert "val_acc" in history
    assert len(history["train_loss"]) == 1
    # Check if file was saved (if accidental success) or at least exists if we force save
    # In my trainer, it saves only if val_acc > best_val_acc (initially 0)
    # So it should save on first epoch if acc > 0.
