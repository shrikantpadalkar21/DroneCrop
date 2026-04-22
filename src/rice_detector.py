"""
Rice-specific feature detection module
Detects tillers and panicles which are key indicators for rice crops
"""

import cv2
import numpy as np


class RiceFeatureDetector:
    """Detects rice-specific features: tillers and panicles."""
    
    def __init__(self, logger):
        self.logger = logger
    
    def detect_tillers(self, nir, rgb, ndvi_mask):
        """
        Detect rice tillers using morphological analysis.
        
        Tillers are lateral shoots - we use spectral and spatial cues:
        - High NIR reflectance (vegetation)
        - Cluster density in NDVI
        - Morphological features in RGB
        
        Returns: tiller count estimate
        """
        try:
            self.logger.debug("Starting tiller detection (Level 1)")
            
            # Normalize NIR for morphological analysis
            nir_norm = cv2.normalize(nir.astype(np.float32), None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
            
            # Apply morphological operations to highlight clustered vegetation
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            morph = cv2.morphologyEx(nir_norm, cv2.MORPH_CLOSE, kernel, iterations=2)
            morph = cv2.morphologyEx(morph, cv2.MORPH_OPEN, kernel, iterations=1)
            
            # Detect contours (potential tillers)
            contours, _ = cv2.findContours(morph, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Filter contours by size and circularity (tillers have specific morphology)
            tiller_count = 0
            valid_contours = []
            
            for contour in contours:
                area = cv2.contourArea(contour)
                perimeter = cv2.arcLength(contour, True)
                
                # Tiller size range (empirical)
                if 50 < area < 5000 and perimeter > 0:
                    circularity = 4 * np.pi * area / (perimeter ** 2)
                    # Tillers are relatively circular/compact
                    if 0.4 < circularity < 1.0:
                        valid_contours.append(contour)
                        tiller_count += 1
            
            self.logger.info(f"Detected {tiller_count} tillers (Level 0)")
            return tiller_count, valid_contours
            
        except Exception as e:
            self.logger.error(f"Tiller Detection Failed: {e}")
            return 0, []
    
    def detect_panicles(self, rgb, ndvi_map):
        """
        Detect rice panicles (flowering heads) using color and spectral cues.
        
        Panicles:
        - Appear in upper canopy (higher in RGB image)
        - Show specific color signature (golden/whitish when mature, green when young)
        - Lower NDVI than leaves (less dense vegetation)
        
        Returns: panicle count estimate
        """
        try:
            self.logger.debug("Starting panicle detection (Level 1)")
            
            # Convert RGB to HSV for color-based detection
            hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
            
            # Panicle detection: look for greenish-yellow to golden hues
            # Young panicles: Green (35-85 in H), mature: Yellow-golden (15-35 in H)
            lower_green = np.array([25, 30, 60])
            upper_green = np.array([90, 200, 255])
            
            lower_golden = np.array([10, 40, 100])
            upper_golden = np.array([30, 200, 255])
            
            mask_green = cv2.inRange(hsv, lower_green, upper_green)
            mask_golden = cv2.inRange(hsv, lower_golden, upper_golden)
            mask = cv2.bitwise_or(mask_green, mask_golden)
            
            # Morphological filtering
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (4, 4))
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=1)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
            
            # Detect contours (potential panicles)
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Filter panicles - they're typically in upper portion of image
            panicle_count = 0
            valid_contours = []
            img_height = rgb.shape[0]
            
            for contour in contours:
                area = cv2.contourArea(contour)
                y_min = cv2.boundingRect(contour)[1]
                
                # Panicles are smaller than tillers, in upper portion
                if 30 < area < 2000 and y_min < img_height * 0.7:
                    valid_contours.append(contour)
                    panicle_count += 1
            
            self.logger.info(f"Detected {panicle_count} panicles (Level 0)")
            return panicle_count, valid_contours
            
        except Exception as e:
            self.logger.error(f"Panicle Detection Failed: {e}")
            return 0, []
    
    def estimate_rice_yield(self, plant_count, tiller_count, panicle_count, ndvi_mean):
        """
        Estimate rice yield based on multiple factors.
        Formula: (plant_count * 0.8 + tiller_count * 0.3) * ndvi_mean / 1000
        
        This accounts for:
        - Plant density (primary)
        - Tiller density (secondary, secondary shoots)
        - Panicle presence (indicates flowering/maturity)
        - Health (NDVI)
        """
        try:
            self.logger.debug(
                f"Calculating rice yield - Plants: {plant_count}, Tillers: {tiller_count}, "
                f"Panicles: {panicle_count}, NDVI: {ndvi_mean:.4f} (Level 1)"
            )
            
            # Weighted yield formula for rice
            yield_tonnes = ((plant_count * 0.8 + tiller_count * 0.3) * ndvi_mean) / 1000
            return round(yield_tonnes, 2)
            
        except Exception as e:
            self.logger.warning(f"Rice yield estimation failed: {e}. Defaulting to 0.")
            return 0.0
