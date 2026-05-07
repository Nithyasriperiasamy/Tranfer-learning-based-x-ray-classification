# Windows Quick Start Guide

This guide will help you get the Chest X-ray Disease Detection application running on Windows.

## Prerequisites Check

Before starting, verify you have:
- Windows 10 or Windows 11
- Python 3.8+ installed ([Download here](https://www.python.org/downloads/))
- At least 4GB RAM (8GB recommended)
- ~2GB disk space for dependencies

To check Python version:
```cmd
python --version
```

## Step 1: Navigate to Project Directory

Open Command Prompt (press `Win+R`, type `cmd`, press Enter):

```cmd
cd "C:\Users\pp800\Desktop\main project\xray-disease-detection"
```

## Step 2: Create Virtual Environment

A virtual environment keeps dependencies isolated:

```cmd
python -m venv venv
```

This creates a `venv` folder with a separate Python environment.

## Step 3: Activate Virtual Environment

```cmd
venv\Scripts\activate
```

You should see `(venv)` at the start of your command prompt.

## Step 4: Upgrade pip

```cmd
python -m pip install --upgrade pip
```

## Step 5: Install Dependencies

```cmd
pip install -r requirements.txt
```

This may take 5-10 minutes depending on your internet speed.

**Note**: If you encounter issues with PyTorch, install manually:
```cmd
pip install torch torchvision torchaudio
```

Or for GPU support:
```cmd
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

## Step 6: Create Necessary Directories

```cmd
mkdir model
mkdir uploads
```

## Step 7: Train the Model

**IMPORTANT**: First, verify your dataset location:
- Should be at: `C:\Users\pp800\Downloads\archive\`
- Check it contains: `Data_Entry_2017.csv` and `images-224/` folder

Then train the model:

```cmd
python train_model.py
```

**Training Progress**:
- Epoch 1/50 → Validation Loss: X.XXXX
- ...continues until Epoch 50

**Expected Time**:
- GPU: 2-4 hours
- CPU: 6-10 hours

**Output Files Created**:
- `model/densenet_model.pth` (~32 MB)
- `model/classes.json` (disease labels)

## Step 8: Run the Application

Once training is complete:

```cmd
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
 * Press CTRL+C to quit
```

## Step 9: Access the Application

Open your browser and go to:
```
http://localhost:5000
```

or

```
http://127.0.0.1:5000
```

You should see the Chest X-ray Disease Detection interface!

## Using the Application

1. **Upload Image**: Click "Browse Files" or drag a chest X-ray image
2. **View Results**: See prediction, confidence, and recommendation
3. **Explore Features**:
   - Click history icon (top-right) to see previous predictions
   - Click moon icon to toggle dark mode
   - Click download icon to save report

## Stopping the Application

In the Command Prompt, press:
```
CTRL+C
```

You'll see:
```
Shutting down server...
```

## Deactivating Virtual Environment

When done:

```cmd
deactivate
```

The `(venv)` prefix will disappear from your prompt.

## Troubleshooting

### Error: "python: command not found"
- Python not installed or not in PATH
- Solution: Reinstall Python and check "Add Python to PATH"
- Restart Command Prompt after install

### Error: "ModuleNotFoundError: No module named 'torch'"
- Dependencies not installed
- Solution: Run `pip install -r requirements.txt` again

### Error: "No such file or directory: archive/"
- Dataset not in correct location
- Solution: Ensure dataset is at `C:\Users\pp800\Downloads\archive\`

### Error: "CUDA out of memory"
- GPU memory insufficient
- Solution: Reduce `BATCH_SIZE` in `train_model.py` (try 16 or 8)

### Port 5000 already in use
- Another application using port 5000
- Solution: In `app.py`, change `port=5000` to `port=5001`

### Application very slow
- CPU being used instead of GPU
- Solution: Install CUDA ([Guide](https://pytorch.org/get-started/locally/))
- Check: `torch.cuda.is_available()` should return `True`

## Next Steps

1. ✅ You have the application running locally
2. 🚀 Deploy to cloud (see README.md for deployment instructions)
3. 📈 Train on more epochs for better accuracy
4. 🎨 Customize UI (edit `static/css/style.css`)
5. 📊 Add more diseases to the model

## Tips & Tricks

### Speed Up Training
- Use GPU
- Reduce epochs from 50 to 25
- Increase batch size (if enough GPU memory)

### Use Better Models
Replace DenseNet121 in `train_model.py`:
```python
# Option 1: ResNet50
self.model = models.resnet50(pretrained=True)

# Option 2: EfficientNet
from efficientnet_pytorch import EfficientNet
self.model = EfficientNet.from_pretrained('efficientnet-b0')
```

### Monitor Training
- Watch for "Validation Loss" - should decrease
- If it increases, learning rate may be too high
- Adjust `LEARNING_RATE` in `train_model.py`

### Test with Sample Images
Some free chest X-ray images:
- NIH Dataset
- OpenI Chest X-ray Database
- Kaggle Pneumonia Dataset

## Getting Help

If you encounter issues:
1. Check console output for error messages
2. Review README.md for detailed documentation
3. Check app.py logs in terminal
4. Verify all dependencies: `pip list`

## References

- [Python Documentation](https://www.python.org/doc/)
- [PyTorch Documentation](https://pytorch.org/docs/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Virtual Environments Guide](https://docs.python.org/3/tutorial/venv.html)

---

**Happy Diagnosing! 🫁✨**

For more detailed information, see README.md
