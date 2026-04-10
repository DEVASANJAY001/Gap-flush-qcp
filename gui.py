import tkinter as tk
import customtkinter as ctk
import cv2
from PIL import Image, ImageTk
import threading
import time
import os
from inspector import Inspector
from config import *

# Appearance Settings
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("GAP Inspector Pro v1.0")
        self.geometry("1400x850")
        
        # Initialize Inspector
        print("Initializing Inspector...")
        self.inspector = Inspector()
        self.inspector.connect()
        
        # UI State
        self.running = True
        self.last_frame = None
        self.roi_labels = {} # {id: {"gap": label, "flush": label, "status": label}}

        self.setup_ui()
        
        # Start processing thread
        self.thread = threading.Thread(target=self.process_loop, daemon=True)
        self.thread.start()
        
        # Start GUI update loop
        self.update_gui()

    def setup_ui(self):
        # Grid layout (1x2)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar ---
        self.sidebar = ctk.CTkFrame(self, width=350, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.sidebar.grid_rowconfigure(4, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar, text="GAP INSPECTOR", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        self.status_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.status_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        self.dist_label = ctk.CTkLabel(self.status_frame, text="DISTANCE: --- mm", font=ctk.CTkFont(family="Courier", size=16))
        self.dist_label.grid(row=0, column=0, sticky="w")

        # ROI Metrics Container
        self.metrics_container = ctk.CTkScrollableFrame(self.sidebar, label_text="INSPECTION POINTS")
        self.metrics_container.grid(row=2, column=0, padx=20, pady=10, sticky="nsew")
        
        for i, roi in enumerate(ROI_BOXES):
            frame = ctk.CTkFrame(self.metrics_container)
            frame.pack(fill="x", padx=10, pady=5)
            
            name_lbl = ctk.CTkLabel(frame, text=roi["name"].upper(), font=ctk.CTkFont(size=12, weight="bold"))
            name_lbl.pack(pady=2)
            
            metrics_sub = ctk.CTkFrame(frame, fg_color="transparent")
            metrics_sub.pack(fill="x", padx=5)
            
            gap_lbl = ctk.CTkLabel(metrics_sub, text="GAP: --", font=ctk.CTkFont(family="Courier", size=14))
            gap_lbl.pack(side="left", expand=True)
            
            flush_lbl = ctk.CTkLabel(metrics_sub, text="FLUSH: --", font=ctk.CTkFont(family="Courier", size=14))
            flush_lbl.pack(side="left", expand=True)
            
            status_lbl = ctk.CTkLabel(frame, text="WAITING", fg_color="gray", corner_radius=4)
            status_lbl.pack(fill="x", padx=20, pady=(0, 5))
            
            self.roi_labels[roi["name"]] = {
                "gap": gap_lbl,
                "flush": flush_lbl,
                "status": status_lbl
            }

        # Controls
        self.snap_btn = ctk.CTkButton(self.sidebar, text="SAVE SNAPSHOT", command=self.on_snapshot)
        self.snap_btn.grid(row=3, column=0, padx=20, pady=10)

        # --- Main Content ---
        self.main_content = ctk.CTkFrame(self)
        self.main_content.grid(row=0, column=1, sticky="nsew", padx=(0, 20), pady=20)
        self.main_content.grid_rowconfigure(0, weight=1)
        self.main_content.grid_columnconfigure(0, weight=1)

        self.stream_label = ctk.CTkLabel(self.main_content, text="")
        self.stream_label.grid(row=0, column=0, sticky="nsew")

    def on_snapshot(self):
        fname = self.inspector.save_snapshot()
        if fname:
            print(f"Snapshot saved: {fname}")

    def process_loop(self):
        while self.running:
            frame, results = self.inspector.process_frame()
            if frame is not None:
                self.last_frame = frame
                self.last_results = results
            time.sleep(0.01)

    def update_gui(self):
        if self.last_frame is not None:
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(self.last_frame, cv2.COLOR_BGR2RGB)
            
            # Resize to fit frame while maintaining aspect ratio
            h, w = rgb_frame.shape[:2]
            target_w = self.main_content.winfo_width()
            target_h = self.main_content.winfo_height()
            
            if target_w > 10 and target_h > 10:
                scale = min(target_w/w, target_h/h)
                new_w, new_h = int(w*scale), int(h*scale)
                rgb_frame = cv2.resize(rgb_frame, (new_w, new_h))
            
            img = Image.fromarray(rgb_frame)
            imgtk = ImageTk.PhotoImage(image=img)
            self.stream_label.imgtk = imgtk
            self.stream_label.configure(image=imgtk)

            # Update Telemetry
            if hasattr(self, 'last_results') and self.last_results:
                self.dist_label.configure(text=f"DISTANCE: {self.last_results['distance_mm']:.0f} mm")
                
                for item in self.last_results["items"]:
                    name = item["roi_name"]
                    if name in self.roi_labels:
                        lbls = self.roi_labels[name]
                        
                        status_str = "PASS" if item.get('overall_pass', False) else "FAIL"
                        
                        lbls["gap"].configure(text=f"GAP: {item['gap_mm']:.2f}", 
                                             text_color="white" if status_str == 'PASS' else "#ff4d4d")
                        lbls["flush"].configure(text=f"FLUSH: {item['flush_mm']:.2f}",
                                               text_color="white" if status_str == 'PASS' else "#ff4d4d")
                        lbls["status"].configure(text=status_str, 
                                                fg_color="#00ff9d" if status_str == 'PASS' else "#ff4d4d",
                                                text_color="black")

        self.after(33, self.update_gui) # ~30 FPS

    def on_closing(self):
        self.running = False
        self.inspector.release()
        self.destroy()

if __name__ == "__main__":
    app = App()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
