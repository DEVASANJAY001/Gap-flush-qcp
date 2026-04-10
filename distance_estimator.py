from config import KNOWN_CAR_WIDTH_MM, FOCAL_LENGTH_PX

class DistanceEstimator:
    """
    Estimates the real-world distance between the camera and the car
    using the thin-lens formula and pinhole camera model.
    """
    
    def estimate(self, car_width_px: float) -> float:
        """
        Calculates distance in mm based on apparent width in pixels.
        
        Math: distance = (Actual_Width * Focal_Length) / Pixel_Width
        
        :param car_width_px: The width of the car (or reference object) in the image frame.
        :return: Estimated distance in mm.
        """
        if car_width_px <= 0:
            return 0.0
            
        # Thin-lens distance estimation
        distance_mm = (KNOWN_CAR_WIDTH_MM * FOCAL_LENGTH_PX) / car_width_px
        return distance_mm

    def pixels_per_mm(self, distance_mm: float) -> float:
        """
        Calculates the scaling factor (how many pixels represent 1mm) 
        at a specific distance.
        
        Math: Scale = Focal_Length / Distance
        
        :param distance_mm: Current estimated distance.
        :return: pixels/mm ratio.
        """
        if distance_mm <= 0:
            return 1.0
            
        return FOCAL_LENGTH_PX / distance_mm

"""
CALIBRATION PROCEDURE:
----------------------
1. Place a reference object of known width (KNOWN_CAR_WIDTH_MM) at a known distance (e.g., 2000mm).
2. Measure its width in pixels (W_px) in the captured image.
3. Compute FOCAL_LENGTH_PX = (W_px * distance_mm) / KNOWN_CAR_WIDTH_MM.
4. Update config.py with this calculated value.
"""
