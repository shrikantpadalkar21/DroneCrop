#!/usr/bin/env python
"""
Data Organization Utility
Organize multiple farm images for batch processing.

Supports creating test data structures for batch processing.
"""

import os
import shutil
import argparse
from pathlib import Path


def create_sample_data_structure(data_dir="data"):
    """
    Create a sample data structure for multiple farms.
    
    This creates subdirectories for farms with symlinks/copies of sample data
    to demonstrate batch processing capability.
    """
    print(f"Organizing data in {data_dir}/...\n")
    
    if not os.path.exists(data_dir):
        print(f"❌ Data directory not found: {data_dir}")
        return False
    
    # Get all files in data directory
    files = [f for f in os.listdir(data_dir) 
             if os.path.isfile(os.path.join(data_dir, f)) 
             and (f.lower().endswith(('.jpg', '.jpeg', '.tif', '.tiff')))]
    
    if not files:
        print(f"❌ No image files found in {data_dir}/")
        return False
    
    print(f"Found {len(files)} image files\n")
    
    # Check if files follow DJI naming convention
    dji_files = [f for f in files if f.startswith("DJI_")]
    
    if dji_files:
        print("📋 DJI naming convention detected")
        print(f"  Files: {dji_files[:3]}{'...' if len(dji_files) > 3 else ''}\n")
        
        # Extract flight numbers
        import re
        flights = set()
        flight_pattern = r"DJI_\d+_(\d{4})_"
        
        for filename in dji_files:
            match = re.search(flight_pattern, filename)
            if match:
                flight_num = match.group(1)
                flights.add(flight_num)
        
        if flights:
            print(f"Found {len(flights)} flight(s): {', '.join(sorted(flights))}\n")
            
            # Organize by flight
            for flight_num in sorted(flights):
                farm_subdir = os.path.join(data_dir, f"farm_{flight_num}")
                
                if not os.path.exists(farm_subdir):
                    os.makedirs(farm_subdir)
                    print(f"✓ Created: {farm_subdir}/")
                
                # Copy/link files for this flight
                for filename in dji_files:
                    if f"_{flight_num}_" in filename:
                        src = os.path.join(data_dir, filename)
                        dst = os.path.join(farm_subdir, filename)
                        
                        if not os.path.exists(dst):
                            # Use hard link for efficiency (or shutil.copy2 for copy)
                            try:
                                os.link(src, dst)  # Hard link
                                print(f"  → {filename}")
                            except OSError:
                                # Fallback to copy if hard linking fails
                                shutil.copy2(src, dst)
                                print(f"  → {filename} (copied)")
    else:
        print("ℹ️  Standard DJI naming not detected")
        print("  Create subdirectories manually or rename files to DJI format")
    
    print("\n✓ Data organization complete!")
    print(f"  Run: python batch_process.py --list  (to see discovered farms)")
    
    return True


def suggest_directory_structure():
    """Print recommended directory structures for batch processing."""
    print("""
📁 RECOMMENDED DATA STRUCTURES FOR BATCH PROCESSING

Option 1: Subdirectory Structure (Recommended)
────────────────────────────────────────────────
data/
├── farm_001/
│   ├── DJI_20260318162506_0048_D.JPG
│   ├── DJI_20260318162506_0048_MS_R.TIF
│   ├── DJI_20260318162506_0048_MS_G.TIF
│   ├── DJI_20260318162506_0048_MS_NIR.TIF
│   └── DJI_20260318162506_0048_MS_RE.TIF (optional)
├── farm_002/
│   ├── DJI_20260318162506_0051_D.JPG
│   ├── DJI_20260318162506_0051_MS_R.TIF
│   ├── DJI_20260318162506_0051_MS_G.TIF
│   ├── DJI_20260318162506_0051_MS_NIR.TIF
│   └── (...)

Option 2: Flight-Based Organization (Auto-detected)
──────────────────────────────────────────────────────
data/
├── DJI_20260318162506_0048_D.JPG
├── DJI_20260318162506_0048_MS_R.TIF
├── DJI_20260318162506_0048_MS_G.TIF
├── DJI_20260318162506_0048_MS_NIR.TIF
├── DJI_20260318162506_0051_D.JPG          ← Different flight number
├── DJI_20260318162506_0051_MS_R.TIF
├── DJI_20260318162506_0051_MS_G.TIF
├── DJI_20260318162506_0051_MS_NIR.TIF
└── (...)

Option 3: Farm-ID Prefix (Auto-detected)
──────────────────────────────────────────
data/
├── farm_001_DJI_20260318162506_0048_D.JPG
├── farm_001_DJI_20260318162506_0048_MS_R.TIF
├── farm_001_DJI_20260318162506_0048_MS_G.TIF
├── farm_001_DJI_20260318162506_0048_MS_NIR.TIF
├── farm_002_DJI_20260318162506_0051_D.JPG
├── farm_002_DJI_20260318162506_0051_MS_R.TIF
├── farm_002_DJI_20260318162506_0051_MS_G.TIF
├── farm_002_DJI_20260318162506_0051_MS_NIR.TIF
└── (...)

All options are auto-detected! Choose one and organize your files accordingly.
    """)


def main():
    parser = argparse.ArgumentParser(
        description="Data Organization Utility for Batch Processing",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Organize existing data by flight number
  python organize_data.py --organize

  # Show recommended structures
  python organize_data.py --show-examples

  # Organize custom data directory
  python organize_data.py --organize --data-dir /path/to/data
        """
    )
    
    parser.add_argument("--organize",
                       action="store_true",
                       help="Organize data into subdirectories by flight")
    
    parser.add_argument("--data-dir",
                       type=str,
                       default="data",
                       help="Data directory to organize (default: data)")
    
    parser.add_argument("--show-examples",
                       action="store_true",
                       help="Show recommended directory structures")
    
    args = parser.parse_args()
    
    if args.show_examples:
        suggest_directory_structure()
        return
    
    if args.organize:
        create_sample_data_structure(args.data_dir)
        return
    
    # Default: show examples
    suggest_directory_structure()


if __name__ == "__main__":
    main()
