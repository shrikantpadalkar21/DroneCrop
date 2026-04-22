"""
Crop-specific configuration and parameter profiles
Defines analysis parameters for different crop types
"""

CROP_PROFILES = {
    "maize": {
        "name": "Maize - Commercial",
        "area_acres": 20,
        "key_metrics": [
            "plant_count",
            "tassel_count",
            "soil_moisture_index",
            "pest_disease_detected",
            "yield_estimate_tonnes"
        ],
        "ndvi_threshold": 0.3,  # Vegetation mask threshold
        "confidence_threshold": 0.3,  # Detection confidence
        "tile_size": 640,
        "tile_overlap": 0.1,
        "yield_formula": "formula_maize"  # (plant_count * ndvi) / 1000
    },
    "rice": {
        "name": "Rice - Commercial",
        "area_acres": 20,
        "key_metrics": [
            "plant_count",
            "tiller_count",
            "panicle_count",
            "soil_moisture_index",
            "pest_disease_detected",
            "yield_estimate_tonnes"
        ],
        "ndvi_threshold": 0.4,  # Higher threshold for rice (denser crop)
        "confidence_threshold": 0.35,  # Slightly higher for rice
        "tile_size": 640,
        "tile_overlap": 0.1,
        "yield_formula": "formula_rice"  # (plant_count * 0.8 * ndvi) / 1000
    }
}


def get_crop_profile(crop_type):
    """Get configuration for a specific crop type."""
    crop_type = crop_type.lower().strip()
    if crop_type not in CROP_PROFILES:
        raise ValueError(f"Unknown crop type: {crop_type}. Supported: {list(CROP_PROFILES.keys())}")
    return CROP_PROFILES[crop_type]


def list_supported_crops():
    """Return list of supported crop types."""
    return list(CROP_PROFILES.keys())
