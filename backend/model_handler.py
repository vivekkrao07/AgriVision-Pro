"""Wheat classification with an explicit low-memory demonstration mode."""
import logging
import math
import os
from threading import Lock

logger = logging.getLogger(__name__)
MODEL_NAME = 'wambugu71/crop_leaf_diseases_vit'
MODEL_LOADED = False
_classifier = None
_lock = Lock()


def _get_classifier():
    global _classifier, MODEL_LOADED
    with _lock:
        if _classifier is None:
            from transformers import pipeline
            _classifier = pipeline('image-classification', model=MODEL_NAME, device=-1)
            MODEL_LOADED = True
        return _classifier


def get_disease_prediction(image):
    default = 'demo' if os.getenv('RENDER') else 'model'
    mode = os.getenv('AGRIVISION_MODE', default).strip().lower()
    if mode == 'demo':
        return 'DEMO ONLY - image not analyzed', 0.0
    if mode != 'model':
        raise ValueError('AGRIVISION_MODE must be model or demo.')
    try:
        result = _get_classifier()(image.convert('RGB'), top_k=1)[0]
        label = str(result['label']).replace('___', ': ').replace('_', ' ')
        score = float(result['score'])
        if not math.isfinite(score) or not 0 <= score <= 1:
            raise ValueError('Invalid classifier score')
    except Exception as exc:
        logger.exception('Classification failed')
        raise RuntimeError('Classifier unavailable. No prediction was made.') from exc
    if 'wheat' not in label.lower():
        raise ValueError('No wheat class matched. Please use a clear wheat leaf image.')
    return label, score
