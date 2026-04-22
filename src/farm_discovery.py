"""
Farm Data Discovery Module
Automatically discovers and organizes farm image files in data directory.
Supports multiple farms with standard naming conventions.
"""

import os
import re
from pathlib import Path
from collections import defaultdict


class FarmDiscovery:
    """Discovers and catalogs farm image files in data directory."""
    
    def __init__(self, data_dir="data", logger=None):
        self.data_dir = data_dir
        self.logger = logger
    
    def discover_farms(self):
        """
        Discover all farm image sets in data directory.
        
        Supported naming conventions:
        1. Subdirectory structure:
           data/farm_001/DJI_*.jpg
           data/farm_001/DJI_*_MS_R.tif
           
        2. Flight-based naming (DJI convention):
           data/DJI_20260318162506_0048_D.JPG     (farm 1)
           data/DJI_20260318162506_0051_D.JPG     (farm 2)
           Flight numbers: 0048, 0051, etc.
           
        3. Farm-ID prefix:
           data/farm_001_DJI_*.jpg
           data/farm_001_DJI_*_MS_R.tif
        
        Returns: list of farm dicts with discovered paths
        """
        farms = {}
        
        if not os.path.exists(self.data_dir):
            if self.logger:
                self.logger.warning(f"Data directory not found: {self.data_dir}")
            return []
        
        # Strategy 1: Check for subdirectories (farm_001/, farm_002/, etc.)
        farms_subdir = self._discover_subdirectory_farms()
        if farms_subdir:
            return farms_subdir
        
        # Strategy 2: Check for flight-based organization in flat directory
        farms_flight = self._discover_flight_based_farms()
        if farms_flight:
            return farms_flight
        
        # Strategy 3: Farm-ID prefix in filename
        farms_prefix = self._discover_prefix_based_farms()
        if farms_prefix:
            return farms_prefix
        
        return []
    
    def _discover_subdirectory_farms(self):
        """Discover farms organized in subdirectories (farm_001/, farm_002/)."""
        farms = []
        farm_dirs = sorted([d for d in os.listdir(self.data_dir) 
                          if os.path.isdir(os.path.join(self.data_dir, d)) 
                          and d.startswith("farm_")])
        
        for farm_dir in farm_dirs:
            farm_path = os.path.join(self.data_dir, farm_dir)
            farm_data = self._extract_farm_files(farm_path)
            
            if farm_data:
                farm_data["farm_id"] = farm_dir  # Use directory name as farm_id
                farms.append(farm_data)
                if self.logger:
                    self.logger.info(f"Discovered farm: {farm_dir}")
        
        return farms
    
    def _discover_flight_based_farms(self):
        """
        Discover farms based on flight number (DJI convention).
        Groups files by flight number (e.g., 0048, 0051, 0055).
        """
        farms_by_flight = defaultdict(dict)
        
        # Pattern: DJI_YYYYMMDDHHMMSS_XXXX_*
        # Where XXXX is flight number
        flight_pattern = r"DJI_\d+_(\d{4})_"
        
        for filename in os.listdir(self.data_dir):
            filepath = os.path.join(self.data_dir, filename)
            if not os.path.isfile(filepath):
                continue
            
            match = re.search(flight_pattern, filename)
            if match:
                flight_num = match.group(1)
                
                # Categorize by band type
                if "_D." in filename or "_RGB." in filename:
                    farms_by_flight[flight_num]["rgb"] = filepath
                elif "_MS_R." in filename or "_R." in filename:
                    farms_by_flight[flight_num]["r"] = filepath
                elif "_MS_G." in filename or "_G." in filename:
                    farms_by_flight[flight_num]["g"] = filepath
                elif "_MS_NIR." in filename or "_NIR." in filename:
                    farms_by_flight[flight_num]["nir"] = filepath
                elif "_MS_RE." in filename or "_RE." in filename:
                    farms_by_flight[flight_num]["re"] = filepath
        
        # Convert to list with farm_id based on flight number
        farms = []
        for flight_num in sorted(farms_by_flight.keys()):
            farm_data = farms_by_flight[flight_num]
            required_files = ["rgb", "r", "g", "nir"]
            
            # Check if all required files present
            if all(key in farm_data for key in required_files):
                farm_data["farm_id"] = f"flight_{flight_num}"
                farm_data["flight_number"] = flight_num
                farms.append(farm_data)
                if self.logger:
                    self.logger.info(f"Discovered flight: {flight_num}")
            else:
                if self.logger:
                    self.logger.debug(f"Incomplete flight {flight_num}: {list(farm_data.keys())}")
        
        return farms
    
    def _discover_prefix_based_farms(self):
        """Discover farms based on farm-ID prefix in filename."""
        farms_by_id = defaultdict(dict)
        
        # Pattern: farm_XXX_DJI_*
        farm_prefix_pattern = r"(farm_\d{3}|farm_\w+)_"
        
        for filename in os.listdir(self.data_dir):
            filepath = os.path.join(self.data_dir, filename)
            if not os.path.isfile(filepath):
                continue
            
            match = re.match(farm_prefix_pattern, filename)
            if match:
                farm_id = match.group(1)
                
                # Categorize by band type
                if "_D." in filename or "_RGB." in filename:
                    farms_by_id[farm_id]["rgb"] = filepath
                elif "_MS_R." in filename or "_R." in filename:
                    farms_by_id[farm_id]["r"] = filepath
                elif "_MS_G." in filename or "_G." in filename:
                    farms_by_id[farm_id]["g"] = filepath
                elif "_MS_NIR." in filename or "_NIR." in filename:
                    farms_by_id[farm_id]["nir"] = filepath
                elif "_MS_RE." in filename or "_RE." in filename:
                    farms_by_id[farm_id]["re"] = filepath
        
        # Convert to list
        farms = []
        for farm_id in sorted(farms_by_id.keys()):
            farm_data = farms_by_id[farm_id]
            required_files = ["rgb", "r", "g", "nir"]
            
            if all(key in farm_data for key in required_files):
                farm_data["farm_id"] = farm_id
                farms.append(farm_data)
                if self.logger:
                    self.logger.info(f"Discovered farm: {farm_id}")
            else:
                if self.logger:
                    self.logger.debug(f"Incomplete farm {farm_id}: {list(farm_data.keys())}")
        
        return farms
    
    def _extract_farm_files(self, farm_path):
        """Extract band files from farm directory."""
        farm_data = {}
        band_extensions = {".jpg", ".jpeg", ".tif", ".tiff"}
        
        for filename in os.listdir(farm_path):
            if not filename.lower().endswith(tuple(band_extensions)):
                continue
            
            filepath = os.path.join(farm_path, filename)
            
            # Categorize by band
            if "_D." in filename or "_RGB." in filename or filename.endswith((".jpg", ".jpeg")):
                farm_data["rgb"] = filepath
            elif "_MS_R." in filename or "_R.tif" in filename:
                farm_data["r"] = filepath
            elif "_MS_G." in filename or "_G.tif" in filename:
                farm_data["g"] = filepath
            elif "_MS_NIR." in filename or "_NIR.tif" in filename:
                farm_data["nir"] = filepath
            elif "_MS_RE." in filename or "_RE.tif" in filename:
                farm_data["re"] = filepath
        
        # Check for required files
        required = ["rgb", "r", "g", "nir"]
        if all(key in farm_data for key in required):
            return farm_data
        
        if self.logger:
            self.logger.debug(f"Incomplete farm in {farm_path}: {list(farm_data.keys())}")
        
        return None
    
    def get_farm_paths(self, farm_id):
        """Get paths for a specific farm."""
        farms = self.discover_farms()
        for farm in farms:
            if farm["farm_id"] == farm_id:
                return {
                    "r": farm["r"],
                    "g": farm["g"],
                    "nir": farm["nir"],
                    "rgb": farm["rgb"],
                    "model": "models/yolov8n.pt"
                }
        return None
    
    def list_all_farms(self):
        """Get list of all discovered farm IDs."""
        farms = self.discover_farms()
        return [farm["farm_id"] for farm in farms]


