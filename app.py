"""
Flask Backend for Chest X-ray Disease Detection
Handles model loading, predictions, and API endpoints
"""

import os
import json
import base64
import numpy as np
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
from io import BytesIO
import cv2
import torch.nn.functional as F
from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
from datetime import datetime
import logging
from functools import wraps
import hashlib
import sqlite3

# ==================== CONFIGURATION ====================

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
CORS(app)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create uploads folder
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ==================== DEVICE & MODEL SETUP ====================

DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
MODEL_PATH = "model/densenet_model.pth"
CLASSES_PATH = "model/classes.json"
IMG_SIZE = 224

# Load disease classes
with open(CLASSES_PATH, 'r') as f:
    DISEASE_CLASSES = json.load(f)

NUM_CLASSES = len(DISEASE_CLASSES)

# Severity mapping - UPDATED TO MATCH ACTUAL CLASSES
SEVERITY_MAP = {
    'Atelectasis': 'MEDIUM',
    'Cardiomegaly': 'HIGH',
    'Consolidation': 'HIGH',
    'Edema': 'HIGH',
    'Effusion': 'MEDIUM',
    'Emphysema': 'MEDIUM',
    'Fibrosis': 'LOW',
    'Hernia': 'LOW',
    'Infiltration': 'MEDIUM',
    'Mass': 'HIGH',
    'Nodule': 'MEDIUM',
    'Pneumonia': 'HIGH'
}

# Clinical recommendations - UPDATED
RECOMMENDATIONS = {
    'Atelectasis': 'Partial or complete collapse of lung tissue detected. This may resolve with deep breathing exercises and coughing. Encouragement of mobilization and lung expansion maneuvers is recommended. Follow-up imaging may be needed.',
    'Cardiomegaly': 'Enlarged heart detected. This may indicate heart failure or other cardiac conditions. Immediate cardiology consultation is strongly recommended. Echocardiogram and additional cardiac testing should be performed urgently.',
    'Consolidation': 'Lung consolidation (solidification) is present. This often indicates pneumonia or other acute pulmonary conditions. Antibiotic therapy may be needed. Follow-up chest X-ray should be obtained in 2-4 weeks.',
    'Edema': 'Pulmonary edema (fluid in lungs) detected. This indicates serious cardiopulmonary distress and requires immediate medical evaluation. Treatment depends on underlying cause. Urgent specialist consultation recommended.',
    'Effusion': 'Pleural effusion (fluid around the lungs) is detected. Ultrasound or CT to characterize the fluid is recommended. Treatment depends on the underlying cause. Follow-up imaging should be performed.',
    'Emphysema': 'Emphysematous changes are present. This indicates chronic obstructive pulmonary disease (COPD). Pulmonary function testing is recommended. Smoking cessation is critical if applicable.',
    'Fibrosis': 'Lung fibrosis (scarring) is present. This indicates chronic lung disease. Pulmonary function tests and additional imaging such as high-resolution CT may be needed. Specialist evaluation is recommended.',
    'Hernia': 'A hernia has been detected. Clinical correlation and follow-up imaging may be needed depending on location and size. Specialist consultation recommended for treatment planning.',
    'Infiltration': 'Infiltrative pattern observed in lung tissue. This could indicate infection, inflammation, or other pathology. Serial imaging is recommended to monitor progression or resolution.',
    'Mass': 'An abnormal mass has been detected on the X-ray. This requires urgent further investigation. CT scan or other advanced imaging is recommended. Referral to oncology may be necessary.',
    'Nodule': 'A pulmonary nodule has been found. If new or enlarging, follow-up CT imaging is recommended. Size and characteristics will determine follow-up interval. Comparison with prior studies is important.',
    'Pneumonia': 'Pneumonic infiltrates are present. Immediate medical evaluation is required. Antibiotic treatment should be initiated. Follow-up imaging in 2-4 weeks is recommended to ensure resolution.'
}

# ==================== MODEL CLASSES ====================

class DenseNetClassifier(nn.Module):
    def __init__(self, num_classes=12, pretrained=True):
        super(DenseNetClassifier, self).__init__()
        self.densenet = models.densenet121(pretrained=pretrained)
        num_features = self.densenet.classifier.in_features
        self.densenet.classifier = nn.Linear(num_features, num_classes)
        
    def forward(self, x):
        return self.densenet(x)

# ==================== GRAD-CAM ====================

