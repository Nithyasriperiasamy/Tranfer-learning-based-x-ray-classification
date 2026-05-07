# Deployment Guide

Complete guide for deploying Chest X-ray Disease Detection to production.

## Overview

This application can be deployed to multiple cloud platforms:
- ✅ Render
- ✅ Railway
- ✅ HuggingFace Spaces
- ✅ AWS EC2
- ✅ Google Cloud
- ✅ Azure
- ✅ DigitalOcean

---

## 🚀 Deployment Option 1: Render (Recommended)

### Why Render?
- ✅ Free tier available
- ✅ Easy GitHub integration
- ✅ Automatic deployments
- ✅ Built-in SSL/HTTPS
- ✅ Environment variables

### Step-by-Step

1. **Create Render Account**
   - Go to https://render.com
   - Sign up with GitHub account

2. **Connect GitHub Repository**
   - Create a new GitHub repository
   - Push your code:
     ```bash
     git init
     git add .
     git commit -m "Initial commit"
     git branch -M main
     git remote add origin https://github.com/YOUR_USERNAME/xray-detection.git
     git push -u origin main
     ```

3. **Create New Web Service**
   - Go to Render Dashboard
   - Click "New +"
   - Select "Web Service"
   - Connect GitHub repository
   - Select main branch

4. **Configure Build Settings**
   ```
   Build Command: pip install -r requirements.txt
   Start Command: gunicorn app:app
   ```

5. **Set Environment Variables**
   - Go to "Environment" tab
   - Add variables:
     ```
     FLASK_ENV=production
     PYTHON_VERSION=3.10
     SECRET_KEY=your-secure-random-string
     ```

6. **Configure Resources**
   - **Free Tier**: 0.5 GB RAM (works for inference)
   - **Paid Tier**: 1+ GB RAM (recommended for training)

7. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment (5-10 minutes)
   - Access at: https://your-app-name.onrender.com

### Model Download Optimization

Since model is large (~32MB), add to deploy script:

Create `render.yaml`:
```yaml
services:
  - type: web
    name: xray-detection
    env: python
    plan: standard
    buildCommand: pip install -r requirements.txt && python download_model.py
    startCommand: gunicorn app:app
    envVars:
      - key: PYTHON_VERSION
        value: "3.10"
```

---

## 🚀 Deployment Option 2: Railway

### Advantages
- ✅ Generous free tier (~5/month)
- ✅ GitHub integration
- ✅ Easy environment setup
- ✅ PostgreSQL/MySQL available

### Step-by-Step

1. **Create Railway Account**
   - Go to https://railway.app
   - Sign up with GitHub

2. **Create New Project**
   - Click "Create a new project"
   - Select "Deploy from GitHub repo"
   - Choose your repository

3. **Configure**
   - Railway auto-detects Python
   - Automatically reads requirements.txt
   - Creates needed services

4. **Set Environment Variables**
   - In Railway dashboard:
   - Click "Variables"
   - Add `PYTHON_VERSION=3.10`
   - Add `FLASK_ENV=production`

5. **Deploy**
   - Push to GitHub
   - Railway auto-deploys
   - Access at provided URL

---

## 🚀 Deployment Option 3: HuggingFace Spaces

### Best For
- ✅ ML projects
- ✅ Gradio/Streamlit apps
- ✅ Free hosting
- ✅ GPU available

### Create Space

1. **Go to HuggingFace**
   - https://huggingface.co/spaces

2. **Create New Space**
   - Name: `xray-detection`
   - License: OpenRAIL-M
   - Space SDK: Docker

3. **Upload Files**
   ```bash
   git clone https://huggingface.co/spaces/USERNAME/xray-detection
   cd xray-detection
   # Copy all project files
   git add .
   git commit -m "Initial commit"
   git push
   ```

4. **Configure Dockerfile**
   - Should already be created
   - Push with your project

5. **Access**
   - https://huggingface.co/spaces/USERNAME/xray-detection

---

## 🚀 Deployment Option 4: Docker (Any Platform)

### Build Docker Image

```bash
docker build -t xray-detection:latest .
```

### Run Locally

```bash
docker run -p 5000:5000 xray-detection:latest
```

### Deploy to Docker Hub

```bash
# Login to Docker Hub
docker login

# Tag image
docker tag xray-detection:latest YOUR_USERNAME/xray-detection:latest

# Push
docker push YOUR_USERNAME/xray-detection:latest

# Others can run
docker run -p 5000:5000 YOUR_USERNAME/xray-detection:latest
```

### AWS ECR

```bash
# Create ECR repository
aws ecr create-repository --repository-name xray-detection

# Get login token
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 123456789.dkr.ecr.us-east-1.amazonaws.com

# Tag image
docker tag xray-detection:latest 123456789.dkr.ecr.us-east-1.amazonaws.com/xray-detection:latest

# Push
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/xray-detection:latest
```

---

## 🚀 Deployment Option 5: AWS EC2

### Create EC2 Instance

1. **Launch Instance**
   - AMI: Ubuntu 22.04 LTS
   - Type: t3.medium (free tier) or t3.large
   - Security Group: Open ports 80, 443, 5000

2. **Connect via SSH**
   ```bash
   ssh -i your-key.pem ec2-user@your-instance-ip
   ```

