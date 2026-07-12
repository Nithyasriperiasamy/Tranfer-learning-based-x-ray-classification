# 🫁 Chest X-ray Disease Detection using DenseNet

A deep learning-based web application that detects common chest diseases from chest X-ray images using a **DenseNet121** model. The application also generates **Grad-CAM visualizations** to explain model predictions and provides basic clinical recommendations based on the detected findings.

This project was developed to gain hands-on experience in medical image analysis, transfer learning, model interpretability, and deploying deep learning models as an interactive web application.

---

## Why I Built This

Medical image classification is one of the most impactful applications of deep learning. Through this project, I wanted to understand the complete workflow of building an AI-powered healthcare application—from preparing data and training a convolutional neural network to deploying a user-friendly interface for real-time inference.

Along the way, I also explored model explainability using Grad-CAM to make predictions more transparent and easier to interpret.

---

## Features

* Detects **12 chest diseases** from chest X-ray images
* DenseNet121-based multi-label image classification
* Confidence score for each predicted disease
* Grad-CAM heatmap for visual explanation
* Clinical recommendations based on predictions
* Upload X-ray images through a simple web interface
* Download prediction reports
* Responsive and easy-to-use interface

---

## Tech Stack

**Programming Language**

* Python

**Frameworks & Libraries**

* PyTorch
* Flask
* OpenCV
* NumPy
* Pandas
* Matplotlib
* Pillow

---

## Model Overview

The application uses **DenseNet121**, pretrained on ImageNet and fine-tuned for multi-label chest disease classification.

**Training Configuration**

* Input Size: 224 × 224
* Optimizer: Adam
* Loss Function: BCEWithLogitsLoss
* Data Augmentation:

  * Random Rotation
  * Horizontal Flip
  * Affine Transformation
  * Image Normalization

---

## Dataset

The model is trained using the **NIH Chest X-ray Dataset**, which contains over **100,000 frontal-view chest X-ray images** collected for research in automated disease detection.

The model predicts the following diseases:

* Atelectasis
* Cardiomegaly
* Effusion
* Infiltration
* Mass
* Nodule
* Pneumonia
* Pneumothorax
* Consolidation
* Emphysema
* Fibrosis
* Pleural Thickening

Dataset:
https://nihcc.app.box.com/v/ChestXray-NIHCC

---

## Project Structure

```text
xray-disease-detection/
│
├── app.py
├── train_model.py
├── requirements.txt
├── model/
│   ├── densenet_model.pth
│   └── classes.json
│
├── static/
│   ├── css/
│   └── js/
│
├── templates/
│   └── index.html
│
├── uploads/
└── README.md
```

---

## Results

The application performs end-to-end chest X-ray analysis by:

* Predicting one or more chest diseases
* Displaying confidence scores for each prediction
* Generating Grad-CAM heatmaps highlighting important image regions
* Providing basic clinical recommendations for the predicted findings

Since this is a **multi-label medical image classification** problem, evaluation is better represented using metrics such as **AUROC, Precision, Recall, and F1-score** rather than relying on overall accuracy alone.

---

## Running the Project

Clone the repository:

```bash
git clone https://github.com/<your-username>/xray-disease-detection.git

cd xray-disease-detection
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python app.py
```

Open your browser and visit:

```text
http://localhost:5000
```

---

## How It Works

1. Upload a chest X-ray image.
2. The image is preprocessed and resized.
3. DenseNet121 predicts one or more possible diseases.
4. Confidence scores are calculated.
5. Grad-CAM generates a heatmap highlighting influential regions.
6. The application displays predictions and corresponding recommendations.

---

## What I Learned

Working on this project helped me strengthen my understanding of:

* Transfer Learning with DenseNet121
* Multi-label image classification
* Medical image preprocessing
* Grad-CAM for model interpretability
* Building deep learning web applications using Flask
* Deploying AI models for real-world inference

---

## Future Improvements

* Evaluate using AUROC, Precision, Recall, and F1-score for each disease class
* Support DICOM image files
* Deploy using Docker and cloud platforms
* Optimize inference for faster predictions
* Improve explainability with additional visualization techniques
* Add patient history and report generation features

---

## Acknowledgements

* NIH Chest X-ray Dataset
* PyTorch
* Flask
* OpenCV
* DenseNet Research Paper