def organize_sample_data(data_dir="data"):
    """
    Helper function to organize sample data.
    Creates subdirectories for multiple farms from flat files.
    
    Call this if you have multiple farms mixed in data/ folder.
    """
    farms_by_flight = defaultdict(list)
    flight_pattern = r"DJI_\d+_(\d{4})_"
    
    print("Organizing sample data...")
    
    for filename in os.listdir(data_dir):
        filepath = os.path.join(data_dir, filename)
        if not os.path.isfile(filepath):
            continue
        
        match = re.search(flight_pattern, filename)
        if match:
            flight_num = match.group(1)
            farms_by_flight[flight_num].append(filename)
    
    print(f"Found {len(farms_by_flight)} farm flights\n")
    
    for flight_num in sorted(farms_by_flight.keys()):
        farm_subdir = os.path.join(data_dir, f"farm_{flight_num}")
        
        if not os.path.exists(farm_subdir):
            os.makedirs(farm_subdir)
            print(f"Created directory: {farm_subdir}")
        
        for filename in farms_by_flight[flight_num]:
            old_path = os.path.join(data_dir, filename)
            new_path = os.path.join(farm_subdir, filename)
            
            # In production, use: shutil.move(old_path, new_path)
            # For now, just show what would be moved
            print(f"  Would move: {filename}")
