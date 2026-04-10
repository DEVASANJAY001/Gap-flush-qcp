import math
from datetime import datetime
from config import GAP_TOLERANCE_MM, FLUSH_TOLERANCE_MM

class GapFlushMeasurer:
    """
    Computes real-world Gap and Flush measurements in mm from pixel edge lines.
    """
    
    def measure_gap(self, edge1, edge2, px_per_mm):
        """
        Calculates the distance between two parallel lines.
        
        :param edge1: [x1, y1, x2, y2]
        :param edge2: [x1, y1, x2, y2]
        :param px_per_mm: Scale factor.
        """
        if edge1 is None or edge2 is None:
            return 0.0
            
        # Simplification: Difference in X for vertical gaps
        center1_x = (edge1[0] + edge1[2]) / 2
        center2_x = (edge2[0] + edge2[2]) / 2
        
        gap_px = abs(center2_x - center1_x)
        return gap_px / px_per_mm

    def measure_flush(self, edge1, edge2, px_per_mm):
        """
        Calculates flush (step height) difference between panels. 
        In classical CV, this often involves looking at displacement or shadow intensity.
        For simplicity, we use the vertical displacement between centroid Y values.
        """
        if edge1 is None or edge2 is None:
            return 0.0
            
        center1_y = (edge1[1] + edge1[3]) / 2
        center2_y = (edge2[1] + edge2[3]) / 2
        
        flush_px = abs(center2_y - center1_y)
        return flush_px / px_per_mm

    def evaluate(self, gap_mm, flush_mm, target_gap=None):
        """
        Determines Pass/Fail based on configured tolerances.
        If target_gap is provided, it uses a +/- 1.0mm tolerance around it.
        """
        if target_gap is not None:
            # Use specific target tolerance if provided (e.g. 5.5mm +/- 0.5mm)
            gap_pass = abs(gap_mm - target_gap) <= 0.75 
        else:
            gap_pass = GAP_TOLERANCE_MM[0] <= gap_mm <= GAP_TOLERANCE_MM[1]
            
        flush_pass = flush_mm <= FLUSH_TOLERANCE_MM
        
        overall_pass = gap_pass and flush_pass
        
        return {
            "gap_mm": round(gap_mm, 2),
            "flush_mm": round(flush_mm, 2),
            "gap_pass": gap_pass,
            "flush_pass": flush_pass,
            "overall_pass": overall_pass,
            "timestamp": datetime.now().isoformat()
        }
