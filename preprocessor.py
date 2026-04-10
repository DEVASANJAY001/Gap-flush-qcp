import cv2
import numpy as np
from config import FRAME_WIDTH, FRAME_HEIGHT

class Preprocessor:
    """
    Standardizes image quality and extracts Regions of Interest (ROI).
    """
    def __init__(self):
        # Create CLAHE object for contrast enhancement
        self.clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

    def process(self, frame):
        """
        Applies resizing, grayscale conversion, Gaussian blur, and CLAHE.
        """
        if frame is None:
            return None
            
        # Resize to fixed resolution
        frame = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))
        
        # Convert to Grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply CLAHE to improve contrast in panel gaps
        gray = self.clahe.apply(gray)
        
        # Gaussian Blur to remove noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        return blurred

    def extract_roi(self, frame, roi_dict):
        """
        Crops a named ROI from the frame.
        
        :param frame: The preprocessed grayscale frame.
        :param roi_dict: Dict with {'x', 'y', 'w', 'h'}.
        :return: (roi_image, offset_x, offset_y)
        """
        x, y, w, h = roi_dict['x'], roi_dict['y'], roi_dict['w'], roi_dict['h']
        roi_img = frame[y:y+h, x:x+w]
        return roi_img, x, y