class GradCAM:
    """Gradient-weighted Class Activation Mapping for model interpretability"""
    
    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None
        
        # Register hooks
        target_layer.register_forward_hook(self.save_activation)
        target_layer.register_full_backward_hook(self.save_gradient)
    
    def save_activation(self, module, input, output):
        self.activations = output.detach()
    
    def save_gradient(self, module, grad_input, grad_output):
        self.gradients = grad_output[0].detach()
    
    def generate_cam(self, input_tensor, class_idx):
        """Generate CAM for specific class"""
        try:
            self.model.eval()
            self.model.zero_grad()
            
            # Ensure input requires grad
            input_tensor_clone = input_tensor.clone().detach().requires_grad_(True)
            
            # Forward pass
            output = self.model(input_tensor_clone)
            
            # Backward pass
            target = output[0, class_idx]
            target.backward(retain_graph=True)
            
            # Check if hooks captured data
            if self.gradients is None or self.activations is None:
                logger.warning("Gradients or activations not captured, generating fallback")
                return np.ones((IMG_SIZE, IMG_SIZE), dtype=np.float32) * 0.5
            
            gradients = self.gradients[0].cpu().data.numpy()
            activations = self.activations[0].cpu().data.numpy()
            
            # Calculate CAM
            weights = np.mean(gradients, axis=(1, 2))
            cam = np.zeros(activations.shape[1:], dtype=np.float32)
            
            for i, w in enumerate(weights):
                cam += w * activations[i]
            
            cam = np.maximum(cam, 0)
            cam = cv2.resize(cam, (IMG_SIZE, IMG_SIZE))
            cam_min = cam.min()
            cam_max = cam.max()
            
            if cam_max > cam_min:
                cam = (cam - cam_min) / (cam_max - cam_min)
            else:
                cam = np.ones_like(cam) * 0.5
            
            return cam
        except Exception as e:
            logger.error(f"Error in generate_cam: {e}")
            return np.ones((IMG_SIZE, IMG_SIZE), dtype=np.float32) * 0.5

# ==================== DATABASE ====================

