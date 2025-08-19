import rasterio
import numpy as np

def calculate_ndvi(nir_path, red_path):
    """Calculate NDVI from NIR and Red band images."""
    with rasterio.open(nir_path) as nir_ds:
        nir = nir_ds.read(1).astype(float)
        nir_profile = nir_ds.profile
    
    with rasterio.open(red_path) as red_ds:
        red = red_ds.read(1).astype(float)
    
    # NDVI = (NIR - Red) / (NIR + Red)
    np.seterr(divide='ignore', invalid='ignore')  # Handle division by zero
    ndvi = (nir - red) / (nir + red + 1e-6)
    ndvi = np.clip(ndvi, -1, 1)  # Normalize to [-1, 1]
    
    # Update profile for output
    profile = nir_profile.copy()
    profile.update(dtype=rasterio.float32, count=1)
    
    return rasterio.io.MemoryFile().open(**profile).write(ndvi.astype(np.float32), 1)