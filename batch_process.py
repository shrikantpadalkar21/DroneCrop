#!/usr/bin/env python
"""
Batch Processing Script - Process Multiple Farms
Automatically discovers farms in data/ directory and processes them.
"""

import os
import json
import argparse
import sys
from pathlib import Path
from src.logger_config import setup_logging
from src.farm_discovery import FarmDiscovery
from main import process_crop_analysis


def batch_process_farms(crop_type="maize", data_dir="data", output_dir="output", 
                       visualize=True, max_farms=None, logger=None):
    """
    Process multiple farms discovered in data directory.
    
    Args:
        crop_type: Type of crop (maize, rice)
        data_dir: Directory containing farm data
        output_dir: Output directory for reports
        visualize: Generate visualizations
        max_farms: Limit number of farms to process (None = all)
        logger: Logger instance
    
    Returns:
        dict with processing results
    """
    if logger is None:
        logger = setup_logging()
    
    # Create output directory
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Discover farms
    logger.info(f"Discovering farms in {data_dir}...")
    discoverer = FarmDiscovery(data_dir, logger)
    farms = discoverer.discover_farms()
    
    if not farms:
        logger.error(f"No complete farm datasets found in {data_dir}")
        print("❌ No farms found. Please check data directory structure.")
        print("\nExpected structures:")
        print("1. Subdirectories: data/farm_001/DJI_*.jpg, data/farm_001/DJI_*_MS_*.tif")
        print("2. Flight-based: data/DJI_*_0048_D.JPG, data/DJI_*_0048_MS_*.tif")
        print("3. Prefix-based: data/farm_001_DJI_*.jpg, data/farm_001_DJI_*_MS_*.tif")
        return {"success": False, "farms_processed": 0, "error": "No farms found"}
    
    # Limit farms if specified
    if max_farms:
        farms = farms[:max_farms]
    
    logger.info(f"Discovered {len(farms)} farm(s): {[f['farm_id'] for f in farms]}")
    print(f"\n{'='*70}")
    print(f"📊 BATCH PROCESSING: {len(farms)} farm(s) - {crop_type.upper()}")
    print(f"{'='*70}\n")
    
    # Process each farm
    results = {
        "success": True,
        "crop_type": crop_type,
        "timestamp": None,
        "farms_processed": 0,
        "farms_failed": 0,
        "reports": []
    }
    
    for idx, farm in enumerate(farms, 1):
        farm_id = farm["farm_id"]
        
        print(f"[{idx}/{len(farms)}] Processing {farm_id}...")
        
        try:
            # Build paths dictionary
            paths = {
                "r": farm["r"],
                "g": farm["g"],
                "nir": farm["nir"],
                "rgb": farm["rgb"],
                "model": "models/yolov8n.pt"
            }
            
            # Run analysis
            report = process_crop_analysis(
                crop_type=crop_type,
                farm_id=farm_id,
                paths=paths,
                logger=logger,
                visualize=visualize
            )
            
            # Save report path
            results["reports"].append({
                "farm_id": farm_id,
                "timestamp": report.get("timestamp"),
                "status": "success",
                "plant_count": report.get("crop_metadata", {}).get("estimated_plant_count"),
                "yield_estimate": report.get("analysis", {}).get("yield_estimate_tonnes")
            })
            
            results["farms_processed"] += 1
            print(f"  ✓ Success: {report['analysis']['yield_estimate_tonnes']} tonnes yield\n")
            
        except FileNotFoundError as e:
            logger.error(f"File not found for {farm_id}: {e}")
            results["reports"].append({
                "farm_id": farm_id,
                "status": "failed",
                "error": f"File not found: {e}"
            })
            results["farms_failed"] += 1
            print(f"  ❌ Failed: File not found\n")
            
        except Exception as e:
            logger.error(f"Error processing {farm_id}: {e}", exc_info=True)
            results["reports"].append({
                "farm_id": farm_id,
                "status": "failed",
                "error": str(e)
            })
            results["farms_failed"] += 1
            print(f"  ❌ Failed: {str(e)[:50]}...\n")
    
    # Summary
    print(f"{'='*70}")
    print(f"📈 BATCH PROCESSING SUMMARY")
    print(f"{'='*70}")
    print(f"Total farms: {len(farms)}")
    print(f"Processed: {results['farms_processed']} ✓")
    print(f"Failed: {results['farms_failed']} ❌")
    
    if results["reports"]:
        print(f"\n📋 Results:")
        for report in results["reports"]:
            status = "✓" if report["status"] == "success" else "❌"
            if report["status"] == "success":
                yield_est = report.get("yield_estimate", "N/A")
                print(f"  {status} {report['farm_id']}: {yield_est} tonnes")
            else:
                print(f"  {status} {report['farm_id']}: {report.get('error', 'Unknown error')}")
    
    print(f"\n📁 Output directory: {output_dir}/")
    
    # Save batch results summary
    summary_path = os.path.join(output_dir, f"batch_summary_{crop_type}.json")
    with open(summary_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    logger.info(f"Batch processing complete. Summary saved to {summary_path}")
    
    return results


def main():
    parser = argparse.ArgumentParser(
        description="Batch Process Multiple Farms",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process all farms (auto-discover)
  python batch_process.py

  # Process only maize farms
  python batch_process.py --crop maize

  # Process only rice farms
  python batch_process.py --crop rice

  # Process first 3 farms only
  python batch_process.py --max-farms 3

  # Skip visualizations (faster)
  python batch_process.py --no-viz

  # Custom data directory
  python batch_process.py --data-dir /path/to/drone/data
        """
    )
    
    parser.add_argument("--crop",
                       type=str,
                       default="maize",
                       choices=["maize", "rice"],
                       help="Crop type to analyze (default: maize)")
    
    parser.add_argument("--data-dir",
                       type=str,
                       default="data",
                       help="Data directory containing farm images (default: data)")
    
    parser.add_argument("--output",
                       type=str,
                       default="output",
                       help="Output directory for reports (default: output)")
    
    parser.add_argument("--max-farms",
                       type=int,
                       default=None,
                       help="Maximum number of farms to process (default: all)")
    
    parser.add_argument("--no-viz",
                       action="store_true",
                       help="Disable visualization generation (faster)")
    
    parser.add_argument("--list",
                       action="store_true",
                       help="List discovered farms and exit")
    
    args = parser.parse_args()
    
    # Initialize logger
    logger = setup_logging()
    
    # List farms and exit
    if args.list:
        discoverer = FarmDiscovery(args.data_dir, logger)
        farms = discoverer.discover_farms()
        
        if farms:
            print(f"\n📋 Discovered {len(farms)} farm(s):\n")
            for idx, farm in enumerate(farms, 1):
                print(f"  {idx}. {farm['farm_id']}")
                print(f"     RGB: {os.path.basename(farm['rgb'])}")
                print(f"     Bands: R, G, NIR")
            print()
        else:
            print("\n❌ No farms found in data directory\n")
        return
    
    # Run batch processing
    try:
        results = batch_process_farms(
            crop_type=args.crop,
            data_dir=args.data_dir,
            output_dir=args.output,
            visualize=not args.no_viz,
            max_farms=args.max_farms,
            logger=logger
        )
        
        # Exit with status code
        sys.exit(0 if results["success"] and results["farms_failed"] == 0 else 1)
        
    except KeyboardInterrupt:
        logger.warning("Batch processing interrupted by user")
        print("\n⚠️  Batch processing interrupted\n")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Batch processing failed: {e}", exc_info=True)
        print(f"\n❌ Error: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
