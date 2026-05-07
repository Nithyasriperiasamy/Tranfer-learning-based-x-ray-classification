# API Documentation

Complete API reference for Chest X-ray Disease Detection

## Base URL

**Local Development**
```
http://localhost:5000
```

**Production (Render example)**
```
https://your-app-name.onrender.com
```

---

## Authentication

Currently uses session-based authentication (optional).

Future: Add JWT Bearer tokens in Authorization header:
```
Authorization: Bearer YOUR_JWT_TOKEN
```

---

## API Endpoints

### 1. GET `/`

Returns the main HTML page.

**Response:**
- Status: 200 OK
- Content-Type: text/html
- Body: HTML page

**Example:**
```bash
curl http://localhost:5000/
```

---

### 2. POST `/api/predict`

Analyze chest X-ray image and get predictions.

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Parameter: `file` (required) - Image file

**Request Example:**
```bash
curl -X POST \
  -F "file=@chest_xray.jpg" \
  http://localhost:5000/api/predict
```

**Response (Success):**
```json
{
  "success": true,
  "predictions": [
    {
      "disease": "Pneumonia",
      "confidence": 87.5,
      "severity": "HIGH",
      "recommendation": "Immediate medical attention required..."
    },
    {
      "disease": "Infiltration",
      "confidence": 45.2,
      "severity": "MEDIUM",
      "recommendation": "Further imaging recommended..."
    }
  ],
  "top_prediction": {
    "disease": "Pneumonia",
    "confidence": 87.5,
    "severity": "HIGH",
    "recommendation": "Immediate medical attention required..."
  },
  "heatmap": "base64_encoded_image_string",
  "message": "Detected: Pneumonia (87.5%)"
}
```

**Response (Error):**
```json
{
  "success": false,
  "error": "Invalid file type. Please upload an image."
}
```

**Status Codes:**
- `200 OK` - Prediction successful
- `400 Bad Request` - Missing or invalid file
- `413 Payload Too Large` - File exceeds 50MB
- `500 Internal Server Error` - Server error

**Errors:**
- No file provided
- Invalid file type (must be PNG, JPG, JPEG, GIF, BMP)
- File too large (max 50MB)
- Invalid image format
- Model not loaded

---

### 3. GET `/api/history`

Retrieve prediction history.

**Request:**
- Method: GET
- Parameters: None

**Request Example:**
```bash
curl http://localhost:5000/api/history
```

**Response:**
```json
{
  "success": true,
  "history": [
    {
      "id": 1,
      "timestamp": "2024-01-15 14:30:45",
      "disease": "Pneumonia",
      "confidence": 87.5,
      "severity": "HIGH"
    },
    {
      "id": 2,
      "timestamp": "2024-01-15 14:25:12",
      "disease": "Cardiomegaly",
      "confidence": 72.3,
      "severity": "HIGH"
    }
  ]
}
```

**Status Codes:**
- `200 OK` - Success
- `500 Internal Server Error` - Database error

---

### 4. POST `/api/clear-history`

Clear all prediction history.

**Request:**
- Method: POST
- Parameters: None

**Request Example:**
```bash
curl -X POST http://localhost:5000/api/clear-history
```

**Response:**
```json
{
  "success": true,
  "message": "History cleared"
}
```

**Status Codes:**
- `200 OK` - Success
- `500 Internal Server Error` - Database error

---

### 5. GET `/api/health`

Health check endpoint.

**Request:**
- Method: GET
- Parameters: None

