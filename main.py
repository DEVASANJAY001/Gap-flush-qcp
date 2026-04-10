import cv2
import logging
from config import *
from inspector import Inspector

# Configure Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    logging.info("Initializing Quality Inspection System...")
    inspector = Inspector()
    
    if not inspector.connect():
        logging.error("Exiting due to camera connection failure.")
        return

    print("-" * 50)
    print(f"SYSTEM STARTUP PHASE")
    print(f"Camera URL: {CAMERA_IP}")
    print(f"Resolution: {FRAME_WIDTH}x{FRAME_HEIGHT}")
    print(f"ROIs Loaded: {[r['name'] for r in ROI_BOXES]}")
    print(f"Log File: {LOG_FILE}")
    print("-" * 50)
    print("Press 'q' to quit, 's' to save a snapshot.")

    try:
        while True:
            display_frame, results = inspector.process_frame()
            if display_frame is None:
                continue
            
            scaled_display = cv2.resize(display_frame, None, fx=DISPLAY_SCALE, fy=DISPLAY_SCALE)
            cv2.imshow("Gap & Flush Inspector", scaled_display)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                fname = inspector.save_snapshot()
                if fname:
                    logging.info(f"Snapshot saved: {fname}")

    except KeyboardInterrupt:
        logging.info("Interrupted by user.")
    finally:
        inspector.release()
        cv2.destroyAllWindows()
        logging.info("System shutdown complete.")

if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()