3. **Setup Environment**
   ```bash
   # Update system
   sudo apt update && sudo apt upgrade -y
   
   # Install Python and dependencies
   sudo apt install -y python3-pip python3-venv
   sudo apt install -y build-essential libopencv-dev python3-opencv
   
   # Clone repository
   git clone https://github.com/YOUR_USERNAME/xray-detection.git
   cd xray-detection
   
   # Setup
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   pip install gunicorn
   ```

4. **Run with Gunicorn**
   ```bash
   gunicorn --workers 4 --bind 0.0.0.0:5000 app:app
   ```

5. **Setup Nginx Reverse Proxy**
   ```bash
   sudo apt install -y nginx
   ```

   Create `/etc/nginx/sites-available/default`:
   ```nginx
   server {
       listen 80;
       server_name _;
       
       location / {
           proxy_pass http://127.0.0.1:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

   ```bash
   sudo systemctl start nginx
   sudo systemctl enable nginx
   ```

6. **Add SSL (Let's Encrypt)**
   ```bash
   sudo apt install -y certbot python3-certbot-nginx
   sudo certbot --nginx -d yourdomain.com
   ```

---

## 🚀 Deployment Option 6: Google Cloud Run

### Deploy

```bash
# Create project
gcloud projects create xray-detection

# Set project
gcloud config set project xray-detection

# Build image
gcloud builds submit --tag gcr.io/xray-detection/app

# Deploy
gcloud run deploy xray-detection \
  --image gcr.io/xray-detection/app \
  --platform managed \
  --region us-central1 \
  --memory 2Gi \
  --allow-unauthenticated
```

---

## 🚀 Deployment Option 7: Azure App Service

### Deploy

```bash
# Install Azure CLI
# https://docs.microsoft.com/en-us/cli/azure/install-azure-cli

# Login
az login

# Create resource group
az group create --name xray-rg --location eastus

# Create app service plan
az appservice plan create --name xray-plan --resource-group xray-rg

# Deploy
az webapp deployment source config-zip \
  --resource-group xray-rg \
  --name xray-app \
  --src deploy.zip
```

---

## 🚀 Deployment Option 8: DigitalOcean App Platform

### Deploy

1. **Connect Repository**
   - Go to DigitalOcean
   - Click "Apps"
   - Select GitHub repository

2. **Configure**
   - Auto-detects Python/Dockerfile
   - Set environment variables

3. **Deploy**
   - Click "Deploy"
   - Wait for build and deployment

---

## Pre-Deployment Checklist

Before deploying, verify:

- [ ] Test locally: `python app.py`
- [ ] Run verification: `python verify_setup.py`
- [ ] Update `SECRET_KEY` in app.py
- [ ] Set `FLASK_DEBUG = False`
- [ ] All dependencies in requirements.txt
- [ ] Model file included or download mechanism
- [ ] Static files (CSS, JS) in place
- [ ] Environment variables documented

---

## Post-Deployment Steps

1. **Test Endpoints**
   ```bash
   # Health check
   curl https://your-app-url/api/health
   
   # Test prediction
   curl -X POST -F "file=@test.jpg" https://your-app-url/api/predict
   ```

2. **Monitor Logs**
   - Check application logs
   - Monitor error rates
   - Check memory/CPU usage

3. **Enable HTTPS**
   - Use SSL certificate
   - Redirect HTTP to HTTPS
   - Enable HSTS headers

4. **Setup Monitoring**
   - Enable application monitoring
   - Set up alerts
   - Configure backups

5. **Performance Optimization**
   - Enable caching headers
   - Compress responses
   - Optimize images

---

## Troubleshooting Deployment

### App won't start
```
Check logs for Python errors
Ensure all dependencies installed
Verify model file is accessible
```

### Slow inference
```
Use GPU if available
Increase worker count
Enable caching
```

### Out of memory
```
Reduce batch size if training
Check for memory leaks
Increase available RAM
```

### Model file too large
```
Option 1: Download on startup
Option 2: Stream from S3/GCS
Option 3: Use smaller model
```

---

## Cost Estimate

| Platform | Free Tier | Paid Tier |
|----------|-----------|-----------|
| Render | $5/mo | $7+/mo |
| Railway | $5/mo | $5+/mo |
| HuggingFace | Free (limited) | - |
| AWS EC2 | 12 months | $5-50+/mo |
| Google Cloud | $300 credit | $10+/mo |
| Azure | $200 credit | $10+/mo |
| DigitalOcean | - | $4+/mo |

---

## Recommended Stack for Production

```
Frontend: CloudFront CDN
Backend: Docker on Render/Railway
Database: PostgreSQL (optional)
Storage: S3 for uploads
Monitoring: DataDog/New Relic
```

---

## Backup & Recovery

1. **Backup Database**
   ```bash
   sqlite3 predictions.db ".dump" > backup.sql
   ```

2. **Backup Model**
   ```bash
   gsutil cp model/densenet_model.pth gs://your-bucket/
   ```

3. **Backup Code**
   - Use GitHub
   - Enable automatic backups

---

## Security Best Practices

- ✅ Use environment variables for secrets
- ✅ Enable HTTPS/SSL
- ✅ Validate all inputs
- ✅ Use CORS headers carefully
- ✅ Rate limiting
- ✅ Monitor suspicious activity
- ✅ Keep dependencies updated
- ✅ Regular security audits

---

## Performance Optimization

- Enable CDN for static files
- Use caching headers
- Optimize model inference
- Load balance across workers
- Monitor and alert on slowness

---

**Happy Deploying! 🚀✨**
