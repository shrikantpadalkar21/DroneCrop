# DroneCrop

Hey, this is a tool I built to help farmers figure out what's going on with their crops using drone photos. It takes pictures from drones that capture regular colors plus near-infrared light, and then tells you things like how many plants you have, if they're looking healthy, and maybe how much you'll harvest.

It works with maize and rice right now, but you could add other crops if you wanted.

## What it can do

- Count plants automatically using AI
- For maize: spot the tassels (those spiky flower things on top)
- For rice: count the tillers and panicles
- Check how moist the soil is
- Look for signs of bugs or diseases
- Guess how much yield you'll get
- Make colorful maps showing healthy vs unhealthy areas
- Save everything in a simple JSON file you can use in other programs

## How it works (in simple terms)

1. Load the drone photos (regular picture + special light layers)
2. Figure out which parts are plants and how healthy they look
3. Use AI to count individual plants
4. Look for crop-specific stuff (tassels for corn, etc.)
5. Check for any problems like pests
6. Draw some pictures to show what it found
7. Write a report

## What you get out

A JSON file that looks like this:

```json
{
  "farm_id": "farm_001",
  "timestamp": "2026-04-22T14:30:00",
  "crop_type": "maize",
  "area_acres": 20,
  "plant_count": 24500,
  "tassel_count": 23000,
  "soil_moisture_index": 0.45,
  "pest_disease_detected": [
    {"type": "leaf_damage", "count": 150}
  ],
  "yield_estimate_tonnes": 12.5
}
```

For rice, you'd get tiller_count and panicle_count instead.

It also makes some PNG images with heatmaps and drawings.

## Getting started

You'll need Python 3.8 or later. Install the stuff it needs:

```bash
pip install -r requirements.txt
```

Grab the YOLO model file (yolov8n.pt) and put it in the models/ folder.

## Running it

For one farm:
```bash
python main.py --crop maize
```

For multiple farms at once:
```bash
python batch_process.py --crop maize
```

It looks for images in the data/ folder and puts results in output/.

## What's in here

- main.py - Run this for a single farm
- batch_process.py - For doing lots of farms
- src/ - All the code that does the work
- data/ - Put your drone photos here
- models/ - The AI model goes here
- output/ - Results end up here
- logs/ - Debug info if something goes wrong

## A few notes

- Your photos should be multispectral: one regular JPG plus separate TIF files for red, green, and near-infrared
- It works best with high-res drone shots (like 4K)
- Big images get split into smaller pieces so it doesn't run out of memory
- Everything saves as JSON so you can easily use it elsewhere

That's pretty much it. If you have questions or want to add features, let me know!
