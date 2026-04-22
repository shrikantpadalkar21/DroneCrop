# Batch Processing Guide - Multiple Farms

## Overview

Process multiple farm images automatically with dynamic farm discovery. The system automatically detects and organizes farm image collections from your data directory.

---

## Quick Start

### 1. Organize Your Data

Place your drone images in the `data/` folder using one of these structures:

**Structure A: Subdirectories (Simplest)**
```
data/
├── farm_001/
│   ├── DJI_20260318162506_0048_D.JPG
│   ├── DJI_20260318162506_0048_MS_R.TIF
│   ├── DJI_20260318162506_0048_MS_G.TIF
│   └── DJI_20260318162506_0048_MS_NIR.TIF
├── farm_002/
│   ├── DJI_20260318162506_0051_D.JPG
│   ├── DJI_20260318162506_0051_MS_R.TIF
│   ├── DJI_20260318162506_0051_MS_G.TIF
│   └── DJI_20260318162506_0051_MS_NIR.TIF
```

**Structure B: Flight-Based (Auto-detected)**
```
data/
├── DJI_20260318162506_0048_D.JPG        ← Flight 0048
├── DJI_20260318162506_0048_MS_R.TIF
├── DJI_20260318162506_0048_MS_G.TIF
├── DJI_20260318162506_0048_MS_NIR.TIF
├── DJI_20260318162506_0051_D.JPG        ← Flight 0051
├── DJI_20260318162506_0051_MS_R.TIF
├── DJI_20260318162506_0051_MS_G.TIF
└── DJI_20260318162506_0051_MS_NIR.TIF
```

**Structure C: Prefix-Based (Auto-detected)**
```
data/
├── farm_001_DJI_*.JPG
├── farm_001_DJI_*_MS_R.TIF
├── farm_001_DJI_*_MS_G.TIF
├── farm_001_DJI_*_MS_NIR.TIF
├── farm_002_DJI_*.JPG
├── farm_002_DJI_*_MS_R.TIF
├── farm_002_DJI_*_MS_G.TIF
└── farm_002_DJI_*_MS_NIR.TIF
```

### 2. Run Batch Processing

```bash
# Process all farms (auto-discover)
python batch_process.py

# Process only maize
python batch_process.py --crop maize

# Process only rice
python batch_process.py --crop rice

# List discovered farms before processing
python batch_process.py --list

# Process first 3 farms only
python batch_process.py --max-farms 3

# Skip visualizations (faster)
python batch_process.py --no-viz

# Custom data directory
python batch_process.py --data-dir /path/to/drone/data
```

### 3. View Results

```bash
# View summary
cat output/batch_summary_maize.json

# View individual reports
ls -la output/report_*.json

# View visualizations
ls -la output/*.png
```

---

## Usage Guide

### Basic Batch Processing

```bash
python batch_process.py
```

**Output:**
```
======================================================================
📊 BATCH PROCESSING: 3 farm(s) - MAIZE
======================================================================

[1/3] Processing farm_001...
  ✓ Success: 8.53 tonnes yield

[2/3] Processing farm_002...
  ✓ Success: 7.92 tonnes yield

[3/3] Processing farm_003...
  ✓ Success: 9.14 tonnes yield

======================================================================
📈 BATCH PROCESSING SUMMARY
======================================================================
Total farms: 3
Processed: 3 ✓
Failed: 0 ❌

📋 Results:
  ✓ farm_001: 8.53 tonnes
  ✓ farm_002: 7.92 tonnes
  ✓ farm_003: 9.14 tonnes

📁 Output directory: output/
```

### List Discovered Farms

```bash
python batch_process.py --list
```

**Output:**
```
📋 Discovered 3 farm(s):

  1. farm_001
     RGB: DJI_20260318162506_0048_D.JPG
     Bands: R, G, NIR
  2. farm_002
     RGB: DJI_20260318162506_0051_D.JPG
     Bands: R, G, NIR
  3. farm_003
     RGB: DJI_20260318162506_0055_D.JPG
     Bands: R, G, NIR
```

### Process Rice Farms

```bash
python batch_process.py --crop rice
```

### Limit Processing

```bash
# First 2 farms only
python batch_process.py --max-farms 2
```

### Skip Visualizations (Faster)

