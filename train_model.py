"""
Chest X-ray Disease Detection Model Training Script
Uses DenseNet121 with multi-label classification for 12 diseases
"""

import os
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import models, transforms
from PIL import Image
import json
from pathlib import Path
import argparse
from tqdm import tqdm
from sklearn.preprocessing import MultiLabelBinarizer
import warnings
warnings.filterwarnings('ignore')

# ==================== CONFIGURATION ====================

DATASET_PATH = r"C:\Users\pp800\Downloads\archive"
MODEL_SAVE_PATH = "model/densenet_model.pth"
CLASSES_PATH = "model/classes.json"
IMG_SIZE = 224
BATCH_SIZE = 32
EPOCHS = 50
LEARNING_RATE = 0.001
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Top 12 disease classes
DISEASE_CLASSES = [
    'Atelectasis',
    'Cardiomegaly',
    'Effusion',
    'Infiltration',
    'Mass',
    'Nodule',
    'Pneumonia',
    'Pneumothorax',
    'Consolidation',
    'Emphysema',
    'Fibrosis',
    'Pleural Thickening'
]

# ==================== DATASET CLASS ====================

class ChestXrayDataset(Dataset):
    def __init__(self, csv_file, img_dir, transforms=None, disease_classes=None):
        """
        Args:
            csv_file: Path to the csv file with annotations
            img_dir: Path to the image directory
            transforms: Transforms to apply to images
            disease_classes: List of disease classes to use
        """
        self.df = pd.read_csv(csv_file)
        self.img_dir = img_dir
        self.transforms = transforms
        self.disease_classes = disease_classes or DISEASE_CLASSES
        
        # Create label binarizer
        self.mlb = MultiLabelBinarizer(classes=self.disease_classes)
        
        # Prepare labels
        self.prepare_labels()
        
    def prepare_labels(self):
        """Convert string labels to multi-hot vectors"""
        labels_list = []
        
        for idx, row in self.df.iterrows():
            finding_labels = row['Finding Labels']
            
            if finding_labels == 'No Finding':
                labels = ['No Finding']
            else:
                labels = finding_labels.split('|')
            
            # Filter to only include classes we care about
            labels = [l.strip() for l in labels if l.strip() in self.disease_classes]
            
            labels_list.append(labels)
        
        # Create binary matrix
        self.labels = self.mlb.fit_transform(labels_list)
        
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx):
        # Get image
        img_name = self.df.iloc[idx]['Image Index']
        img_path = os.path.join(self.img_dir, img_name)
        
        # Handle missing images
        if not os.path.exists(img_path):
            # Return a random valid image instead
            valid_idx = np.random.randint(0, len(self.df))
            return self.__getitem__(valid_idx)
        
        image = Image.open(img_path).convert('RGB')
        
        if self.transforms:
            image = self.transforms(image)
        
        # Get labels
        label = torch.FloatTensor(self.labels[idx])
        
        return image, label

# ==================== MODEL ====================

class DenseNetClassifier(nn.Module):
    def __init__(self, num_classes=12, pretrained=True):
        super(DenseNetClassifier, self).__init__()
        
        # Load pretrained DenseNet121
        self.densenet = models.densenet121(pretrained=pretrained)
        
        # Modify final layer for multi-label classification
        num_features = self.densenet.classifier.in_features
        self.densenet.classifier = nn.Linear(num_features, num_classes)
        
    def forward(self, x):
        return self.densenet(x)

# ==================== TRAINING FUNCTIONS ====================

def train_epoch(model, train_loader, criterion, optimizer, device):
    """Train for one epoch"""
    model.train()
    total_loss = 0
    
    progress_bar = tqdm(train_loader, desc="Training")
    for images, labels in progress_bar:
        images = images.to(device)
        labels = labels.to(device)
        
        # Forward pass
        outputs = model(images)
        loss = criterion(outputs, labels)
        
        # Backward pass
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        
        total_loss += loss.item()
        progress_bar.set_postfix({'loss': loss.item()})
    
    return total_loss / len(train_loader)

