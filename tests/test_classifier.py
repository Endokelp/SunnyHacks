import os
import torch
import pytest
from PIL import Image
from src.ml.classifier import MotifClassifier
from src.ml.schema import MotifType, MotifClassification

@pytest.fixture
def classifier():
    return MotifClassifier(device="cpu")

@pytest.fixture
def sample_image():
    # Use existing image if available, else skip
    base_dir = "data/images/b18035723"
    if os.path.exists(base_dir):
        images = [f for f in os.listdir(base_dir) if f.endswith(".jpg")]
        if images:
            return os.path.abspath(os.path.join(base_dir, images[0]))
    return None

def test_model_initialization(classifier):
    assert classifier.model is not None
    assert not classifier.model.training
    # Check output layer size
    num_classes = len(list(MotifType))
    assert classifier.model.classifier[1].out_features == num_classes

def test_predict_returns_valid_result(classifier, sample_image):
    if not sample_image:
        pytest.skip("No sample image found")
    
    result = classifier.predict(sample_image)
    assert isinstance(result, MotifClassification)
    assert result.motif_type in list(MotifType)
    assert 0 <= result.confidence <= 1.0

def test_predict_batch(classifier, sample_image):
    if not sample_image:
        pytest.skip("No sample image found")
    
    paths = [sample_image] * 2
    results = classifier.predict_batch(paths)
    assert len(results) == 2
    for res in results:
        assert isinstance(res, MotifClassification)
        assert res.motif_type in list(MotifType)

def test_get_top_k(classifier, sample_image):
    if not sample_image:
        pytest.skip("No sample image found")
    
    k = 3
    results = classifier.get_top_k(sample_image, k=k)
    assert len(results) == k
    for label, conf in results:
        assert label in list(MotifType)
        assert 0 <= conf <= 1.0
    
    # Assert sorted by confidence descending
    confidences = [c for l, c in results]
    assert confidences == sorted(confidences, reverse=True)

def test_preprocess(classifier, sample_image, tmp_path):
    if not sample_image:
        pytest.skip("No sample image found")
    
    tensor = classifier._preprocess(sample_image)
    assert isinstance(tensor, torch.Tensor)
    assert tensor.shape == (1, 3, 224, 224)
