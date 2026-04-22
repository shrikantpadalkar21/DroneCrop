import json
import sys
import argparse
import rasterio
import cv2
import numpy as np
from src.logger_config import setup_logging
from src.io_handler import IOHandler
from src.spectral_logic import SpectralAnalyzer
from src.detection_logic import DetectionEngine
from src.rice_detector import RiceFeatureDetector
from src.report_gen import ReportGenerator
from src.pest_detector import PestDiseaseDetector
from src.visualization import VisualizationEngine
from src.crop_profiles import get_crop_profile, list_supported_crops


def process_crop_analysis(crop_type="maize", farm_id="farm_001", paths=None, logger=None, visualize=True):
    """
    Main crop analysis pipeline.
    Supports: maize, rice
    """
    if logger is None:
        logger = setup_logging()
    
    logger.info(f"Initializing DroneCrop Pipeline for {crop_type.upper()} (Level 0)")
    
    # Get crop-specific configuration
    crop_config = get_crop_profile(crop_type)
    
    # Use default paths if not provided
    if paths is None:
        paths = {
            "r": "data/DJI_20260318162506_0048_MS_R.TIF",
            "g": "data/DJI_20260318162506_0048_MS_G.TIF",
            "nir": "data/DJI_20260318162506_0048_MS_NIR.TIF",
            "rgb": "data/DJI_20260318162506_0048_D.JPG",
            "model": "models/yolov8n.pt"
        }
    
    try:
        # 1. Data Ingestion
        io = IOHandler(logger)
        r = io.load_multispectral_band(paths['r'])
        g = io.load_multispectral_band(paths['g'])
        nir = io.load_multispectral_band(paths['nir'])
        rgb = io.load_rgb(paths['rgb'])
        
        # Resize RGB to match multispectral resolution
        rgb = cv2.resize(rgb, (r.shape[1], r.shape[0]), interpolation=cv2.INTER_LINEAR)

        # 2. Spectral Analysis with 16-bit Normalization
        analyzer = SpectralAnalyzer(logger)
        ndvi_map = analyzer.calculate_ndvi(nir, r)
        ndwi_map = analyzer.calculate_ndwi(g, nir)

        # 3. Apply Vegetation Mask (crop-specific threshold)
        veg_threshold = crop_config["ndvi_threshold"]
        veg_mask = ndvi_map > veg_threshold
        
        if np.any(veg_mask):
            mean_ndvi = float(np.mean(ndvi_map[veg_mask]))
            mean_ndwi = float(np.mean(ndwi_map[veg_mask]))
            logger.debug(f"Masked Mean NDVI: {mean_ndvi:.4f} | NDWI: {mean_ndwi:.4f} (Level 1)")
        else:
            logger.warning(f"No vegetation detected with threshold {veg_threshold}! (Level 0)")
            mean_ndvi, mean_ndwi = 0.0, 0.0

        # 4. Object Detection & Crop-Specific Feature Extraction
        detector = DetectionEngine(paths['model'], logger)
        tiles = detector.get_tiles(rgb, 
                                   tile_size=crop_config["tile_size"],
                                   overlap=crop_config["tile_overlap"])
        plant_count = detector.run_inference(tiles, confidence=crop_config["confidence_threshold"])

        # 5. Crop-Specific Feature Detection
        crop_metrics = {}
        tassel_contours = []
        tiller_contours = []
        panicle_contours = []
        
        if crop_type.lower() == "maize":
            tassel_count, tassel_contours = detector.detect_tassels(rgb, nir)
            crop_metrics["tassel_count"] = int(tassel_count)
            yield_est = detector.estimate_maize_yield(plant_count, tassel_count, mean_ndvi)
            
        elif crop_type.lower() == "rice":
            rice_detector = RiceFeatureDetector(logger)
            tiller_count, tiller_contours = rice_detector.detect_tillers(nir, rgb, veg_mask)
            panicle_count, panicle_contours = rice_detector.detect_panicles(rgb, ndvi_map)
            crop_metrics["tiller_count"] = int(tiller_count)
            crop_metrics["panicle_count"] = int(panicle_count)
            yield_est = rice_detector.estimate_rice_yield(plant_count, tiller_count, panicle_count, mean_ndvi)
        else:
            # Fallback for unsupported crops
            yield_est = (plant_count * mean_ndvi) / 1000
            yield_est = round(yield_est, 2)

        # 6. Pest & Disease Detection
        pest_detector = PestDiseaseDetector(logger)
        pest_data = pest_detector.detect_diseases_spectral(ndvi_map, ndwi_map, rgb)
        leaf_damage = pest_detector.detect_leaf_damage(rgb)
        pest_detections = pest_detector.detect_pests(ndvi_map, rgb)
        
        # Combine all pest/disease detections
        all_detections = pest_data + leaf_damage + pest_detections
        
        # Convert detections to report format (location field removed for JSON serialization)
        pest_report = []
        for detection in all_detections:
            pest_report.append({
                "type": detection["type"],
                "confidence": float(detection["confidence"]),
                "affected_area_percentage": detection.get("affected_pixels", 0) // 1000  # Rough estimate
            })

        # 7. Visualizations (if enabled)
        viz_files = []
        if visualize:
            viz_engine = VisualizationEngine(logger)
            
            # Generate heatmaps
            ndvi_heatmap = viz_engine.generate_ndvi_heatmap(ndvi_map, farm_id)
            ndwi_heatmap = viz_engine.generate_ndwi_heatmap(ndwi_map, farm_id)
            
            # Annotate crop-specific features
            if crop_type.lower() == "maize" and tassel_contours:
                viz_engine.annotate_tassels(rgb, tassel_contours, farm_id)
            elif crop_type.lower() == "rice" and (tiller_contours or panicle_contours):
                viz_engine.annotate_tillers_panicles(rgb, tiller_contours, panicle_contours, farm_id)
            
            # Create summary visualization
            if ndvi_heatmap is not None and ndwi_heatmap is not None:
                viz_engine.create_analysis_summary(rgb, ndvi_heatmap, ndwi_heatmap, farm_id, crop_type)

        # 8. Report Generation
        report_gen = ReportGenerator(logger)
        final_report = report_gen.create_json_report(
            farm_id=farm_id,
            crop_type=crop_type,
            area_acres=crop_config["area_acres"],
            plant_count=plant_count,
            moisture=mean_ndwi,
            yield_val=yield_est,
            pest_data=pest_report,
            crop_metrics=crop_metrics
        )

        # 9. Save Output
        report_gen.save_report(final_report, output_dir="output")
        
        logger.info(f"Pipeline Complete. Farm: {final_report['farm_id']} | Crop: {crop_type} (Level 0)")
        return final_report

    except FileNotFoundError as e:
        logger.error(f"Critical Error: File not found - {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected Pipeline Failure: {e}", exc_info=True)
        raise