def validate(model, val_loader, criterion, device):
    """Validate model"""
    model.eval()
    total_loss = 0
    
    with torch.no_grad():
        for images, labels in tqdm(val_loader, desc="Validating"):
            images = images.to(device)
            labels = labels.to(device)
            
            outputs = model(images)
            loss = criterion(outputs, labels)
            total_loss += loss.item()
    
    return total_loss / len(val_loader)

def train_model():
    """Main training function"""
    
    print("=" * 50)
    print("CHEST X-RAY DISEASE DETECTION - MODEL TRAINING")
    print("=" * 50)
    
    # Create directories
    os.makedirs("model", exist_ok=True)
    
    # Define transforms
    train_transforms = transforms.Compose([
        transforms.Resize((IMG_SIZE, IMG_SIZE)),
        transforms.RandomRotation(15),
        transforms.RandomHorizontalFlip(),
        transforms.RandomAffine(degrees=0, translate=(0.1, 0.1)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                           std=[0.229, 0.224, 0.225])
    ])
    
    val_transforms = transforms.Compose([
        transforms.Resize((IMG_SIZE, IMG_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                           std=[0.229, 0.224, 0.225])
    ])
    
    # Create dataset
    print("\nLoading dataset...")
    csv_file = os.path.join(DATASET_PATH, "Data_Entry_2017.csv")
    img_dir = os.path.join(DATASET_PATH, "images-224")
    
    dataset = ChestXrayDataset(csv_file, img_dir, transforms=train_transforms)
    
    # Split into train and validation
    train_size = int(0.8 * len(dataset))
    val_size = len(dataset) - train_size
    train_dataset, val_dataset = torch.utils.data.random_split(
        dataset, [train_size, val_size]
    )
    
    # Create dataloaders
    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False)
    
    print(f"Training samples: {len(train_dataset)}")
    print(f"Validation samples: {len(val_dataset)}")
    print(f"Disease classes: {len(DISEASE_CLASSES)}")
    
    # Create model
    print("\nCreating model...")
    model = DenseNetClassifier(num_classes=len(DISEASE_CLASSES), pretrained=True)
    model = model.to(DEVICE)
    print(f"Device: {DEVICE}")
    
    # Define loss and optimizer
    criterion = nn.BCEWithLogitsLoss()
    optimizer = optim.Adam(model.parameters(), lr=LEARNING_RATE)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='min', factor=0.5, patience=3, verbose=True
    )
    
    # Training loop
    print("\nStarting training...")
    best_val_loss = float('inf')
    
    for epoch in range(EPOCHS):
        print(f"\n--- Epoch {epoch+1}/{EPOCHS} ---")
        
        train_loss = train_epoch(model, train_loader, criterion, optimizer, DEVICE)
        val_loss = validate(model, val_loader, criterion, DEVICE)
        
        print(f"Train Loss: {train_loss:.4f}")
        print(f"Val Loss: {val_loss:.4f}")
        
        scheduler.step(val_loss)
        
        # Save best model
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            torch.save(model.state_dict(), MODEL_SAVE_PATH)
            print(f"✓ Best model saved (Val Loss: {val_loss:.4f})")
    
    # Save classes
    with open(CLASSES_PATH, 'w') as f:
        json.dump(DISEASE_CLASSES, f)
    
    print("\n" + "=" * 50)
    print("TRAINING COMPLETE!")
    print(f"Model saved to: {MODEL_SAVE_PATH}")
    print(f"Classes saved to: {CLASSES_PATH}")
    print("=" * 50)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--epochs', type=int, default=EPOCHS)
    parser.add_argument('--batch_size', type=int, default=BATCH_SIZE)
    parser.add_argument('--lr', type=float, default=LEARNING_RATE)
    args = parser.parse_args()
    
    EPOCHS = args.epochs
    BATCH_SIZE = args.batch_size
    LEARNING_RATE = args.lr
    
    train_model()
