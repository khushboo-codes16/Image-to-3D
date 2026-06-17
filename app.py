from flask import Flask, render_template, request, jsonify, send_file
import os
import uuid
import base64
from PIL import Image
import numpy as np
import cv2
from werkzeug.utils import secure_filename
import json
import io
import time
import tempfile

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def generate_depth_map(image_path):
    """
    Generate a depth map from a 2D image using edge detection
    """
    try:
        # Read the image
        img = cv2.imread(image_path)
        if img is None:
            return None
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Edge detection using Canny
        edges = cv2.Canny(blurred, 50, 150)
        
        # Create depth map using distance transform
        depth = cv2.distanceTransform(~edges, cv2.DIST_L2, 5)
        
        # Normalize depth map
        depth = cv2.normalize(depth, None, 0, 255, cv2.NORM_MINMAX)
        depth = depth.astype(np.uint8)
        
        # Apply color map for better visualization
        depth_colored = cv2.applyColorMap(depth, cv2.COLORMAP_JET)
        
        # Save depth map
        depth_path = image_path.replace('.', '_depth.')
        cv2.imwrite(depth_path, depth_colored)
        
        return depth_path
    except Exception as e:
        print(f"Error generating depth map: {e}")
        return None

def generate_point_cloud(image_path, depth_path, output_path):
    """
    Generate a 3D point cloud from 2D image and depth map
    """
    try:
        # Read original image and depth map
        img = cv2.imread(image_path)
        depth = cv2.imread(depth_path, cv2.IMREAD_GRAYSCALE)
        
        if img is None or depth is None:
            return None
        
        h, w = depth.shape
        points = []
        colors = []
        
        # Sample points with a step size
        step = 4  # Adjust for quality vs performance
        
        # Create point cloud data with proper bounds checking
        for y in range(0, h, step):
            for x in range(0, w, step):
                depth_value = depth[y, x]
                if depth_value > 10:  # Threshold to remove background
                    try:
                        # Get color from original image with bounds checking
                        if y < img.shape[0] and x < img.shape[1]:
                            color = img[y, x]
                            
                            # Calculate 3D position
                            z = (depth_value / 255.0) * 3.0  # Normalize depth
                            x3d = (x / w - 0.5) * 2.0
                            y3d = (0.5 - y / h) * 2.0
                            
                            points.append([x3d, y3d, z])
                            colors.append([int(color[2]), int(color[1]), int(color[0])])
                    except IndexError:
                        continue
        
        # Create PLY file (still needed for visualization)
        with open(output_path, 'w') as f:
            f.write("ply\n")
            f.write("format ascii 1.0\n")
            f.write(f"element vertex {len(points)}\n")
            f.write("property float x\n")
            f.write("property float y\n")
            f.write("property float z\n")
            f.write("property uchar red\n")
            f.write("property uchar green\n")
            f.write("property uchar blue\n")
            f.write("end_header\n")
            
            for i, point in enumerate(points):
                r, g, b = colors[i]
                f.write(f"{point[0]} {point[1]} {point[2]} {r} {g} {b}\n")
        
        return output_path
    except Exception as e:
        print(f"Error generating point cloud: {e}")
        return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        if file and allowed_file(file.filename):
            # Generate unique filename
            filename = str(uuid.uuid4()) + '.' + file.filename.rsplit('.', 1)[1].lower()
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Generate depth map
            depth_path = generate_depth_map(filepath)
            if not depth_path:
                return jsonify({'error': 'Failed to generate depth map'}), 500
            
            # Generate point cloud
            cloud_filename = filename.rsplit('.', 1)[0] + '.ply'
            cloud_path = os.path.join(app.config['UPLOAD_FOLDER'], cloud_filename)
            point_cloud_path = generate_point_cloud(filepath, depth_path, cloud_path)
            
            if not point_cloud_path:
                return jsonify({'error': 'Failed to generate point cloud'}), 500
            
            return jsonify({
                'success': True,
                'original_image': f'/{filepath}',
                'depth_map': f'/{depth_path}',
                'point_cloud': f'/{cloud_path}',
                'filename': filename.rsplit('.', 1)[0],
                'message': 'Image uploaded successfully! Click Generate 3D Model to create 3D visualization.'
            })
        
        return jsonify({'error': 'Invalid file type'}), 400
    
    except Exception as e:
        print(f"Error in upload: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)