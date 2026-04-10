import cv2
import numpy as np
from config import CAR_DETECTION_AREA_THRESHOLD

class Detector:
    """
    Detects the Presence of a car and performs edge detection for gap/flush.
    Uses classical computer vision techniques (Contours, Canny, Hough).
    """
    
    def detect_car(self, frame):
        """
        Finds the largest contour in the frame that exceeds the car threshold.
        Returns the bounding box (x, y, w, h) or None.
        """
        # Simple thresholding/contour approach
        # Note: In a production environment, background subtraction might be used.
        _, thresh = cv2.threshold(frame, 127, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None
            
        # Get the largest contour
        largest_contour = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(largest_contour)
        
        if area > CAR_DETECTION_AREA_THRESHOLD:
            x, y, w, h = cv2.boundingRect(largest_contour)
            return (x, y, w, h)
            
        return None

    def detect_panel_edges(self, roi_frame):
        """
        Uses Canny and Probabilistic Hough Transform to find lines in the ROI.
        """
        # Edge Detection
        edges = cv2.Canny(roi_frame, 50, 150)
        
        # Hough Line Transform
        # rho=1, theta=pi/180, threshold=50, minLineLength=50, maxLineGap=10
        lines = cv2.HoughLinesP(edges, 1, np.pi / 180, 50, minLineLength=50, maxLineGap=10)
        
        return lines

    def find_gap_edges(self, lines, orientation='vertical'):
        """
        Identifies two nearly parallel lines representing the gap.
        
        :param lines: List of Hough lines [x1, y1, x2, y2].
        :param orientation: 'vertical' or 'horizontal' based on gap direction.
        :return: (line1, line2) or None.
        """
        if lines is None:
            return None
            
        filtered_lines = []
        for line in lines:
            x1, y1, x2, y2 = line[0]
            # Filter lines by orientation
            if orientation == 'vertical':
                if abs(x2 - x1) < abs(y2 - y1) * 0.5: # Mostly vertical
                    filtered_lines.append(line[0])
            else:
                if abs(y2 - y1) < abs(x2 - x1) * 0.5: # Mostly horizontal
                    filtered_lines.append(line[0])
        
        if len(filtered_lines) < 2:
            return None
            
        # For simplicity, pick the two lines closest to the center of the ROI
        # Or two lines with a specific distance between them.
        # This logic should be refined based on the specific industrial setup.
        filtered_lines.sort(key=lambda l: l[0]) # Sort by X to find horizontal gap
        
        # Return two lines with the largest separation that are within a reasonable range
        # This is a heuristic that may need object-specific tuning.
        return filtered_lines[0], filtered_lines[-1]
