import cv2
import threading
import time
import logging

class IPCamera:
    """
    Handles IP camera stream connection with threading to ensure low latency.
    Decouples frame capture from processing.
    """
    def __init__(self, url):
        self.url = url
        self.capture = None
        self.frame = None
        self.stopped = False
        self.lock = threading.Lock()
        
    def connect(self):
        """Initial connection attempt."""
        logging.info(f"Connecting to IP camera: {self.url}")
        self.capture = cv2.VideoCapture(self.url)
        if not self.capture.isOpened():
            logging.error("Failed to open video stream.")
            return False
        
        # Start reading frames in a separate thread
        threading.Thread(target=self._update, daemon=True).start()
        return True

    def _update(self):
        """Threaded loop to keep the latest frame updated."""
        while not self.stopped:
            if not self.capture.isOpened():
                logging.warning("Stream disconnected. Attempting to reconnect...")
                self._reconnect()
                continue
            
            ret, frame = self.capture.read()
            if ret:
                with self.lock:
                    self.frame = frame
            else:
                logging.warning("Failed to read frame. Retrying...")
                time.sleep(0.5)

    def _reconnect(self):
        """Internal retry loop if capture is lost."""
        self.capture.release()
        while not self.stopped:
            logging.info("Reconnecting...")
            self.capture = cv2.VideoCapture(self.url)
            if self.capture.isOpened():
                logging.info("Reconnected successfully.")
                break
            time.sleep(2.0)

    def get_frame(self):
        """Returns the latest frame."""
        with self.lock:
            return self.frame.copy() if self.frame is not None else None

    def release(self):
        """Stop the thread and release resources."""
        self.stopped = True
        if self.capture:
            self.capture.release()
        logging.info("Camera resources released.")