```bash
# 30-40% faster, no images generated
python batch_process.py --no-viz
```

### Custom Data Directory

```bash
python batch_process.py --data-dir /mounted/drone/data --crop maize
```

---

## Data Organization Tools

### Organize Existing Data

If you have multiple farm images in a flat directory:

```bash
# Show recommended structures
python organize_data.py --show-examples

# Organize by flight number
python organize_data.py --organize

# Organize custom directory
python organize_data.py --organize --data-dir /path/to/raw/data
```

---

## Output Files

### Reports Directory

```
output/
├── batch_summary_maize.json              # Overall summary
├── report_farm_001_20260422.json         # Farm 1 report
├── report_farm_002_20260422.json         # Farm 2 report
├── report_farm_003_20260422.json         # Farm 3 report
├── heatmap_ndvi_farm_001_*.png
├── heatmap_ndwi_farm_001_*.png
├── annotated_tassels_farm_001_*.png
└── ... (for each farm)
```

### Summary JSON

**batch_summary_maize.json:**
```json
{
  "success": true,
  "crop_type": "maize",
  "timestamp": null,
  "farms_processed": 3,
  "farms_failed": 0,
  "reports": [
    {
      "farm_id": "farm_001",
      "timestamp": "2026-04-22T14:45:23.456789",
      "status": "success",
      "plant_count": 24500,
      "yield_estimate": 8.53
    },
    {
      "farm_id": "farm_002",
      "timestamp": "2026-04-22T14:52:15.789123",
      "status": "success",
      "plant_count": 23100,
      "yield_estimate": 7.92
    }
  ]
}
```

---

## Advanced Usage

### Programmatic Batch Processing

```python
from src.logger_config import setup_logging
from batch_process import batch_process_farms

logger = setup_logging()

results = batch_process_farms(
    crop_type="maize",
    data_dir="data",
    output_dir="output",
    visualize=True,
    max_farms=5,
    logger=logger
)

print(f"Processed: {results['farms_processed']}")
print(f"Failed: {results['farms_failed']}")
```

### Farm Discovery API

```python
from src.farm_discovery import FarmDiscovery
from src.logger_config import setup_logging

logger = setup_logging()
discoverer = FarmDiscovery("data", logger)

# Get all farms
farms = discoverer.discover_farms()

# List farm IDs
farm_ids = discoverer.list_all_farms()

# Get paths for specific farm
paths = discoverer.get_farm_paths("farm_001")
```

### Parallel Processing

```python
from concurrent.futures import ThreadPoolExecutor
from src.farm_discovery import FarmDiscovery
from main import process_crop_analysis

def process_farm(farm):
    """Process a single farm."""
    paths = {
        "r": farm["r"],
        "g": farm["g"],
        "nir": farm["nir"],
        "rgb": farm["rgb"],
        "model": "models/yolov8n.pt"
    }
    return process_crop_analysis(crop_type="maize", farm_id=farm["farm_id"], paths=paths)

discoverer = FarmDiscovery("data")
farms = discoverer.discover_farms()

# Process 4 farms in parallel
with ThreadPoolExecutor(max_workers=4) as executor:
    results = list(executor.map(process_farm, farms))
```

---

## Farm Discovery Supported Formats

The system auto-detects three directory structures:

### 1. **Subdirectory Structure** (Priority 1)
```
data/
├── farm_001/
│   ├── DJI_*.JPG
│   ├── DJI_*_MS_R.TIF
│   ├── DJI_*_MS_G.TIF
│   ├── DJI_*_MS_NIR.TIF
```
**Pros**: Clean, organized  
**Cons**: Requires pre-organization

### 2. **Flight-Based Structure** (Priority 2)
```
data/
├── DJI_YYYYMMDDHHMMSS_XXXX_D.JPG     ← Farm ID = flight_XXXX
├── DJI_YYYYMMDDHHMMSS_XXXX_MS_R.TIF
├── DJI_YYYYMMDDHHMMSS_XXXX_MS_G.TIF
├── DJI_YYYYMMDDHHMMSS_XXXX_MS_NIR.TIF
```
**Pros**: DJI native format, no reorganization needed  
**Cons**: All files in one directory