def main():
    # Command-line argument parsing
    parser = argparse.ArgumentParser(
        description="DroneCrop: Automated Drone-Based Crop Analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"Supported crops: {', '.join(list_supported_crops())}"
    )
    parser.add_argument("--crop", 
                       type=str, 
                       default="maize",
                       choices=list_supported_crops(),
                       help="Crop type to analyze (default: maize)")
    parser.add_argument("--farm-id",
                       type=str,
                       default="farm_001",
                       help="Farm identifier (default: farm_001)")
    parser.add_argument("--output",
                       type=str,
                       default="output",
                       help="Output directory for reports (default: output)")
    parser.add_argument("--no-viz",
                       action="store_true",
                       help="Disable visualization generation")
    
    args = parser.parse_args()
    
    # Initialize logging
    logger = setup_logging()
    
    try:
        # Run analysis
        report = process_crop_analysis(
            crop_type=args.crop,
            farm_id=args.farm_id,
            logger=logger,
            visualize=not args.no_viz
        )
        
        # Print formatted output
        print("\n" + "="*60)
        print(f"ANALYSIS COMPLETE: {args.crop.upper()}")
        print("="*60)
        print(json.dumps(report, indent=2))
        
    except Exception as e:
        logger.error(f"Failed to complete analysis: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()