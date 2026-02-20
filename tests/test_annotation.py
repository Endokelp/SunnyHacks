import os
import json
import torch
import pytest
from src.ml.annotator import AnnotationManager
from src.ml.dataset import MarginaliaDataset
from src.ml.schema import MotifType

@pytest.fixture
def annotator():
    return AnnotationManager(crops_dir="data/test_crops")

@pytest.fixture
def manifest_path(tmp_path):
    return str(tmp_path / "manifest.json")

def test_generate_manifest(annotator, manifest_path):
    detections = [
        {"crop_path": "data/crops/1/crop_0.jpg", "label": "dragon"},
        {"crop_path": "data/crops/1/crop_1.jpg", "label": "knight"}
    ]
    path = annotator.generate_manifest(detections, manifest_path)
    assert os.path.exists(path)
    
    with open(path, "r") as f:
        data = json.load(f)
        assert len(data) == 2
        assert data[0]["label"] == "dragon"

def test_load_manifest(annotator, manifest_path):
    detections = [{"crop_path": "test.jpg", "label": "flora"}]
    annotator.generate_manifest(detections, manifest_path)
    
    loaded = annotator.load_manifest(manifest_path)
    assert len(loaded) == 1
    assert loaded[0]["label"] == "flora"

def test_dataset_initialization(tmp_path):
    manifest = str(tmp_path / "manifest.json")
    # Item that doesn't exist on disk should be filtered out
    with open(manifest, "w") as f:
        json.dump([{"crop_path": "nonexistent.jpg", "label": "dragon"}], f)
        
    ds = MarginaliaDataset(manifest)
    assert len(ds) == 0

def test_dataset_get_default_transforms():
    train_tf = MarginaliaDataset.get_default_transforms(train=True)
    val_tf = MarginaliaDataset.get_default_transforms(train=False)
    assert train_tf is not None
    assert val_tf is not None
