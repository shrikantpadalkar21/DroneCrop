import json
import os
from datetime import datetime


class ReportGenerator:
    def __init__(self, logger):
        self.logger = logger

    def estimate_yield(self, plant_count, ndvi_mean):
        """Calculates yield based on health and density."""
        try:
            self.logger.debug(f"Calculating yield with Count: {plant_count}, NDVI: {ndvi_mean:.4f} (Level 1)")
            # Yield formula as per project requirements
            yield_tonnes = (plant_count * ndvi_mean) / 1000
            return round(yield_tonnes, 2)
        except Exception as e:
            self.logger.warning(f"Yield estimation calculation failed: {e}. Defaulting to 0.")
            return 0.0

    def create_json_report(self, farm_id, crop_type, area_acres=20, plant_count=0, moisture=0.0,
                          yield_val=0.0, pest_data=None, crop_metrics=None):
        """
        Create comprehensive crop analysis report in standard format.
        
        Schema (flat structure):
        {
            "farm_id": "farm_001",
            "crop_type": "maize",
            "area_acres": 20,
            "plant_count": 24500,
            "tassel_count": 23000,              # For maize
            "tiller_count": 42000,              # For rice
            "panicle_count": 35000,             # For rice
            "soil_moisture_index": 0.67,
            "pest_disease_detected": [...],
            "yield_estimate_tonnes": 8.5
        }
        
        Args:
            farm_id: Farm identifier
            crop_type: Type of crop (maize, rice, etc.)
            area_acres: Farm area
            plant_count: Detected plant count
            moisture: Soil moisture index (NDWI)
            yield_val: Estimated yield in tonnes
            pest_data: List of detected pests/diseases
            crop_metrics: Crop-specific metrics dict
                For maize: {"tassel_count": int}
                For rice: {"tiller_count": int, "panicle_count": int}
        """
        try:
            # Build base report with standard format
            report = {
                "farm_id": farm_id,
                "crop_type": crop_type.lower(),
                "area_acres": int(area_acres),
                "plant_count": int(plant_count),
                "soil_moisture_index": round(float(moisture), 4),
                "pest_disease_detected": pest_data if pest_data else [],
                "yield_estimate_tonnes": yield_val
            }
            
            # Add crop-specific metrics
            if crop_metrics:
                report.update(crop_metrics)
            
            self.logger.info(f"Report object generated for {farm_id} ({crop_type}) (Level 0)")
            return report
        except Exception as e:
            self.logger.error(f"Failed to construct JSON report: {e}")
            raise

    def save_report(self, report, output_dir="output"):
        try:
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)
            
            filename = f"report_{report['farm_id']}_{datetime.now().strftime('%Y%m%d')}.json"
            save_path = os.path.join(output_dir, filename)
            
            with open(save_path, 'w') as f:
                json.dump(report, f, indent=4)
            
            self.logger.info(f"Report successfully saved to {save_path} (Level 0)")
            return save_path
        except Exception as e:
            self.logger.error(f"Failed to save report to disk: {e}")
            raise