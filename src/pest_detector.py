"""
Pest and disease detection module.
Uses spectral anomalies, color cues, and texture analysis.
"""

import cv2
import numpy as np


class PestDiseaseDetector:
    """Detect pests and diseases in crop imagery."""
    
    def __init__(self, logger):
        self.logger = logger
    
    def detect_diseases_spectral(self, ndvi_map, ndwi_map, rgb, disease_threshold=0.3):
        """
        Detect diseased areas using spectral analysis.
        Diseases typically show:
        - Lower NDVI (reduced photosynthesis)
        - Irregular NDVI patterns
        - Color changes in RGB (brown spots, yellowing, etc.)
        
        Returns: list of detected regions with confidence
        """
        try:
            self.logger.debug("Starting spectral-based disease detection (Level 1)")
            
            detections = []
            
            # 1. Low NDVI regions (potential disease)
            low_ndvi_mask = ndvi_map < -0.1  # Degraded vegetation
            
            # 2. NDVI anomalies - use local variance
            kernel_size = 15
            ndvi_mean = cv2.blur(ndvi_map.astype(np.float32), (kernel_size, kernel_size))
            ndvi_diff = np.abs(ndvi_map - ndvi_mean)
            anomaly_mask = ndvi_diff > 0.2
            
            # 3. Color-based detection (diseased leaves show discoloration)
            # Convert to HSV for better color analysis
            hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
            
            # Brown/necrotic spots: specific saturation and hue ranges
            lower_brown = np.array([10, 30, 50])
            upper_brown = np.array([25, 200, 200])
            brown_mask = cv2.inRange(hsv, lower_brown, upper_brown)
            
            # Yellow/chlorotic areas: high value, lower saturation
            lower_yellow = np.array([20, 20, 100])
            upper_yellow = np.array([35, 150, 255])
            yellow_mask = cv2.inRange(hsv, lower_yellow, upper_yellow)
            
            # Combine disease indicators
            disease_mask = cv2.bitwise_or(
                cv2.bitwise_or(low_ndvi_mask.astype(np.uint8) * 255, anomaly_mask.astype(np.uint8) * 255),
                cv2.bitwise_or(brown_mask, yellow_mask)
            )
            
            # Find contours of diseased regions
            disease_mask_uint8 = (disease_mask > 127).astype(np.uint8) * 255
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            disease_mask_uint8 = cv2.morphologyEx(disease_mask_uint8, cv2.MORPH_CLOSE, kernel, iterations=1)
            
            contours, _ = cv2.findContours(disease_mask_uint8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Filter and classify detected regions
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 100:  # Minimum size threshold
                    x, y, w, h = cv2.boundingRect(contour)
                    region_ndvi = ndvi_map[y:y+h, x:x+w]
                    
                    # Calculate confidence based on NDVI degradation
                    healthy_ndvi_threshold = 0.5
                    if region_ndvi.size > 0:
                        mean_region_ndvi = np.mean(region_ndvi)
                        confidence = max(0, (healthy_ndvi_threshold - mean_region_ndvi) / healthy_ndvi_threshold)
                        
                        if confidence > disease_threshold:
                            detections.append({
                                "type": "general_disease",
                                "location": (x, y, w, h),
                                "confidence": min(1.0, float(confidence)),
                                "affected_pixels": int(area)
                            })
            
            self.logger.info(f"Detected {len(detections)} potential disease regions (Level 0)")
            return detections
        
        except Exception as e:
            self.logger.error(f"Spectral disease detection failed: {e}")
            return []
    
    def detect_leaf_damage(self, rgb, damage_threshold=0.2):
        """
        Detect leaf damage patterns using edge detection and morphology.
        Pest damage shows: irregular edges, holes, tattering
        """
        try:
            self.logger.debug("Starting leaf damage detection (Level 1)")
            
            # Convert to grayscale
            gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
            
            # Edge detection
            edges = cv2.Canny(gray, 50, 150)
            
            # Detect damaged areas - high edge density indicates damage
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
            edge_density = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel, iterations=1)
            edge_density = cv2.blur(edge_density.astype(np.float32), (10, 10))
            
            # Threshold to find high edge density areas
            damage_mask = (edge_density > 100).astype(np.uint8) * 255
            
            contours, _ = cv2.findContours(damage_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            detections = []
            for contour in contours:
                area = cv2.contourArea(contour)
                if 50 < area < 10000:
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Calculate damage severity
                    region_edges = edges[y:y+h, x:x+w]
                    edge_ratio = np.sum(region_edges > 0) / (w * h) if w * h > 0 else 0
                    
                    if edge_ratio > damage_threshold:
                        detections.append({
                            "type": "leaf_damage",
                            "location": (x, y, w, h),
                            "confidence": min(1.0, float(edge_ratio)),
                            "severity": "high" if edge_ratio > 0.4 else "medium"
                        })
            
            self.logger.info(f"Detected {len(detections)} leaf damage regions (Level 0)")
            return detections
        
        except Exception as e:
            self.logger.error(f"Leaf damage detection failed: {e}")
            return []
    
    def detect_pests(self, ndvi_map, rgb):
        """
        Detect pest indicators (indirect detection through damage patterns).
        Common pests create: defoliation (low local NDVI), irregular patterns
        """
        try:
            self.logger.debug("Starting pest detection (Level 1)")
            
            detections = []
            
            # Pest damage typically shows as scattered low NDVI regions
            # Create a pest likelihood map
            kernel_size = 11
            ndvi_local_max = cv2.dilate(ndvi_map.astype(np.float32), 
                                       cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size)))
            ndvi_local_min = cv2.erode(ndvi_map.astype(np.float32), 
                                      cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size)))
            
            # High variation indicates pest pressure
            variation = ndvi_local_max - ndvi_local_min
            pest_mask = (variation > 0.3).astype(np.uint8) * 255
            
            contours, _ = cv2.findContours(pest_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 50:
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Confidence based on variation intensity
                    region_variation = variation[y:y+h, x:x+w]
                    confidence = min(1.0, float(np.mean(region_variation) / 0.5))
                    
                    if confidence > 0.3:
                        detections.append({
                            "type": "pest_infestation",
                            "location": (x, y, w, h),
                            "confidence": confidence,
                            "affected_area_percentage": int(float(area) / (rgb.shape[0] * rgb.shape[1]) * 100)
                        })
            
            self.logger.info(f"Detected {len(detections)} pest infestations (Level 0)")
            return detections
        
        except Exception as e:
            self.logger.error(f"Pest detection failed: {e}")
            return []
    
    def analyze_health(self, ndvi_map, ndwi_map):
        """
        Overall health analysis combining spectral indices.
        Returns health score 0-100 and risk level.
        """
        try:
            healthy_mask = ndvi_map > 0.5
            if not np.any(healthy_mask):
                return {"health_score": 0, "risk_level": "critical"}
            
            healthy_ndvi = ndvi_map[healthy_mask]
            health_score = int(np.mean(healthy_ndvi) * 100)
            
            if health_score > 70:
                risk_level = "low"
            elif health_score > 40:
                risk_level = "medium"
            else:
                risk_level = "high"
            
            return {
                "health_score": health_score,
                "risk_level": risk_level,
                "mean_ndvi": float(np.mean(ndvi_map)),
                "mean_ndwi": float(np.mean(ndwi_map))
            }
        
        except Exception as e:
            self.logger.warning(f"Health analysis failed: {e}")
            return {"health_score": 0, "risk_level": "unknown"}
