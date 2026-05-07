"""
Utility functions for Chest X-ray Disease Detection
"""

import os
import json
import cv2
import numpy as np
from PIL import Image
import torch
import torch.nn as nn
from torchvision import models
import logging

logger = logging.getLogger(__name__)

# ==================== IMAGE UTILITIES ====================

def load_image(image_path):
    """Load image from file"""
    try:
        image = Image.open(image_path).convert('RGB')
        return image
    except Exception as e:
        logger.error(f"Error loading image: {e}")
        return None

def resize_image(image, size=224):
    """Resize image to target size"""
    return image.resize((size, size), Image.Resampling.LANCZOS)

def normalize_image(image_array):
    """Normalize image using ImageNet statistics"""
    mean = np.array([0.485, 0.456, 0.406])
    std = np.array([0.229, 0.224, 0.225])
    
    image_normalized = (image_array / 255.0 - mean) / std
    return image_normalized

# ==================== MODEL UTILITIES ====================

def load_model_weights(model, weights_path, device='cpu'):
    """Load model weights from file"""
    try:
        state_dict = torch.load(weights_path, map_location=device)
        model.load_state_dict(state_dict)
        logger.info(f"✓ Model weights loaded from {weights_path}")
        return model
    except Exception as e:
        logger.error(f"Error loading model weights: {e}")
        return None

def save_model_weights(model, weights_path):
    """Save model weights to file"""
    try:
        os.makedirs(os.path.dirname(weights_path), exist_ok=True)
        torch.save(model.state_dict(), weights_path)
        logger.info(f"✓ Model weights saved to {weights_path}")
    except Exception as e:
        logger.error(f"Error saving model weights: {e}")

def load_classes(classes_path):
    """Load disease classes from JSON file"""
    try:
        with open(classes_path, 'r') as f:
            classes = json.load(f)
        return classes
    except Exception as e:
        logger.error(f"Error loading classes: {e}")
        return None

def save_classes(classes, classes_path):
    """Save disease classes to JSON file"""
    try:
        os.makedirs(os.path.dirname(classes_path), exist_ok=True)
        with open(classes_path, 'w') as f:
            json.dump(classes, f)
        logger.info(f"✓ Classes saved to {classes_path}")
    except Exception as e:
        logger.error(f"Error saving classes: {e}")

# ==================== VISUALIZATION ====================

def create_heatmap(heatmap_array, original_image, alpha=0.5):
    """Create heatmap overlay on original image"""
    try:
        # Normalize heatmap to 0-255
        heatmap = (heatmap_array * 255).astype(np.uint8)
        
        # Apply colormap
        heatmap_color = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
        
        # Overlay on original image
        overlay = cv2.addWeighted(original_image, 1 - alpha, heatmap_color, alpha, 0)
        
        return overlay
    except Exception as e:
        logger.error(f"Error creating heatmap: {e}")
        return None

def save_image(image, path):
    """Save image to file"""
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if isinstance(image, torch.Tensor):
            image = image.cpu().numpy()
        
        if isinstance(image, np.ndarray):
            if len(image.shape) == 3 and image.shape[2] == 3:
                image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            cv2.imwrite(path, image)
        elif isinstance(image, Image.Image):
            image.save(path)
        
        logger.info(f"✓ Image saved to {path}")
    except Exception as e:
        logger.error(f"Error saving image: {e}")

# ==================== METRICS ====================

def calculate_accuracy(predictions, targets):
    """Calculate accuracy for multi-label classification"""
    try:
        correct = (predictions == targets).sum().item()
        total = targets.numel()
        return correct / total
    except Exception as e:
        logger.error(f"Error calculating accuracy: {e}")
        return 0.0

def calculate_precision(predictions, targets):
    """Calculate precision for multi-label classification"""
    try:
        tp = ((predictions == 1) & (targets == 1)).sum().item()
        fp = ((predictions == 1) & (targets == 0)).sum().item()
        
        if tp + fp == 0:
            return 0.0
        
        return tp / (tp + fp)
    except Exception as e:
        logger.error(f"Error calculating precision: {e}")
        return 0.0

def calculate_recall(predictions, targets):
    """Calculate recall for multi-label classification"""
    try:
        tp = ((predictions == 1) & (targets == 1)).sum().item()
        fn = ((predictions == 0) & (targets == 1)).sum().item()
        
        if tp + fn == 0:
            return 0.0
        
        return tp / (tp + fn)
    except Exception as e:
        logger.error(f"Error calculating recall: {e}")
        return 0.0

