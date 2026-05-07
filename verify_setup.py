"""
Test script to verify Chest X-ray Disease Detection setup
Run this to check if everything is configured correctly
"""

import os
import sys
import json
import torch
import numpy as np

def print_section(title):
    """Print a section header"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def check_python_version():
    """Check Python version"""
    print_section("Python Version")
    version = sys.version
    print(f"✓ Python: {version}")
    
    major, minor = sys.version_info[:2]
    if major >= 3 and minor >= 8:
        print("✓ Python version compatible")
        return True
    else:
        print("✗ Python 3.8+ required")
        return False

def check_dependencies():
    """Check if all dependencies are installed"""
    print_section("Dependencies")
    
    dependencies = [
        ('Flask', 'flask'),
        ('PyTorch', 'torch'),
        ('Torchvision', 'torchvision'),
        ('NumPy', 'numpy'),
        ('Pillow', 'PIL'),
        ('OpenCV', 'cv2'),
        ('Pandas', 'pandas'),
        ('Scikit-learn', 'sklearn'),
    ]
    
    all_ok = True
    for name, module in dependencies:
        try:
            __import__(module)
            print(f"✓ {name} installed")
        except ImportError:
            print(f"✗ {name} NOT installed")
            all_ok = False
    
    return all_ok

def check_pytorch_setup():
    """Check PyTorch configuration"""
    print_section("PyTorch Configuration")
    
    print(f"✓ PyTorch version: {torch.__version__}")
    print(f"✓ CUDA available: {torch.cuda.is_available()}")
    
    if torch.cuda.is_available():
        print(f"✓ GPU Device: {torch.cuda.get_device_name(0)}")
        print(f"✓ GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
        print("✓ GPU will be used for inference")
    else:
        print("⚠ GPU not available - CPU will be used (slower)")
    
    return True

def check_directories():
    """Check if required directories exist"""
    print_section("Directory Structure")
    
    required_dirs = {
        'model': 'model/',
        'static': 'static/',
        'templates': 'templates/',
        'uploads': 'uploads/',
        'utils': 'utils/',
    }
    
    all_ok = True
    for name, path in required_dirs.items():
        if os.path.isdir(path):
            print(f"✓ {name} directory exists")
        else:
            print(f"✗ {name} directory missing")
            all_ok = False
    
    return all_ok

def check_files():
    """Check if required files exist"""
    print_section("Files")
    
    required_files = {
        'app.py': 'Flask application',
        'train_model.py': 'Training script',
        'requirements.txt': 'Dependencies',
        'templates/index.html': 'HTML template',
        'static/css/style.css': 'CSS styling',
        'static/js/script.js': 'JavaScript',
    }
    
    all_ok = True
    for path, description in required_files.items():
        if os.path.isfile(path):
            print(f"✓ {description} ({path})")
        else:
            print(f"✗ {description} ({path}) missing")
            all_ok = False
    
    return all_ok

def check_dataset():
    """Check if dataset is available"""
    print_section("Dataset")
    
    dataset_path = r"C:\Users\pp800\Downloads\archive"
    
    if os.path.isdir(dataset_path):
        print(f"✓ Dataset found at: {dataset_path}")
        
        # Check for required files
        csv_file = os.path.join(dataset_path, "Data_Entry_2017.csv")
        img_dir = os.path.join(dataset_path, "images-224")
        
        if os.path.isfile(csv_file):
            print(f"✓ CSV file found: Data_Entry_2017.csv")
            with open(csv_file, 'r') as f:
                lines = f.readlines()
                print(f"  Total entries: {len(lines) - 1}")
        else:
            print(f"✗ CSV file not found")
            return False
        
        if os.path.isdir(img_dir):
            print(f"✓ Images directory found: images-224/")
            num_images = len(os.listdir(img_dir))
            print(f"  Total images: {num_images}")
        else:
            print(f"✗ Images directory not found")
            return False
        
        return True
    else:
        print(f"✗ Dataset not found at: {dataset_path}")
        print("  Download dataset from NIH: https://www.nih.gov/news-events/news-releases/nih-clinical-center-provides-one-largest-publicly-available-chest-x-ray-datasets-ai-researchers")
        return False

def check_model():
    """Check if trained model exists"""
    print_section("Trained Model")
    
    model_file = "model/densenet_model.pth"
    classes_file = "model/classes.json"
    
    if os.path.isfile(model_file):
        size_mb = os.path.getsize(model_file) / (1024 * 1024)
        print(f"✓ Model file exists: {size_mb:.2f} MB")
    else:
        print(f"✗ Model file not found")
        print(f"  Run: python train_model.py")
        return False
    
    if os.path.isfile(classes_file):
        with open(classes_file, 'r') as f:
            classes = json.load(f)
            print(f"✓ Classes file exists: {len(classes)} diseases")
    else:
        print(f"✗ Classes file not found")
        return False
    
    return True

def test_flask_import():
    """Test Flask import and basic setup"""
    print_section("Flask Setup")
    
    try:
        from flask import Flask
        app = Flask(__name__)
        print("✓ Flask imported successfully")
        print("✓ Flask app created")
        return True
    except Exception as e:
        print(f"✗ Flask error: {e}")
        return False

def test_model_loading():
    """Test if model can be loaded"""
    print_section("Model Loading Test")
    
    try:
        from torchvision import models
        import torch
        
        print("Loading DenseNet121...")
        model = models.densenet121(pretrained=False)
        print("✓ DenseNet121 model created")
        
        # Modify for classification
        num_features = model.classifier.in_features
        model.classifier = torch.nn.Linear(num_features, 12)
        print("✓ Model head modified for 12 classes")
        
        # Try to load weights if available
        if os.path.isfile("model/densenet_model.pth"):
            device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
            model.load_state_dict(torch.load("model/densenet_model.pth", map_location=device))
            print("✓ Pre-trained weights loaded")
        
        print("✓ Model ready for inference")
        return True
    except Exception as e:
        print(f"✗ Model loading error: {e}")
        return False

def run_all_checks():
    """Run all checks"""
    print("\n")
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 10 + "CHEST X-RAY DETECTION - SETUP VERIFICATION" + " " * 6 + "║")
    print("╚" + "═" * 58 + "╝")
    
    results = {
        'Python Version': check_python_version(),
        'Dependencies': check_dependencies(),
        'PyTorch Setup': check_pytorch_setup(),
        'Directories': check_directories(),
        'Files': check_files(),
        'Dataset': check_dataset(),
        'Model': check_model(),
        'Flask Setup': test_flask_import(),
        'Model Loading': test_model_loading(),
    }
    
    # Print summary
    print_section("Summary")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for check, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {check}")
    
    print(f"\nTotal: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n✓✓✓ ALL CHECKS PASSED - READY TO RUN! ✓✓✓")
        print("\nNext steps:")
        print("1. If model not trained: python train_model.py")
        print("2. Run application: python app.py")
        print("3. Open browser: http://localhost:5000")
    else:
        print("\n✗✗✗ SOME CHECKS FAILED - FIX ISSUES ABOVE ✗✗✗")
        print("\nCommon fixes:")
        print("- Missing dependencies: pip install -r requirements.txt")
        print("- Missing dataset: Download from NIH")
        print("- Missing model: Train with python train_model.py")
        sys.exit(1)

if __name__ == "__main__":
    try:
        run_all_checks()
    except Exception as e:
        print(f"\n✗ Error during verification: {e}")
        sys.exit(1)
