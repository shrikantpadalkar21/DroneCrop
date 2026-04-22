"""
Visualization module for crop analysis outputs.
Generates heatmaps, annotated images, and detection overlays.
"""

import cv2
import numpy as np
import os
from datetime import datetime


class VisualizationEngine:
    """Create visual outputs for crop analysis results."""
    
    def __init__(self, logger, output_dir="output"):
        self.logger = logger
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    def generate_ndvi_heatmap(self, ndvi_map, farm_id, save=True):
        """
        Generate NDVI heatmap visualization.
        NDVI values: -1 to 1 (dark=low health, bright=high health)
        """
        try:
            self.logger.debug("Generating NDVI heatmap (Level 1)")
            
            # Normalize NDVI to 0-255 for visualization
            ndvi_vis = ((ndvi_map + 1) / 2 * 255).astype(np.uint8)
            
            # Apply color map (green for vegetation)
            heatmap = cv2.applyColorMap(ndvi_vis, cv2.COLORMAP_JET)
            
            if save:
                filename = f"heatmap_ndvi_{farm_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                filepath = os.path.join(self.output_dir, filename)
                cv2.imwrite(filepath, heatmap)
                self.logger.info(f"NDVI heatmap saved: {filepath} (Level 0)")
            
            return heatmap
        except Exception as e:
            self.logger.error(f"Failed to generate NDVI heatmap: {e}")
            return None
    
    def generate_ndwi_heatmap(self, ndwi_map, farm_id, save=True):
        """
        Generate NDWI heatmap for soil moisture visualization.
        NDWI values: -1 to 1 (blue=dry, yellow=moist)
        """
        try:
            self.logger.debug("Generating NDWI heatmap (Level 1)")
            
            # Normalize NDWI to 0-255 for visualization
            ndwi_vis = ((ndwi_map + 1) / 2 * 255).astype(np.uint8)
            
            # Apply color map (blue-yellow for moisture)
            heatmap = cv2.applyColorMap(ndwi_vis, cv2.COLORMAP_RAINBOW)
            
            if save:
                filename = f"heatmap_ndwi_{farm_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                filepath = os.path.join(self.output_dir, filename)
                cv2.imwrite(filepath, heatmap)
                self.logger.info(f"NDWI heatmap saved: {filepath} (Level 0)")
            
            return heatmap
        except Exception as e:
            self.logger.error(f"Failed to generate NDWI heatmap: {e}")
            return None
    
    def draw_contours_on_image(self, image, contours, label="Detection", color=(0, 255, 0), thickness=2):
        """Draw contours on image."""
        result = image.copy()
        cv2.drawContours(result, contours, -1, color, thickness)
        return result
    
    def draw_bounding_boxes(self, image, detections, label="Plant", color=(0, 255, 0), thickness=2):
        """
        Draw bounding boxes on image.
        
        Args:
            detections: List of (x1, y1, x2, y2) or contours
        """
        result = image.copy()
        for detection in detections:
            if isinstance(detection, np.ndarray):
                # Contour
                cv2.drawContours(result, [detection], 0, color, thickness)
            else:
                # Bounding box (x1, y1, x2, y2)
                x1, y1, x2, y2 = detection
                cv2.rectangle(result, (int(x1), int(y1)), (int(x2), int(y2)), color, thickness)
        return result
    
    def annotate_tassels(self, rgb, tassel_contours, farm_id, save=True):
        """Annotate detected tassels on RGB image."""
        try:
            self.logger.debug(f"Annotating {len(tassel_contours)} tassels (Level 1)")
            
            result = rgb.copy()
            # Draw tassel contours in red
            cv2.drawContours(result, tassel_contours, -1, (255, 0, 0), 2)
            
            # Add count text
            count_text = f"Tassels: {len(tassel_contours)}"
            cv2.putText(result, count_text, (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 
                       1.5, (255, 0, 0), 2)
            
            if save:
                filename = f"annotated_tassels_{farm_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                filepath = os.path.join(self.output_dir, filename)
                # Convert BGR to RGB for saving (cv2 saves in BGR)
                cv2.imwrite(filepath, cv2.cvtColor(result, cv2.COLOR_RGB2BGR))
                self.logger.info(f"Tassel annotations saved: {filepath} (Level 0)")
            
            return result
        except Exception as e:
            self.logger.error(f"Failed to annotate tassels: {e}")
            return None
    
    def annotate_tillers_panicles(self, rgb, tiller_contours, panicle_contours, farm_id, save=True):
        """Annotate detected tillers and panicles on RGB image."""
        try:
            self.logger.debug(f"Annotating {len(tiller_contours)} tillers and {len(panicle_contours)} panicles (Level 1)")
            
            result = rgb.copy()
            
            # Draw tillers in green
            cv2.drawContours(result, tiller_contours, -1, (0, 255, 0), 2)
            
            # Draw panicles in yellow
            cv2.drawContours(result, panicle_contours, -1, (0, 255, 255), 2)
            
            # Add count text
            tiller_text = f"Tillers: {len(tiller_contours)}"
            panicle_text = f"Panicles: {len(panicle_contours)}"
            cv2.putText(result, tiller_text, (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 
                       1.2, (0, 255, 0), 2)
            cv2.putText(result, panicle_text, (30, 120), cv2.FONT_HERSHEY_SIMPLEX, 
                       1.2, (0, 255, 255), 2)
            
            if save:
                filename = f"annotated_rice_features_{farm_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                filepath = os.path.join(self.output_dir, filename)
                cv2.imwrite(filepath, cv2.cvtColor(result, cv2.COLOR_RGB2BGR))
                self.logger.info(f"Rice feature annotations saved: {filepath} (Level 0)")
            
            return result
        except Exception as e:
            self.logger.error(f"Failed to annotate rice features: {e}")
            return None
    
    def create_analysis_summary(self, rgb, ndvi_heatmap, ndwi_heatmap, farm_id, crop_type, save=True):
        """Create a composite summary visualization."""
        try:
            self.logger.debug("Creating analysis summary visualization (Level 1)")
            
            # Resize all images to same size for grid layout
            h, w = rgb.shape[:2]
            target_h, target_w = h // 2, w // 2
            
            rgb_resized = cv2.resize(rgb, (target_w, target_h))
            ndvi_resized = cv2.resize(ndvi_heatmap, (target_w, target_h))
            ndwi_resized = cv2.resize(ndwi_heatmap, (target_w, target_h))
            
            # Create 2x2 grid
            top_row = np.hstack([rgb_resized, ndvi_resized])
            bottom_row = np.hstack([ndwi_resized, np.zeros_like(ndvi_resized)])
            
            summary = np.vstack([top_row, bottom_row])
            
            # Add labels
            cv2.putText(summary, "RGB", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 
                       1.5, (255, 255, 255), 2)
            cv2.putText(summary, "NDVI Heatmap", (target_w + 20, 40), cv2.FONT_HERSHEY_SIMPLEX, 
                       1.5, (255, 255, 255), 2)
            cv2.putText(summary, "NDWI Heatmap", (20, target_h + 40), cv2.FONT_HERSHEY_SIMPLEX, 
                       1.5, (255, 255, 255), 2)
            cv2.putText(summary, f"{farm_id} - {crop_type}", (target_w + 20, target_h + 40), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 2)
            
            if save:
                filename = f"summary_{farm_id}_{crop_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                filepath = os.path.join(self.output_dir, filename)
                cv2.imwrite(filepath, cv2.cvtColor(summary, cv2.COLOR_RGB2BGR))
                self.logger.info(f"Analysis summary saved: {filepath} (Level 0)")
            
            return summary
        except Exception as e:
            self.logger.error(f"Failed to create analysis summary: {e}")
            return None
