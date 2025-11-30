import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageGrab
import win32clipboard
from io import BytesIO
import os
import windnd

class RegionPatcherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Region Patcher")
        self.root.geometry("1200x800")

        # Variables
        self.image_path = None
        self.original_image = None  # The full resolution loaded image
        self.overlay_image = None   # The pasted image (full resolution)
        
        # Display cache
        self.tk_image = None
        self.tk_overlay = None
        
        # State
        self.zoom_level = 1.0
        self.pan_offset_x = 0
        self.pan_offset_y = 0
        
        self.selection_x = 0
        self.selection_y = 0
        self.selection_width = tk.IntVar(value=512)
        self.selection_height = tk.IntVar(value=512)
        
        # Dragging state
        self.is_dragging_selection = False
        self.drag_start_x = 0
        self.drag_start_y = 0
        
        self.is_panning = False
        self.pan_start_x = 0
        self.pan_start_y = 0
        
        # Toggles
        self.show_overlay = tk.BooleanVar(value=True)
        self.show_selection = tk.BooleanVar(value=True)
        
        # Save Settings
        self.save_quality = tk.IntVar(value=90)

        # UI Layout
        self.setup_ui()
        
        # Drag and Drop Hook
        self.hook_drag_drop()

    def hook_drag_drop(self):
        try:
            windnd.hook_dropfiles(self.root, func=self.on_drop)
        except Exception as e:
            print(f"Drag and drop init failed: {e}")

    def on_drop(self, filenames):
        if filenames:
            # windnd returns bytes on some versions/systems, decode if needed
            file_path = filenames[0]
            if isinstance(file_path, bytes):
                file_path = file_path.decode('mbcs') # Windows encoding
            
            self.load_image_from_path(file_path)

    def setup_ui(self):
        # Sidebar
        self.sidebar = tk.Frame(self.root, width=250, bg="#f0f0f0", padx=10, pady=10)
        self.sidebar.pack(side=tk.RIGHT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        # --- Controls ---
        tk.Label(self.sidebar, text="Controls", font=("Arial", 14, "bold"), bg="#f0f0f0").pack(pady=(0, 10))

        file_frame = tk.Frame(self.sidebar, bg="#f0f0f0")
        file_frame.pack(pady=5)
        tk.Button(file_frame, text="Open Image", command=self.load_image, height=2, width=10).grid(row=0, column=0, padx=2)
        tk.Button(file_frame, text="Close Image", command=self.close_image, height=2, width=10).grid(row=0, column=1, padx=2)
        
        # Zoom Controls
        tk.Label(self.sidebar, text="Zoom:", bg="#f0f0f0", font=("Arial", 10, "bold")).pack(pady=(15, 5))
        
        zoom_btn_frame = tk.Frame(self.sidebar, bg="#f0f0f0")
        zoom_btn_frame.pack()
        tk.Button(zoom_btn_frame, text="25%", command=lambda: self.set_zoom(0.25), width=5).grid(row=0, column=0, padx=2)
        tk.Button(zoom_btn_frame, text="50%", command=lambda: self.set_zoom(0.50), width=5).grid(row=0, column=1, padx=2)
        tk.Button(zoom_btn_frame, text="100%", command=lambda: self.set_zoom(1.0), width=5).grid(row=0, column=2, padx=2)
        
        self.zoom_slider = tk.Scale(self.sidebar, from_=10, to=400, orient=tk.HORIZONTAL, command=self.on_zoom_slide, bg="#f0f0f0")
        self.zoom_slider.set(100)
        self.zoom_slider.pack(fill=tk.X, pady=5)

        # Selection Size
        tk.Label(self.sidebar, text="Selection Size:", bg="#f0f0f0", font=("Arial", 10, "bold")).pack(pady=(15, 5))
        
        size_frame = tk.Frame(self.sidebar, bg="#f0f0f0")
        size_frame.pack()
        
        tk.Label(size_frame, text="W:", bg="#f0f0f0").grid(row=0, column=0)
        tk.Entry(size_frame, textvariable=self.selection_width, width=6).grid(row=0, column=1, padx=5)
        
        tk.Label(size_frame, text="H:", bg="#f0f0f0").grid(row=0, column=2)
        tk.Entry(size_frame, textvariable=self.selection_height, width=6).grid(row=0, column=3, padx=5)
        
        # Presets
        preset_frame = tk.Frame(self.sidebar, bg="#f0f0f0")
        preset_frame.pack(pady=5)
        tk.Button(preset_frame, text="512", command=lambda: self.set_selection_size(512, 512), width=6).grid(row=0, column=0, padx=2)
        tk.Button(preset_frame, text="768", command=lambda: self.set_selection_size(768, 768), width=6).grid(row=0, column=1, padx=2)
        tk.Button(preset_frame, text="1024", command=lambda: self.set_selection_size(1024, 1024), width=6).grid(row=0, column=2, padx=2)
        
        tk.Button(self.sidebar, text="Update Size", command=self.update_selection_box, width=20).pack(pady=5)

        # Actions
        tk.Label(self.sidebar, text="Actions:", bg="#f0f0f0", font=("Arial", 10, "bold")).pack(pady=(20, 5))
        
        copy_frame = tk.Frame(self.sidebar, bg="#f0f0f0")
        copy_frame.pack(pady=5)
        tk.Button(copy_frame, text="Copy Region", command=self.copy_region, height=2, width=10, bg="#e1f5fe").grid(row=0, column=0, padx=2)
        tk.Button(copy_frame, text="Copy Full", command=self.copy_full_image, height=2, width=10, bg="#b3e5fc").grid(row=0, column=1, padx=2)
        
        paste_frame = tk.Frame(self.sidebar, bg="#f0f0f0")
        paste_frame.pack(pady=5)
        tk.Button(paste_frame, text="Paste Region", command=self.paste_region, height=2, width=14, bg="#e8f5e9").grid(row=0, column=0, padx=2)
        tk.Button(paste_frame, text="OK", command=self.commit_paste, height=2, width=4, bg="#c8e6c9").grid(row=0, column=1, padx=2)

        # Save
        tk.Label(self.sidebar, text="Save Options:", bg="#f0f0f0", font=("Arial", 10, "bold")).pack(pady=(20, 5))
        tk.Label(self.sidebar, text="Quality (JPG/WEBP):", bg="#f0f0f0").pack()
        tk.Scale(self.sidebar, from_=1, to=100, orient=tk.HORIZONTAL, variable=self.save_quality, bg="#f0f0f0").pack(fill=tk.X, padx=10)
        
        save_btn_frame = tk.Frame(self.sidebar, bg="#f0f0f0")
        save_btn_frame.pack(pady=5)
        tk.Button(save_btn_frame, text="Save As...", command=self.save_image, height=2, width=10, bg="#fff9c4").grid(row=0, column=0, padx=2)
        tk.Button(save_btn_frame, text="Quick Save", command=self.quick_save, height=2, width=10, bg="#ffcc80").grid(row=0, column=1, padx=2)

        # Toggles
        tk.Label(self.sidebar, text="View Options:", bg="#f0f0f0", font=("Arial", 10, "bold")).pack(pady=(20, 5))
        tk.Checkbutton(self.sidebar, text="Show Overlay", variable=self.show_overlay, command=self.redraw_canvas, bg="#f0f0f0").pack(anchor="w")
        tk.Checkbutton(self.sidebar, text="Show Selection Box", variable=self.show_selection, command=self.redraw_canvas, bg="#f0f0f0").pack(anchor="w")
        
        # Status Label
        self.status_label = tk.Label(self.sidebar, text="", bg="#f0f0f0", fg="green", font=("Arial", 9))
        self.status_label.pack(side=tk.BOTTOM, pady=10)

        # Main Canvas Area
        self.canvas_frame = tk.Frame(self.root, bg="#333")
        self.canvas_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(self.canvas_frame, bg="#333", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Bindings
        self.canvas.bind("<ButtonPress-1>", self.on_left_down)
        self.canvas.bind("<B1-Motion>", self.on_left_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_left_up)
        
        self.canvas.bind("<ButtonPress-3>", self.on_right_down)
        self.canvas.bind("<B3-Motion>", self.on_right_drag)
        self.canvas.bind("<ButtonRelease-3>", self.on_right_up)
        
        # Shortcuts
        self.root.bind("<Control-c>", lambda event: self.copy_region())
        self.root.bind("<Control-v>", lambda event: self.paste_region())

    def show_status(self, message, color="green"):
        self.status_label.config(text=message, fg=color)
        # Clear after 3 seconds
        self.root.after(3000, lambda: self.status_label.config(text=""))

    def set_selection_size(self, w, h):
        self.selection_width.set(w)
        self.selection_height.set(h)
        self.update_selection_box()

    def close_image(self):
        self.image_path = None
        self.original_image = None
        self.overlay_image = None
        self.tk_image = None
        self.tk_overlay = None
        self.canvas.delete("all")
        self.show_status("Image closed", "blue")

    def load_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png *.webp")])
        if not file_path:
            return
        self.load_image_from_path(file_path)

    def load_image_from_path(self, path):
        self.close_image()
        self.image_path = path
        try:
            self.original_image = Image.open(self.image_path).convert("RGBA")
            
            # Reset view
            self.zoom_level = 1.0
            self.zoom_slider.set(100)
            self.pan_offset_x = 0
            self.pan_offset_y = 0
            
            # Reset selection to center
            self.selection_x = (self.original_image.width - self.selection_width.get()) // 2
            self.selection_y = (self.original_image.height - self.selection_height.get()) // 2
            
            self.redraw_canvas()
            self.show_status("Image loaded")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load image: {e}")

    def _create_composite_image(self):
        if not self.original_image:
            return None
        final_img = self.original_image.copy()
        if self.overlay_image and self.show_overlay.get():
            final_img.paste(self.overlay_image, (self.selection_x, self.selection_y), self.overlay_image)
        return final_img

    def commit_paste(self):
        if not self.original_image or not self.overlay_image:
            return
            
        # Paste overlay permanently onto original image
        self.original_image.paste(self.overlay_image, (self.selection_x, self.selection_y), self.overlay_image)
        
        # Clear the temporary overlay
        self.overlay_image = None
        self.tk_overlay = None
        
        self.redraw_canvas()
        self.show_status("Paste committed")

    def _save_to_file(self, file_path, silent=False):
        try:
            final_img = self._create_composite_image()
            if not final_img: return

            ext = os.path.splitext(file_path)[1].lower()
            
            if ext in ['.jpg', '.jpeg']:
                final_img = final_img.convert("RGB")
                final_img.save(file_path, quality=self.save_quality.get())
            elif ext == '.webp':
                final_img.save(file_path, quality=self.save_quality.get())
            else:
                final_img.save(file_path)
            
            if silent:
                self.show_status(f"Saved: {os.path.basename(file_path)}")
            else:
                messagebox.showinfo("Success", f"Saved to {os.path.basename(file_path)}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {e}")

    def save_image(self):
        if not self.original_image:
            return
            
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("WEBP", "*.webp")]
        )
        if not file_path:
            return
        self._save_to_file(file_path)

    def quick_save(self):
        if not self.image_path:
            return
        
        dir_name = os.path.dirname(self.image_path)
        base_name = os.path.basename(self.image_path)
        name, ext = os.path.splitext(base_name)
        
        new_name = f"{name}_r{ext}"
        save_path = os.path.join(dir_name, new_name)
        
        self._save_to_file(save_path, silent=True)


    def set_zoom(self, value):
        self.zoom_level = value
        self.zoom_slider.set(int(value * 100))
        self.redraw_canvas()

    def on_zoom_slide(self, value):
        self.zoom_level = int(value) / 100.0
        self.redraw_canvas()

    def redraw_canvas(self):
        self.canvas.delete("all")
        if not self.original_image:
            return

        # 1. Draw Base Image
        # Calculate new size
        new_w = int(self.original_image.width * self.zoom_level)
        new_h = int(self.original_image.height * self.zoom_level)
        
        # Optimization: Only resize if size changed or first load
        # For simplicity in this snippet, we resize every time. 
        # For production with huge images, we might want to crop visible area first.
        resized_img = self.original_image.resize((new_w, new_h), Image.Resampling.NEAREST)
        self.tk_image = ImageTk.PhotoImage(resized_img)
        
        self.canvas.create_image(self.pan_offset_x, self.pan_offset_y, anchor=tk.NW, image=self.tk_image)

        # 2. Draw Overlay
        if self.overlay_image and self.show_overlay.get():
            # Overlay is also in image coords, needs scaling
            ov_w = int(self.overlay_image.width * self.zoom_level)
            ov_h = int(self.overlay_image.height * self.zoom_level)
            resized_overlay = self.overlay_image.resize((ov_w, ov_h), Image.Resampling.NEAREST)
            self.tk_overlay = ImageTk.PhotoImage(resized_overlay)
            
            # Position: (selection_x * zoom) + pan_offset
            draw_x = int(self.selection_x * self.zoom_level) + self.pan_offset_x
            draw_y = int(self.selection_y * self.zoom_level) + self.pan_offset_y
            
            self.canvas.create_image(draw_x, draw_y, anchor=tk.NW, image=self.tk_overlay)

        # 3. Draw Selection Box
        if self.show_selection.get():
            sx = int(self.selection_x * self.zoom_level) + self.pan_offset_x
            sy = int(self.selection_y * self.zoom_level) + self.pan_offset_y
            sw = int(self.selection_width.get() * self.zoom_level)
            sh = int(self.selection_height.get() * self.zoom_level)
            
            self.canvas.create_rectangle(
                sx, sy, sx + sw, sy + sh,
                outline="red", width=2, tags="selection"
            )

    def update_selection_box(self):
        self.redraw_canvas()

    # --- Coordinate Helpers ---
    def canvas_to_image_coords(self, cx, cy):
        # (cx - offset) / zoom
        ix = (cx - self.pan_offset_x) / self.zoom_level
        iy = (cy - self.pan_offset_y) / self.zoom_level
        return ix, iy

    # --- Mouse Events ---
    def on_left_down(self, event):
        # Check if click is inside selection box
        # We check in Image Coordinates for consistency
        ix, iy = self.canvas_to_image_coords(self.canvas.canvasx(event.x), self.canvas.canvasy(event.y))
        
        w = self.selection_width.get()
        h = self.selection_height.get()
        
        if (self.selection_x <= ix <= self.selection_x + w) and \
           (self.selection_y <= iy <= self.selection_y + h):
            self.is_dragging_selection = True
            self.drag_start_x = ix - self.selection_x
            self.drag_start_y = iy - self.selection_y

    def on_left_drag(self, event):
        if self.is_dragging_selection:
            ix, iy = self.canvas_to_image_coords(self.canvas.canvasx(event.x), self.canvas.canvasy(event.y))
            self.selection_x = int(ix - self.drag_start_x)
            self.selection_y = int(iy - self.drag_start_y)
            self.redraw_canvas()

    def on_left_up(self, event):
        self.is_dragging_selection = False

    def on_right_down(self, event):
        self.is_panning = True
        self.pan_start_x = event.x
        self.pan_start_y = event.y
        self.pan_orig_offset_x = self.pan_offset_x
        self.pan_orig_offset_y = self.pan_offset_y

    def on_right_drag(self, event):
        if self.is_panning:
            dx = event.x - self.pan_start_x
            dy = event.y - self.pan_start_y
            self.pan_offset_x = self.pan_orig_offset_x + dx
            self.pan_offset_y = self.pan_orig_offset_y + dy
            self.redraw_canvas()

    def on_right_up(self, event):
        self.is_panning = False

    def copy_region(self):
        if not self.original_image:
            return

        x = int(self.selection_x)
        y = int(self.selection_y)
        w = self.selection_width.get()
        h = self.selection_height.get()
        
        # Crop from original image (full res)
        try:
            crop = self.original_image.crop((x, y, x + w, y + h))
            
            # Send to clipboard
            output = BytesIO()
            crop.convert("RGB").save(output, "BMP")
            data = output.getvalue()[14:]
            output.close()
            
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
            win32clipboard.CloseClipboard()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to copy: {e}")

    def copy_full_image(self):
        try:
            final_img = self._create_composite_image()
            if not final_img: return

            output = BytesIO()
            final_img.convert("RGB").save(output, "BMP")
            data = output.getvalue()[14:]
            output.close()
            
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
            win32clipboard.CloseClipboard()
            
            messagebox.showinfo("Info", "Full image copied to clipboard!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to copy full image: {e}")

    def paste_region(self):
        try:
            # Get from clipboard
            img = ImageGrab.grabclipboard()
            if img:
                w = self.selection_width.get()
                h = self.selection_height.get()
                
                # Resize to target box size
                img_resized = img.resize((w, h), Image.Resampling.LANCZOS).convert("RGBA")
                self.overlay_image = img_resized
                self.redraw_canvas()
            else:
                messagebox.showwarning("Warning", "No image in clipboard!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to paste: {e}")

    def toggle_overlay(self):
        self.redraw_canvas()

if __name__ == "__main__":
    root = tk.Tk()
    app = RegionPatcherApp(root)
    root.mainloop()