**Request Example:**
```bash
curl http://localhost:5000/api/health
```

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "device": "cuda",
  "timestamp": "2024-01-15T14:30:45.123456"
}
```

**Status Codes:**
- `200 OK` - Server is healthy
- `500 Internal Server Error` - Server error

**Fields:**
- `status`: Server status
- `model_loaded`: Whether model is ready
- `device`: Processing device (cuda/cpu)
- `timestamp`: ISO timestamp

---

## Response Format

All responses are JSON with the following structure:

```json
{
  "success": true/false,
  "data": {},
  "error": "Optional error message"
}
```

---

## Error Handling

### Common Errors

**File Upload Errors**
```json
{
  "success": false,
  "error": "No file provided"
}
```

**Model Not Loaded**
```json
{
  "success": false,
  "error": "Model not loaded. Please train the model first."
}
```

**Server Error**
```json
{
  "success": false,
  "error": "Internal server error"
}
```

---

## Rate Limiting

Currently no rate limiting. For production, add:

```python
from flask_limiter import Limiter

limiter = Limiter(
    app,
    key_func=lambda: request.remote_addr,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/api/predict', methods=['POST'])
@limiter.limit("10 per minute")
def predict_api():
    ...
```

---

## CORS Configuration

Enabled for all origins:

```python
CORS(app)
```

Allowed methods: GET, POST, OPTIONS, HEAD
Allowed headers: Content-Type, Authorization

---

## Authentication (Optional)

To add JWT authentication:

```python
from flask_jwt_extended import JWTManager, jwt_required

jwt = JWTManager(app)

@app.route('/api/predict', methods=['POST'])
@jwt_required()
def predict_api():
    ...
```

---

## Pagination (Future)

For large history results:

```
GET /api/history?page=1&limit=10
```

Response includes:
```json
{
  "data": [],
  "page": 1,
  "limit": 10,
  "total": 100,
  "pages": 10
}
```

---

## Webhooks (Future)

Notify external service on prediction:

```
POST https://your-webhook-url.com/predictions

{
  "disease": "Pneumonia",
  "confidence": 87.5,
  "timestamp": "2024-01-15T14:30:45Z"
}
```

---

## Request Examples

### Python
```python
import requests

# Make prediction
with open('xray.jpg', 'rb') as f:
    files = {'file': f}
    response = requests.post(
        'http://localhost:5000/api/predict',
        files=files
    )

print(response.json())
```

### JavaScript
```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('/api/predict', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => console.log(data));
```

### cURL
```bash
# Predict
curl -X POST \
  -F "file=@xray.jpg" \
  http://localhost:5000/api/predict

# Get history
curl http://localhost:5000/api/history

# Clear history
curl -X POST http://localhost:5000/api/clear-history
```

### Postman
1. Create POST request to `http://localhost:5000/api/predict`
2. Go to Body tab
3. Select "form-data"
4. Add file parameter with your image
5. Click Send

---

## Response Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | Success | Prediction complete |
| 400 | Bad Request | Invalid file type |
| 413 | Payload Too Large | File > 50MB |
| 500 | Internal Error | Model crashed |

---

## Best Practices

1. **Error Handling**
   - Always check `success` field
   - Handle error messages gracefully
   - Retry on 500 errors

2. **File Upload**
   - Validate locally before sending
   - Show progress for large files
   - Implement timeout

3. **Performance**
   - Cache results when possible
   - Batch predictions if multiple
   - Use appropriate timeout values

4. **Security**
   - Validate file type and size
   - Use HTTPS in production
   - Don't expose sensitive paths
   - Sanitize error messages

---

## Debugging

### Check Server Status
```bash
curl http://localhost:5000/api/health
```

### View Logs
```bash
# Check console output
# Or view log file if configured
tail -f app.log
```

### Test Prediction
```bash
curl -X POST \
  -F "file=@test.jpg" \
  http://localhost:5000/api/predict \
  -v  # verbose mode
```

---

## Version History

- **v1.0** - Initial release
  - Image prediction
  - History tracking
  - Grad-CAM visualization

---

## Support

For issues:
1. Check API response error messages
2. Review server logs
3. Verify file format and size
4. Check network connectivity
5. See troubleshooting in README.md

---

**API Version: 1.0**
**Last Updated: 2024**
