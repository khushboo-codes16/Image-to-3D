# 🖼️ Image-to-3D Generation Pipeline

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.3.2-red.svg)](https://flask.palletsprojects.com)
[![Three.js](https://img.shields.io/badge/Three.js-r128-green.svg)](https://threejs.org)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.8.0-orange.svg)](https://opencv.org)

## Overview

A complete Image-to-3D Generation Pipeline that transforms 2D images into interactive 3D point clouds using depth mapping techniques. Built with Flask backend and Three.js frontend.

## ✨ Features

- **Image Upload**: Drag-and-drop interface supporting PNG, JPG, JPEG, GIF, BMP
- **Depth Map Generation**: Real-time depth mapping using OpenCV edge detection
- **3D Point Cloud**: Interactive 3D visualization with original colors preserved
- **GLB Export**: Download generated 3D model as standard GLB file
- **Interactive Controls**: OrbitControls for rotation, panning, and zooming
- **Professional UI**: Clean dark theme with glassmorphism effects
- **Error Handling**: Comprehensive validation and user feedback

## 🛠️ Tech Stack

- **Backend**: Flask (Python 3.8+)
- **Image Processing**: OpenCV, PIL, NumPy
- **3D Visualization**: Three.js with GLTFExporter
- **Frontend**: HTML5, CSS3, Vanilla JavaScript

## 📂 Project Structure
image-to-3D/
├── app.py # Flask application
├── requirements.txt # Python dependencies
├── static/
│ ├── style.css # UI styling
│ └── uploads/ # Uploaded files
├── templates/
│ └── index.html # Main interface
└── README.md # Documentation

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Steps

1. **Clone the repository:**
```bash
git clone https://github.com/khushboo-codes16/Image-to-3D.git
cd image-to-3D
