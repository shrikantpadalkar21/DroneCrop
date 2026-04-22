import cv2
import numpy as np
from ultralytics import YOLO


class DetectionEngine:
    def __init__(self, model_path, logger):
        self.logger = logger
        try:
            # IMPORTANT: Use your trained maize model here, not yolov8n.pt
            self.model = YOLO(model_path)
            self.logger.info(f"Model loaded: {model_path} (Level 0)")
        except Exception as e:
            self.logger.error(f"Failed to load YOLO model: {e}")
            raise

    def get_tiles(self, image, tile_size=640, overlap=0.1):
        """Tiles with overlap to improve detection of edge-cases."""
        tiles = []
        h, w = image.shape[:2]
        stride = int(tile_size * (1 - overlap))
        
        self.logger.debug(f"Tiling with {overlap*100}% overlap (Level 1)")
        
        for i in range(0, h - tile_size + 1, stride):
            for j in range(0, w - tile_size + 1, stride):
                tile = image[i:i+tile_size, j:j+tile_size]
                tiles.append((tile, i, j))
        
        self.logger.info(f"Generated {len(tiles)} overlapping tiles (Level 0)")
        return tiles

    def run_inference(self, tiles, confidence=0.25):
        count = 0
        self.logger.info(f"Inference started with Conf: {confidence} (Level 0)")
        for tile, y, x in tiles:
            try:
                # Lowering confidence slightly helps detect smaller plants
                results = self.model(tile, conf=confidence, verbose=False)
                boxes = results[0].boxes
                if boxes is not None:
                    count += len(boxes)
            except Exception as e:
                self.logger.warning(f"Error on tile {x},{y}: {e}")
        return count

    def detect_tassels(self, rgb, nir):
        """
        Detect maize tassels using spectral and morphological analysis.
        
        Tassels:
        - Located at top of plant
        - Lower NDVI than leaves (less dense vegetation)
        - Distinctive color: pollen can appear golden/yellowish
        - Morphologically different from leaves
        
        Returns: tassel count estimate
        """
        try:
            self.logger.debug("Starting tassel detection (Level 1)")
            
            # Normalize images
            nir_norm = cv2.normalize(nir.astype(np.float32), None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
            
            # HSV-based color detection for tassel region
            hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
            
            # Tassels typically show: golden, brown, yellow hues (pollen-bearing)
            lower_tassel = np.array([10, 30, 80])
            upper_tassel = np.array([40, 200, 255])
            
            mask_tassel = cv2.inRange(hsv, lower_tassel, upper_tassel)
            
            # Morphological refinement
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            mask_tassel = cv2.morphologyEx(mask_tassel, cv2.MORPH_CLOSE, kernel, iterations=1)
            mask_tassel = cv2.morphologyEx(mask_tassel, cv2.MORPH_OPEN, kernel, iterations=1)
            
            # Find contours
            contours, _ = cv2.findContours(mask_tassel, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Filter tassels - they appear in upper portion of canopy
            tassel_count = 0
            valid_contours = []
            img_height = rgb.shape[0]
            
            for contour in contours:
                area = cv2.contourArea(contour)
                y_min = cv2.boundingRect(contour)[1]
                
                # Tassels are typically in top 40% of canopy, moderate size
                if 100 < area < 3000 and y_min < img_height * 0.4:
                    valid_contours.append(contour)
                    tassel_count += 1
            
            self.logger.info(f"Detected {tassel_count} tassels (Level 0)")
            return tassel_count, valid_contours
            
        except Exception as e:
            self.logger.error(f"Tassel Detection Failed: {e}")
            return 0, []
    
    def estimate_maize_yield(self, plant_count, tassel_count, ndvi_mean):
        """
        Estimate maize yield incorporating tassel information.
        Tassels indicate males flowers - presence indicates flowering stage.
        
        Formula: (plant_count * 0.9 + tassel_count * 0.1) * ndvi_mean / 1000
        """
        try:
            self.logger.debug(
                f"Calculating maize yield - Plants: {plant_count}, Tassels: {tassel_count}, "
                f"NDVI: {ndvi_mean:.4f} (Level 1)"
            )
            
            # Original formula + tassel factor
            yield_tonnes = ((plant_count * 0.9 + tassel_count * 0.1) * ndvi_mean) / 1000
            return round(yield_tonnes, 2)
            
        except Exception as e:
            self.logger.warning(f"Maize yield estimation failed: {e}. Defaulting to 0.")
            return 0.0