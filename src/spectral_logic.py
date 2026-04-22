import numpy as np

class SpectralAnalyzer:
    def __init__(self, logger):
        self.logger = logger

    def normalize_band(self, band):
        """Convert 16-bit integer to 0.0-1.0 float."""
        # DJI Mavic 3M usually outputs 16-bit (0-65535)
        return band.astype(float) / 65535.0

    def calculate_ndvi(self, nir, red):
        try:
            self.logger.debug("Normalizing bands for NDVI (Level 1)")
            n_nir = self.normalize_band(nir)
            n_red = self.normalize_band(red)
            
            ndvi = (n_nir - n_red) / (n_nir + n_red + 1e-5)
            # Clip to ensure valid range
            return np.clip(ndvi, -1.0, 1.0)
        except Exception as e:
            self.logger.error(f"NDVI Calculation Failed: {e}")
            raise

    def calculate_ndwi(self, green, nir):
        try:
            self.logger.debug("Normalizing bands for NDWI (Level 1)")
            n_green = self.normalize_band(green)
            n_nir = self.normalize_band(nir)
            
            ndwi = (n_green - n_nir) / (n_green + n_nir + 1e-5)
            return np.clip(ndwi, -1.0, 1.0)
        except Exception as e:
            self.logger.error(f"NDWI Calculation Failed: {e}")
            raise