# ==================== DATA UTILITIES ====================

def format_prediction_output(disease_name, confidence, severity, recommendation):
    """Format prediction output"""
    return {
        'disease': disease_name,
        'confidence': round(confidence * 100, 2),
        'severity': severity,
        'recommendation': recommendation
    }

def batch_predictions(predictions, threshold=0.3):
    """Filter predictions by confidence threshold"""
    return [p for p in predictions if p['confidence'] >= threshold]

def get_top_predictions(predictions, top_k=3):
    """Get top K predictions"""
    return sorted(predictions, key=lambda x: x['confidence'], reverse=True)[:top_k]

# ==================== FILE UTILITIES ====================

def ensure_directory(path):
    """Ensure directory exists"""
    try:
        os.makedirs(path, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"Error creating directory: {e}")
        return False

def get_file_size(file_path):
    """Get file size in MB"""
    try:
        size_bytes = os.path.getsize(file_path)
        return size_bytes / (1024 * 1024)
    except Exception as e:
        logger.error(f"Error getting file size: {e}")
        return 0.0

def cleanup_uploads(upload_folder, max_age_hours=24):
    """Clean up old uploaded files"""
    import time
    try:
        now = time.time()
        for filename in os.listdir(upload_folder):
            filepath = os.path.join(upload_folder, filename)
            if os.path.isfile(filepath):
                if os.stat(filepath).st_mtime < now - (max_age_hours * 3600):
                    os.remove(filepath)
                    logger.info(f"Removed old upload: {filename}")
    except Exception as e:
        logger.error(f"Error cleaning uploads: {e}")

# ==================== DEVICE UTILITIES ====================

def get_device():
    """Get available device (GPU or CPU)"""
    if torch.cuda.is_available():
        device = torch.device('cuda')
        logger.info(f"✓ GPU available: {torch.cuda.get_device_name(0)}")
    else:
        device = torch.device('cpu')
        logger.info("Using CPU")
    
    return device

def print_device_info():
    """Print device information"""
    print("=" * 50)
    print("DEVICE INFORMATION")
    print("=" * 50)
    print(f"PyTorch version: {torch.__version__}")
    print(f"CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"GPU Device: {torch.cuda.get_device_name(0)}")
        print(f"CUDA version: {torch.version.cuda}")
        print(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
    print("=" * 50)

# ==================== VALIDATION ====================

def validate_image_file(file):
    """Validate uploaded image file"""
    allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
    max_size_mb = 50
    
    # Check extension
    if '.' not in file.filename:
        return False, "No file extension"
    
    ext = file.filename.rsplit('.', 1)[1].lower()
    if ext not in allowed_extensions:
        return False, f"Invalid extension. Allowed: {', '.join(allowed_extensions)}"
    
    # Check size
    file.seek(0, os.SEEK_END)
    size_bytes = file.tell()
    size_mb = size_bytes / (1024 * 1024)
    
    if size_mb > max_size_mb:
        return False, f"File too large. Maximum size: {max_size_mb}MB"
    
    file.seek(0)
    return True, "Valid"

# ==================== LOGGING ====================

def setup_logging(log_file='app.log', level=logging.INFO):
    """Setup logging configuration"""
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # File handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    
    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

# ==================== CONFIGURATION ====================

class Config:
    """Application configuration"""
    
    # Flask
    DEBUG = False
    TESTING = False
    SECRET_KEY = 'your-secret-key-change-this'
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB
    
    # Paths
    MODEL_PATH = 'model/densenet_model.pth'
    CLASSES_PATH = 'model/classes.json'
    UPLOAD_FOLDER = 'uploads'
    
    # Model
    IMG_SIZE = 224
    BATCH_SIZE = 32
    LEARNING_RATE = 0.001
    EPOCHS = 50
    
    # Device
    DEVICE = get_device()
    
    # Inference
    CONFIDENCE_THRESHOLD = 0.3
    TOP_K = 3

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True

# Get config based on environment
def get_config(env='production'):
    """Get configuration based on environment"""
    if env == 'development':
        return DevelopmentConfig()
    elif env == 'testing':
        return TestingConfig()
    else:
        return ProductionConfig()
