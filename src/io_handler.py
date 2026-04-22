import rasterio
import cv2
import os

class IOHandler:
    def __init__(self, logger):
        self.logger = logger

    def load_multispectral_band(self, path):
        """Level 0: Info on load, Level 1: Debug on metadata."""
        try:
            if not os.path.exists(path):
                raise FileNotFoundError(f"Band file not found: {path}")
            
            with rasterio.open(path) as src:
                data = src.read(1)
                self.logger.debug(f"Loaded {path} | Shape: {data.shape} | Dtype: {data.dtype} (Level 1)")
                return data
        except Exception as e:
            self.logger.error(f"Failed to load multispectral band {path}: {e}")
            raise

    def load_rgb(self, path):
        try:
            img = cv2.imread(path)
            if img is None:
                raise ValueError(f"Could not decode image at {path}")
            
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            self.logger.info(f"Successfully loaded RGB image: {os.path.basename(path)} (Level 0)")
            return img_rgb
        except Exception as e:
            self.logger.error(f"Error loading RGB file: {e}")
            raise