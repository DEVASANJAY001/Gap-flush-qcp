import csv
import os
import logging
from config import LOG_FILE

class ResultLogger:
    """
    Persists measurement results into a CSV file for quality tracking.
    """
    def __init__(self):
        self.filename = LOG_FILE
        self._initialize_csv()

    def _initialize_csv(self):
        """Creates headers if file doesn't exist."""
        if not os.path.exists(self.filename):
            with open(self.filename, mode='w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    "timestamp", "distance_mm", "gap_mm", 
                    "gap_pass", "flush_mm", "flush_pass", "overall_pass"
                ])
            logging.info(f"Initialized log file: {self.filename}")

    def log(self, result_dict, distance_mm):
        """Appends one record to CSV."""
        try:
            with open(self.filename, mode='a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    result_dict['timestamp'],
                    round(distance_mm, 1),
                    result_dict['gap_mm'],
                    result_dict['gap_pass'],
                    result_dict['flush_mm'],
                    result_dict['flush_pass'],
                    result_dict['overall_pass']
                ])
        except Exception as e:
            logging.error(f"Failed to log results to CSV: {e}")

    def close(self):
        """Closes any open resources (if needed)."""
        pass
