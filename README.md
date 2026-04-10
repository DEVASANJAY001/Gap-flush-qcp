# Gap and Flush Quality Inspection System

This system uses classical computer vision to measure panel gaps and flush differences on a car production line.

## Project Structure
- `main.py`: Entry point and main loop.
- `camera.py`: Threaded IP camera stream handler.
- `distance_estimator.py`: Real-time pixel scaling based on car distance.
- `detector.py`: Edge and feature detection using Canny/Hough.
- `gap_flush.py`: Geometric measurement and tolerance evaluation.
- `visualizer.py`: On-screen HUD and pass/fail overlays.
- `logger.py`: CSV logging of results.
- `config.py`: System constants and calibration parameters.

## Calibration Guide
To ensure accurate measurements in millimeters, the camera must be calibrated:

1. **Known Car Width**: Set `KNOWN_CAR_WIDTH_MM` in `config.py` to the actual width of the car or a reference part.
2. **Setup**: Place the car at a fixed, known distance from the camera (e.g., 2000mm).
3. **Capture**: Run the system and note the car's width in pixels (`W_px`) from the internal bounding box console output (you can add a print statement or use a tool like ImageJ on a snapshot).
4. **Calculate Focal Length**:
   `FOCAL_LENGTH_PX = (W_px * distance_mm) / KNOWN_CAR_WIDTH_MM`
5. **Update**: Put this value into `FOCAL_LENGTH_PX` in `config.py`.

## Running the System
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Configure your camera IP in `config.py`.
3. Start the inspector:
   ```bash
   python main.py
   ```

## Controls
- `q`: Quit the application.
- `s`: Save a high-resolution snapshot to the `snapshots/` folder.
