# Virtual Paint App

A Python application that allows you to draw in the air using your index finger through webcam-based hand tracking.

## Features

- **Real-time Hand Tracking**: Uses MediaPipe's Hands module to detect and track your hand
- **Air Drawing**: Draw lines in the air using your index finger tip (landmark 8)
- **Color Palette**: Switch between 6 colors (Red, Green, Blue, Yellow, Magenta, White/Eraser)
- **Clear Canvas**: Hover over the "Clear All" button for 1 second to clear the drawing
- **Smooth Integration**: Drawing merges seamlessly with the webcam feed using cv2.addWeighted
- **Interactive UI**: Hover over color boxes to change drawing color

## Requirements

- Python 3.12
- mediapipe
- opencv-python
- numpy

## Installation

1. Clone or download this project
2. Install the required packages:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the application:
```bash
python virtual_paint_app.py
```

2. **Controls:**
   - Use your **index finger** to draw in the air
   - **Hover** your index finger over color boxes to change colors
   - **Hover** over the "Clear All" button for 1 second to clear the canvas
   - Press **'Q'** to quit the application

## How It Works

1. **Hand Detection**: The app uses MediaPipe's Hands module to detect your hand in real-time
2. **Finger Tracking**: It tracks the index finger tip (landmark 8) to use as a paintbrush
3. **Color Selection**: When you hover your finger over a color box, it changes the drawing color
4. **Drawing**: Lines are drawn on a transparent canvas that overlays the webcam feed using cv2.addWeighted
5. **Canvas Management**: The "Clear All" button clears the drawing canvas when hovered

## Tips

- Make sure you have good lighting for better hand detection
- Keep your hand visible to the camera
- The white color acts as an eraser
- The app works best with a stable background

## Troubleshooting

- If hand detection is poor, try adjusting the lighting
- Make sure your webcam is working and accessible
- Check that all required packages are installed correctly