### 3. **Prefix-Based Structure** (Priority 3)
```
data/
├── farm_001_DJI_*.JPG
├── farm_001_DJI_*_MS_R.TIF
├── farm_001_DJI_*_MS_G.TIF
├── farm_001_DJI_*_MS_NIR.TIF
```
**Pros**: Flat directory, still organized  
**Cons**: Longer filenames

---

## Troubleshooting

### "No farms found"

**Cause**: Files don't match naming conventions

**Solution**:
1. Check file extensions (must be .jpg, .tif, .tiff - case insensitive)
2. Verify files follow one of three naming structures
3. Run: `python batch_process.py --list` to debug

Example: Rename files to match DJI convention:
```bash
mv image.jpg DJI_20260318162506_0048_D.JPG
mv red_band.tif DJI_20260318162506_0048_MS_R.TIF
```

### "Incomplete farm datasets"

**Cause**: Missing required bands (R, G, NIR or RGB)

**Solution**:
```bash
# Verify each farm has:
ls data/farm_001/
# Must include:
# - *_D.JPG or *_RGB.JPG (RGB)
# - *_MS_R.TIF or *_R.TIF (Red)
# - *_MS_G.TIF or *_G.TIF (Green)
# - *_MS_NIR.TIF or *_NIR.TIF (NIR)
```

### Performance Issues

```bash
# Skip visualizations (30% faster)
python batch_process.py --no-viz

# Process fewer farms
python batch_process.py --max-farms 5

# Run in background
nohup python batch_process.py > batch.log 2>&1 &
```

### Memory Issues

```bash
# Process one farm at a time (slower)
python batch_process.py --max-farms 1

# Or in a loop
for farm in farm_001 farm_002 farm_003; do
    python main.py --farm-id $farm --crop maize
done
```

---

## Performance Metrics

| Configuration | Time | Memory |
|--------------|------|--------|
| 3 farms, visualize | ~3-4 min | ~4.5 GB |
| 3 farms, no-viz | ~1.5-2 min | ~2.5 GB |
| 1 farm, visualize | ~1-1.5 min | ~1.5 GB |
| 1 farm, no-viz | ~30-45s | ~800 MB |

---

## Best Practices

✅ **Do:**
- Organize farms in subdirectories if possible
- Use DJI naming convention consistently
- Keep multispectral bands & RGB co-registered
- Verify sample of 1-2 farms first
- Run batch on GPU for speed

❌ **Don't:**
- Mix different farms' files in same directory (unless flight-based)
- Modify band filename conventions mid-batch
- Process >10 farms on CPU (use GPU)
- Delete original data before verifying outputs

---

## Examples

### Example 1: Process All Farms

```bash
# Organize data
python organize_data.py --organize

# Verify farms discovered
python batch_process.py --list

# Process all farms
python batch_process.py --crop maize

# View summary
cat output/batch_summary_maize.json | python -m json.tool
```

### Example 2: Compare Crops

```bash
# Analyze same farms as maize
python batch_process.py --crop maize --output output/maize_analysis

# Then analyze as rice
python batch_process.py --crop rice --output output/rice_analysis

# Compare results
diff output/maize_analysis/batch_summary_maize.json output/rice_analysis/batch_summary_rice.json
```

### Example 3: Production Batch Processing

```bash
#!/bin/bash
# batch_run.sh - Production batch processing script

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
DATA_DIR="/mnt/drone_data"
OUTPUT_DIR="output/batch_${TIMESTAMP}"

mkdir -p $OUTPUT_DIR

# Process all farms
python batch_process.py \
  --crop maize \
  --data-dir $DATA_DIR \
  --output $OUTPUT_DIR \
  --no-viz \
  2>&1 | tee $OUTPUT_DIR/batch.log

# Archive results
tar -czf output/batch_${TIMESTAMP}.tar.gz $OUTPUT_DIR/

echo "✓ Batch processing complete: output/batch_${TIMESTAMP}.tar.gz"
```

Run: `bash batch_run.sh`

---

## Support

- **Issues**: Check farm discovery logs in `logs/debug.log`
- **CLI Help**: `python batch_process.py --help`
- **Docs**: See [DEPLOYMENT.md](DEPLOYMENT.md) for advanced setup

---

**Last Updated**: April 22, 2026  
**Version**: 1.0.0
