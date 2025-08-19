from flask import Flask, request, jsonify
from ndvi import calculate_ndvi
from odm import run_odm
import os

app = Flask(__name__)

@app.route('/api/ndvi', methods=['POST'])
def ndvi_endpoint():
    """Calculate NDVI from uploaded multispectral imagery."""
    if 'nir' not in request.files or 'red' not in request.files:
        return jsonify({'error': 'NIR and Red band images required'}), 400
    
    nir_file = request.files['nir']
    red_file = request.files['red']
    nir_path = os.path.join('uploads', nir_file.filename)
    red_path = os.path.join('uploads', red_file.filename)
    
    os.makedirs('uploads', exist_ok=True)
    nir_file.save(nir_path)
    red_file.save(red_path)
    
    try:
        ndvi_map = calculate_ndvi(nir_path, red_path)
        output_path = os.path.join('outputs', f'ndvi_{nir_file.filename}.tif')
        os.makedirs('outputs', exist_ok=True)
        ndvi_map.write(output_path)
        return jsonify({'ndvi_path': output_path, 'message': 'NDVI calculated successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/3d-model', methods=['POST'])
def odm_endpoint():
    """Generate 3D model using OpenDroneMap."""
    if 'images' not in request.files:
        return jsonify({'error': 'Image files required'}), 400
    
    images = request.files.getlist('images')
    image_dir = os.path.join('uploads', 'odm_input')
    os.makedirs(image_dir, exist_ok=True)
    
    for img in images:
        img.save(os.path.join(image_dir, img.filename))
    
    try:
        output_dir = run_odm(image_dir)
        return jsonify({'model_path': output_dir, 'message': '3D model generated successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)