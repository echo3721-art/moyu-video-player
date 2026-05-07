import tkinter as tk
from tkinter import ttk  # Imported for the sizing grip
from PIL import Image, ImageTk
import cv2

class HoverVideo:
    def __init__(self, video_path):
        self.cap = cv2.VideoCapture(video_path)

        if not self.cap.isOpened():
            print("❌ Cannot open video")
            return

        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.geometry("420x260+300+200")
        self.root.configure(bg="black")
        # Window stays on desktop (not on top of other apps)
        self.root.attributes("-topmost", False)
        # Prevent minimization (borderless window has no minimize button anyway)

        self.label = tk.Label(self.root, bg="black")
        self.label.pack(fill="both", expand=True)

        # --- NEW: Add a resize grip to the bottom-right corner ---
        self.grip = ttk.Sizegrip(self.root)
        self.grip.place(relx=1.0, rely=1.0, anchor="se")
        self.grip.bind("<B1-Motion>", self.resize_window)

        self.playing = False

        # Hover events
        self.root.bind("<Enter>", self.start)
        self.root.bind("<Leave>", self.stop)

        # --- FIX: Bind drag support to the label so it doesn't conflict with the resize grip ---
        self.label.bind("<Button-1>", self.start_move)
        self.label.bind("<B1-Motion>", self.do_move)

        self.offset_x = 0
        self.offset_y = 0

        self.update_frame()
        self.root.mainloop()

    def start(self, event=None):
        self.playing = True

    def stop(self, event=None):
        self.playing = False
        # FIX: Removed the frame reset here so the video pauses instead of restarting
        self.label.config(image="", bg="black")

    def update_frame(self):
        if self.playing:
            ret, frame = self.cap.read()

            if not ret:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = self.cap.read()

            if ret:
                # --- FIX: Dynamically resize based on current window size ---
                w = self.root.winfo_width()
                h = self.root.winfo_height()
                
                if w > 10 and h > 10:  # Prevent errors when window is too small
                    frame = cv2.resize(frame, (w, h))
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                    img = Image.fromarray(frame)
                    imgtk = ImageTk.PhotoImage(image=img)

                    self.label.imgtk = imgtk
                    self.label.config(image=imgtk)

        self.root.after(30, self.update_frame)

    def start_move(self, event):
        self.offset_x = event.x
        self.offset_y = event.y

    def do_move(self, event):
        x = self.root.winfo_pointerx() - self.offset_x
        y = self.root.winfo_pointery() - self.offset_y
        self.root.geometry(f"+{x}+{y}")

    # --- NEW: Method to handle the manual resizing of the borderless window ---
    def resize_window(self, event):
        # Calculate new dimensions based on mouse position relative to the top-left corner
        new_width = self.root.winfo_pointerx() - self.root.winfo_rootx()
        new_height = self.root.winfo_pointery() - self.root.winfo_rooty()
        
        # Enforce a minimum window size
        new_width = max(150, new_width)
        new_height = max(100, new_height)
        
        self.root.geometry(f"{new_width}x{new_height}")

# ===== Simple input GUI =====
def launch():
    path = entry.get().strip()
    if not path:
        return

    root.destroy()
    HoverVideo(path)

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Hover Video Player (Stable)")
    root.geometry("420x150")

    tk.Label(root, text="Enter MP4 path:").pack(pady=10)

    entry = tk.Entry(root, width=55)
    entry.pack(pady=5)

    tk.Button(root, text="Start", command=launch).pack(pady=10)

    root.mainloop()
