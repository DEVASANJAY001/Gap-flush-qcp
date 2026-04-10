import cv2
import time
import os
import logging
from config import *
from camera import IPCamera
from preprocessor import Preprocessor
from detector import Detector
from distance_estimator import DistanceEstimator
from gap_flush import GapFlushMeasurer
from visualizer import Visualizer
from logger import ResultLogger

class Inspector:
    def __init__(self):
        self.camera = IPCamera(CAMERA_IP)
        self.preprocessor = Preprocessor()
        self.detector = Detector()
        self.estimator = DistanceEstimator()
        self.measurer = GapFlushMeasurer()
        self.visualizer = Visualizer()
        self.logger = ResultLogger()
        
        self.state = {
            "distance_mm": None,
            "rois": {} 
        }
        self.last_results = None
        
        if not os.path.exists(SNAPSHOT_DIR):
            os.makedirs(SNAPSHOT_DIR)

    def connect(self):
        return self.camera.connect()

    def process_frame(self):
        raw_frame = self.camera.get_frame()
        if raw_frame is None:
            return None, None
        
        processed_gray = self.preprocessor.process(raw_frame)
        display_frame = cv2.resize(raw_frame.copy(), (FRAME_WIDTH, FRAME_HEIGHT))
        
        car_bbox = self.detector.detect_car(processed_gray)
        results = None
        
        if car_bbox is None:
            cv2.putText(display_frame, "WAITING FOR CAR...", (50, 400), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
        else:
            x, y, w, h = car_bbox
            raw_distance = self.estimator.estimate(w)
            
            if self.state["distance_mm"] is None:
                self.state["distance_mm"] = raw_distance
            else:
                self.state["distance_mm"] = (SMOOTHING_ALPHA * raw_distance + 
                                       (1 - SMOOTHING_ALPHA) * self.state["distance_mm"])
            
            distance_mm = self.state["distance_mm"]
            px_per_mm = self.estimator.pixels_per_mm(distance_mm)
            
            overall_results = []
            for roi_config in ROI_BOXES:
                roi_gray, ox, oy = self.preprocessor.extract_roi(processed_gray, roi_config)
                lines = self.detector.detect_panel_edges(roi_gray)
                gap_edges = self.detector.find_gap_edges(lines)
                
                if gap_edges:
                    edge1, edge2 = gap_edges
                    raw_gap = self.measurer.measure_gap(edge1, edge2, px_per_mm)
                    raw_flush = self.measurer.measure_flush(edge1, edge2, px_per_mm)
                    
                    roi_name = roi_config["name"]
                    if roi_name not in self.state["rois"]:
                        self.state["rois"][roi_name] = {"gap": raw_gap, "flush": raw_flush}
                    else:
                        self.state["rois"][roi_name]["gap"] = (SMOOTHING_ALPHA * raw_gap + 
                                                         (1 - SMOOTHING_ALPHA) * self.state["rois"][roi_name]["gap"])
                        self.state["rois"][roi_name]["flush"] = (SMOOTHING_ALPHA * raw_flush + 
                                                           (1 - SMOOTHING_ALPHA) * self.state["rois"][roi_name]["flush"])
                    
                    gap_mm = self.state["rois"][roi_name]["gap"]
                    flush_mm = self.state["rois"][roi_name]["flush"]
                    
                    target = roi_config.get("target_gap")
                    res = self.measurer.evaluate(gap_mm, flush_mm, target_gap=target)
                    res["roi_name"] = roi_name
                    overall_results.append(res)
                    
                    self.visualizer.draw_edges(display_frame, [edge1, edge2], (ox, oy))
                    self.visualizer.draw_measurements(display_frame, res, distance_mm)
                
            if overall_results:
                results = {
                    "distance_mm": distance_mm,
                    "items": overall_results
                }
                self.last_results = results
                last_res = overall_results[-1]
                self.logger.log(last_res, distance_mm)
            
            self.visualizer.draw_car_box(display_frame, car_bbox)
            self.visualizer.draw_roi_boxes(display_frame, ROI_BOXES)

        return display_frame, results

    def save_snapshot(self):
        raw_frame = self.camera.get_frame()
        if raw_frame is not None:
            ts = int(time.time())
            fname = os.path.join(SNAPSHOT_DIR, f"cap_{ts}.jpg")
            cv2.imwrite(fname, raw_frame)
            return fname
        return None

    def release(self):
        self.camera.release()
        self.logger.close()