def init_db():
    """Initialize SQLite database for prediction history"""
    try:
        conn = sqlite3.connect('predictions.db')
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS predictions
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      timestamp TEXT,
                      disease TEXT,
                      confidence REAL,
                      severity TEXT,
                      user_id TEXT)''')
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"Database error: {e}")

def save_prediction(disease, confidence, severity, user_id='guest'):
    """Save prediction to history"""
    try:
        conn = sqlite3.connect('predictions.db')
        c = conn.cursor()
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        c.execute('''INSERT INTO predictions (timestamp, disease, confidence, severity, user_id)
                     VALUES (?, ?, ?, ?, ?)''',
                  (timestamp, disease, confidence, severity, user_id))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"Error saving prediction: {e}")

# ==================== MODEL LOADING ====================

def load_model():
    """Load the trained model"""
    try:
        model = DenseNetClassifier(num_classes=NUM_CLASSES, pretrained=False)
        model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
        model = model.to(DEVICE)
        model.eval()
        logger.info("✓ Model loaded successfully")
        return model
    except Exception as e:
        logger.error(f"Error loading model: {e}")
        return None

# Load model on startup
MODEL = load_model()

# ==================== IMAGE PREPROCESSING ====================

def preprocess_image(image):
    """Preprocess image for model inference"""
    transform = transforms.Compose([
        transforms.Resize((IMG_SIZE, IMG_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                           std=[0.229, 0.224, 0.225])
    ])
    
    if isinstance(image, str):
        # Base64 encoded image
        image_data = base64.b64decode(image)
        image = Image.open(BytesIO(image_data)).convert('RGB')
    elif isinstance(image, bytes):
        image = Image.open(BytesIO(image)).convert('RGB')
    elif not isinstance(image, Image.Image):
        image = Image.fromarray(image).convert('RGB')
    
    return transform(image).unsqueeze(0).to(DEVICE)

# ==================== PREDICTION ====================

def predict(image_tensor):
    """Make prediction on image"""
    try:
        with torch.no_grad():
            output = MODEL(image_tensor)
            probabilities = torch.sigmoid(output).cpu().numpy()[0]
        return probabilities
    except Exception as e:
        logger.error(f"Prediction execution error: {type(e).__name__}: {str(e)}")
        raise

# ==================== ROUTES ====================

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/api/predict', methods=['POST'])
def predict_api():
    """API endpoint for predictions"""
    try:
        # Check if model is loaded
        if MODEL is None:
            return jsonify({
                'error': 'Model not loaded. Please train the model first.',
                'success': False
            }), 500
        
        # Get image from request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided', 'success': False}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected', 'success': False}), 400
        
        # Validate file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
        if '.' not in file.filename or \
           file.filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
            return jsonify({'error': 'Invalid file type. Please upload an image.', 'success': False}), 400
        
        # Read image
        logger.info(f"Processing image: {file.filename}")
        image_bytes = file.read()
        image = Image.open(BytesIO(image_bytes)).convert('RGB')
        logger.info(f"Image loaded: {image.size}")
        
        # Preprocess
        image_tensor = preprocess_image(image)
        logger.info(f"Image tensor shape: {image_tensor.shape}")
        
        # Predict
        probabilities = predict(image_tensor)
        logger.info(f"Probabilities shape: {probabilities.shape}")
        
        # Get top 3 predictions
        top_indices = np.argsort(probabilities)[-3:][::-1]
        predictions = []
        
        for idx in top_indices:
            disease = DISEASE_CLASSES[str(int(idx))]
            confidence_prob = float(probabilities[idx])
            confidence_pct = confidence_prob * 100
            
            # Determine severity based on confidence
            if confidence_pct >= 70:
                severity = 'HIGH'
            elif confidence_pct >= 50:
                severity = 'MEDIUM'
            else:
                severity = 'LOW'
            
            # Only include predictions above threshold
            if confidence_prob > 0.3:
                predictions.append({
                    'disease': disease,
                    'confidence': round(confidence_pct, 2),
                    'severity': severity,
                    'recommendation': RECOMMENDATIONS.get(disease, 'Consult a healthcare provider.')
                })
        
        # Get top prediction
        if predictions:
            top_prediction = predictions[0]
            # Save to history
            save_prediction(top_prediction['disease'], 
                          top_prediction['confidence'],
                          top_prediction['severity'])
        else:
            return jsonify({
                'error': 'No diseases detected with sufficient confidence',
                'success': False
            }), 400
        
        # Generate Grad-CAM visualization
        heatmap_b64 = None
        try:
            logger.info(f"Generating Grad-CAM for class {int(top_indices[0])}")
            target_layer = MODEL.densenet.features[-1]
            grad_cam = GradCAM(MODEL, target_layer)
            cam = grad_cam.generate_cam(image_tensor, int(top_indices[0]))
            
            logger.info(f"CAM generated: shape={cam.shape}, min={cam.min()}, max={cam.max()}")
            
            # Convert CAM to heatmap
            heatmap = cv2.applyColorMap(np.uint8(255 * cam), cv2.COLORMAP_JET)
            heatmap = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)
            logger.info(f"Heatmap created: shape={heatmap.shape}")
            
            # Overlay on original image
            original_array = np.array(image.resize((IMG_SIZE, IMG_SIZE)))
            overlay = cv2.addWeighted(original_array, 0.6, heatmap, 0.4, 0)
            logger.info(f"Overlay created: shape={overlay.shape}")
            
            # Convert to base64
            _, buffer = cv2.imencode('.png', cv2.cvtColor(overlay, cv2.COLOR_RGB2BGR))
            heatmap_b64 = base64.b64encode(buffer).decode('utf-8')
            logger.info(f"Grad-CAM visualization generated successfully: {len(heatmap_b64)} bytes")
        except Exception as e:
            logger.error(f"Error generating Grad-CAM: {type(e).__name__}: {str(e)}", exc_info=True)
            heatmap_b64 = None
        
        return jsonify({
            'success': True,
            'predictions': predictions,
            'top_prediction': top_prediction,
            'heatmap': heatmap_b64,
            'message': f"Detected: {top_prediction['disease']} ({top_prediction['confidence']}%)"
        }), 200
    
    except Exception as e:
        logger.error(f"Prediction error: {type(e).__name__}: {str(e)}", exc_info=True)
        return jsonify({
            'error': str(e),
            'success': False
        }), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get prediction history"""
    try:
        conn = sqlite3.connect('predictions.db')
        c = conn.cursor()
        c.execute('SELECT * FROM predictions ORDER BY timestamp DESC LIMIT 50')
        rows = c.fetchall()
        conn.close()
        
        history = []
        for row in rows:
            history.append({
                'id': row[0],
                'timestamp': row[1],
                'disease': row[2],
                'confidence': row[3],
                'severity': row[4]
            })
        
        return jsonify({'success': True, 'history': history}), 200
    
    except Exception as e:
        return jsonify({'error': str(e), 'success': False}), 500

@app.route('/api/clear-history', methods=['POST'])
def clear_history():
    """Clear prediction history"""
    try:
        conn = sqlite3.connect('predictions.db')
        c = conn.cursor()
        c.execute('DELETE FROM predictions')
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'History cleared'}), 200
    except Exception as e:
        return jsonify({'error': str(e), 'success': False}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': MODEL is not None,
        'device': str(DEVICE),
        'timestamp': datetime.now().isoformat()
    }), 200

# ==================== ERROR HANDLERS ====================

@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum size is 50MB.', 'success': False}), 413

@app.errorhandler(500)
def internal_error(e):
    logger.error(f"Internal error: {e}")
    return jsonify({'error': 'Internal server error', 'success': False}), 500

# ==================== MAIN ====================

if __name__ == '__main__':
    # Initialize database
    init_db()
    
    print("=" * 50)
    print("CHEST X-RAY DISEASE DETECTION API")
    print("=" * 50)
    print(f"Device: {DEVICE}")
    print(f"Model loaded: {MODEL is not None}")
    print(f"Disease classes: {NUM_CLASSES}")
    print("=" * 50)
    
    # Run Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)
