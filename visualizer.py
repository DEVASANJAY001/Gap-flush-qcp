import cv2
import numpy as np

class Visualizer:
    """
    Handles HUD rendering and visual feedback on the frame.
    """
    
    def draw_roi_boxes(self, frame, roi_list):
        for roi in roi_list:
            x, y, w, h = roi['x'], roi['y'], roi['w'], roi['h']
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 255, 0), 2)
            cv2.putText(frame, roi['name'], (x, y - 5), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)

    def draw_car_box(self, frame, bbox):
        if bbox:
            x, y, w, h = bbox
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 255), 2)
            cv2.putText(frame, "CAR DETECTED", (x, y - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

    def draw_edges(self, frame, lines, ROI_offset, color=(0, 0, 255)):
        if lines is not None:
            ox, oy = ROI_offset
            for line in lines:
                x1, y1, x2, y2 = line
                cv2.line(frame, (x1 + ox, y1 + oy), (x2 + ox, y2 + oy), color, 2)

    def draw_measurements(self, frame, result, distance_mm):
        """
        Renders the inspection results HUD.
        """
        # Overall Status Bar
        status_color = (0, 255, 0) if result['overall_pass'] else (0, 0, 255)
        status_text = "PASS" if result['overall_pass'] else "FAIL"
        
        # Transparent overlay for text background
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (FRAME_WIDTH, 60), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        # Top HUD row
        cv2.putText(frame, f"INSPECTION: {status_text}", (20, 40), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, status_color, 3)
        cv2.putText(frame, f"Distance: {int(distance_mm)}mm", (FRAME_WIDTH - 300, 40), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        # Measurements HUD
        gap_col = (0, 255, 0) if result['gap_pass'] else (0, 0, 255)
        flush_col = (0, 255, 0) if result['flush_pass'] else (0, 0, 255)
        
        # Right info panel
        cv2.rectangle(frame, (FRAME_WIDTH - 250, 80), (FRAME_WIDTH - 10, 200), (0, 0, 0), -1)
        cv2.putText(frame, f"GAP: {result['gap_mm']} mm", (FRAME_WIDTH - 240, 120), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, gap_col, 2)
        cv2.putText(frame, f"FLUSH: {result['flush_mm']} mm", (FRAME_WIDTH - 240, 160), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, flush_col, 2)

# Global constant for HUD width (referencing config if needed, but keeping it local for utility)
FRAME_WIDTH = 1280 
