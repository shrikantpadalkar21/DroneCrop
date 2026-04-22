# DroneCrop: Quick Start Guide & Deployment

## Quick Start (5 Minutes)

### 1. Clone & Setup
```bash
git clone https://github.com/yourusername/DroneCrop.git
cd DroneCrop
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies (requires GDAL for rasterio)
pip install -r requirements.txt
```

### 2. Run Analysis
```bash
# Maize farm analysis
python main.py --crop maize

# Rice farm analysis
python main.py --crop rice

# Custom farm ID
python main.py --crop maize --farm-id my_farm_201
```

### 3. Check Results
```bash
ls output/
# Output files:
# - report_farm_001_20260422.json
# - heatmap_ndvi_farm_001_*.png
# - heatmap_ndwi_farm_001_*.png
# - annotated_tassels_farm_001_*.png
# - summary_farm_001_maize_*.png
```

---

## Installation Details

### Docker Setup (Recommended)

```dockerfile
FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gdal-bin \
    libgdal-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py", "--crop", "maize"]
```

**Build & Run**:
```bash
docker build -t DroneCrop .
docker run -v $(pwd)/data:/app/data -v $(pwd)/output:/app/output DroneCrop
```

### Native Installation

#### Ubuntu/Debian
```bash
sudo apt-get install gdal-bin libgdal-dev

# Create venv
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

#### macOS
```bash
# Using Homebrew
brew install gdal

# Create venv
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

#### Windows (Anaconda Recommended)
```bash
# Using Anaconda/Miniconda
conda create -n DroneCrop python=3.10
conda activate DroneCrop

# Install GDAL via conda
conda install -c conda-forge gdal

# Install other dependencies
pip install -r requirements.txt
```

---

## Testing & Validation

### Unit Tests

Create `test_pipeline.py`:
```python
import unittest
from src.crop_profiles import get_crop_profile, list_supported_crops
from src.spectral_logic import SpectralAnalyzer
import numpy as np
from src.logger_config import setup_logging

class TestCropProfiles(unittest.TestCase):
    def test_supported_crops(self):
        crops = list_supported_crops()
        self.assertIn("maize", crops)
        self.assertIn("rice", crops)
    
    def test_crop_configuration(self):
        maize_config = get_crop_profile("maize")
        self.assertEqual(maize_config["area_acres"], 20)
        self.assertIn("tassel_count", 
                      maize_config["key_metrics"])

class TestSpectralAnalysis(unittest.TestCase):
    def setUp(self):
        self.logger = setup_logging()
        self.analyzer = SpectralAnalyzer(self.logger)
    
    def test_ndvi_calculation(self):
        # Create test bands
        nir = np.full((100, 100), 50000, dtype=np.uint16)
        red = np.full((100, 100), 20000, dtype=np.uint16)
        
        ndvi = self.analyzer.calculate_ndvi(nir, red)
        
        # Expected NDVI for these values
        expected = (0.763 - 0.306) / (0.763 + 0.306 + 1e-5)
        
        np.testing.assert_almost_equal(ndvi[0, 0], expected, decimal=2)
    
    def test_ndvi_range(self):
        nir = np.random.randint(0, 65536, (100, 100), dtype=np.uint16)
        red = np.random.randint(0, 65536, (100, 100), dtype=np.uint16)
        
        ndvi = self.analyzer.calculate_ndvi(nir, red)
        
        self.assertTrue(np.all(ndvi >= -1.0))
        self.assertTrue(np.all(ndvi <= 1.0))

if __name__ == '__main__':
    unittest.main()
```

**Run tests**:
```bash
python -m pytest test_pipeline.py -v
```

### Integration Testing

```bash
# Test with sample data
python main.py --crop maize --farm-id test_farm_001

# Check output exists
ls output/report_test_farm_001_*.json

# Validate JSON
python -c "import json; json.load(open('output/report_test_farm_001_*.json'))"
```

---

## Performance Benchmarking

### Profiling Script

```python
import cProfile
import pstats
from io import StringIO
from main import process_crop_analysis
from src.logger_config import setup_logging

logger = setup_logging()

profiler = cProfile.Profile()
profiler.enable()

report = process_crop_analysis(crop_type="maize", logger=logger)

profiler.disable()

# Print stats
s = StringIO()
ps = pstats.Stats(profiler, stream=s).sort_stats('cumulative')
ps.print_stats(20)
print(s.getvalue())
```

**Run**:
```bash
python profile_pipeline.py 2>/dev/null | head -30
```

### Expected Performance

| System | YOLO Model | Time |
|--------|-----------|------|
| CPU (4-core) | yolov8n | 45-60s |
| CPU (8-core) | yolov8n | 35-45s |
| GPU (NVIDIA RTX 2080) | yolov8n | 20-25s |
| GPU (NVIDIA RTX 3090) | yolov8n | 10-15s |

---

## Troubleshooting

### Common Issues & Solutions

#### 1. GDAL Installation Issues

**Problem**: `ImportError: No module named '_gdal'`

**Solution**:
```bash
# Uninstall and reinstall rasterio
pip uninstall rasterio gdal -y

# Install GDAL system package first
# Ubuntu/Debian
sudo apt-get install gdal-bin libgdal-dev

# macOS
brew install gdal

# Then reinstall
pip install rasterio --no-cache-dir
```

#### 2. Out of Memory

**Problem**: `MemoryError` during inference

**Solutions**:
```python
# Option 1: Reduce tile size (in src/crop_profiles.py)
"tile_size": 480,  # from 640

# Option 2: Reduce model size
"model": "models/yolov8n.pt"  # Use nano instead of small/medium

# Option 3: Skip visualization
python main.py --crop maize --no-viz
```

#### 3. YOLO Model Download Issues

**Problem**: Model fails to download

**Solution**:
```bash
# Manual download
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt
mv yolov8n.pt models/

# Or use Python
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
```

#### 4. No Vegetation Detected

**Problem**: `No vegetation detected with threshold 0.3`

**Solutions**:
```python
# Lower NDVI threshold (in crop_profiles.py)
"ndvi_threshold": 0.2,  # from 0.3

# Check data:
# - Verify multispectral bands are aligned
# - Check for atmospheric interference/clouds
# - Validate band wavelengths
```

#### 5. Slow Inference

**Problem**: YOLO inference taking >30s

**Solutions**:
```bash
# Use GPU
# Ensure CUDA installed: nvidia-smi

# Or use CPU optimization
# - Smaller model (yolov8n vs yolov8m)
# - Reduce confidence threshold (speeds up NMS)
# - Increase tile overlap to reduce tiles

# Monitor CPU/GPU usage
watch -n 1 nvidia-smi  # GPU
top -b -n 1 | head -20  # CPU
```

---

## Data Preparation

### Input File Format Checklist

**RGB Image**
- [ ] Format: JPEG (.jpg)
- [ ] Dimensions: 4K or higher
- [ ] Color space: Any (auto-converted to RGB)
- [ ] File: `data/DJI_*_D.JPG`

**Multispectral Bands**
- [ ] Format: GeoTIFF (.tif)
- [ ] Data type: uint16 (16-bit)
- [ ] Aligned dimensions
- [ ] Files:
  - [ ] `data/*_MS_R.TIF` (Red)
  - [ ] `data/*_MS_G.TIF` (Green)
  - [ ] `data/*_MS_NIR.TIF` (NIR)
  - [ ] `data/*_MS_RE.TIF` (Red Edge, optional)

### File Organization

```
data/
├── DJI_20260318162506_0048_D.JPG      # RGB
├── DJI_20260318162506_0048_MS_R.TIF   # Red
├── DJI_20260318162506_0048_MS_G.TIF   # Green
├── DJI_20260318162506_0048_MS_NIR.TIF # NIR
└── DJI_20260318162506_0048_MS_RE.TIF  # Red Edge (optional)
```

---

## Advanced Configuration

### Custom Crop Profile

Add to `src/crop_profiles.py`:
```python
CROP_PROFILES["wheat"] = {
    "name": "Wheat - Commercial",
    "area_acres": 20,
    "key_metrics": [
        "plant_count",
        "head_count",
        "soil_moisture_index",
        "pest_disease_detected",
        "yield_estimate_tonnes"
    ],
    "ndvi_threshold": 0.35,
    "confidence_threshold": 0.32,
    "tile_size": 640,
    "tile_overlap": 0.1,
    "yield_formula": "formula_wheat"
}
```

### Custom Model

```python
# In main.py
paths = {
    "model": "models/yolov8m_custom_trained.pt"  # Custom trained model
}
```

### Environment Variables

```bash
export CUDA_VISIBLE_DEVICES=0  # Use GPU 0
export OMP_NUM_THREADS=8        # CPU threads
export YOLO_VERBOSE=0           # Quiet YOLO output

python main.py --crop maize
```

---

## Production Deployment

### AWS EC2 Setup

```bash
#!/bin/bash
# Ubuntu 20.04 AMI

# Install system dependencies
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv
sudo apt-get install -y gdal-bin libgdal-dev

# Clone repo
git clone https://github.com/yourusername/DroneCrop.git
cd DroneCrop

# Setup Python env
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run analysis
python main.py --crop maize
```

### Batch Processing

```python
import os
from main import process_crop_analysis
from src.logger_config import setup_logging

logger = setup_logging()

farms = [
    ("farm_001", "maize", "data/farm_001/"),
    ("farm_002", "rice", "data/farm_002/"),
    ("farm_003", "maize", "data/farm_003/"),
]

for farm_id, crop_type, data_path in farms:
    print(f"Processing {farm_id}...")
    
    paths = {
        "r": os.path.join(data_path, "*_MS_R.TIF"),
        "g": os.path.join(data_path, "*_MS_G.TIF"),
        "nir": os.path.join(data_path, "*_MS_NIR.TIF"),
        "rgb": os.path.join(data_path, "*_D.JPG"),
        "model": "models/yolov8n.pt"
    }
    
    report = process_crop_analysis(crop_type, farm_id, paths, logger)
    print(f"✓ {farm_id} complete")
```

---

## CI/CD Pipeline (GitHub Actions)

`.github/workflows/test.yml`:
```yaml
name: Test Pipeline

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.10'
    
    - name: Install GDAL
      run: |
        sudo apt-get update
        sudo apt-get install -y gdal-bin libgdal-dev
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Syntax check
      run: |
        python -m py_compile src/*.py main.py
    
    - name: Run tests
      run: |
        python -m pytest test_pipeline.py -v
```

---

## Monitoring & Logging

### Log Analysis

```bash
# Count errors
grep "ERROR" logs/debug.log | wc -l

# Show warnings
grep "WARNING" logs/debug.log

# Get timing info
grep "Level 0" logs/debug.log | tail -10
```

### Log Parsing Script

```python
import re
from datetime import datetime

with open('logs/debug.log', 'r') as f:
    for line in f:
        timestamp = line.split(' - ')[0]
        level = line.split(' - ')[1]
        message = line.split(' - ')[2]
        
        if 'ERROR' in level:
            print(f"⚠️  ERROR @ {timestamp}: {message}")
        elif 'Pipeline Complete' in message:
            print(f"✓ Success: {message}")
```

---

## Support & Documentation

- **Main README**: [README.md](README.md)
- **Technical Details**: [TECHNICAL.md](TECHNICAL.md)
- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions

---

**Last Updated**: April 22, 2026  
**Version**: 1.0.0-beta
