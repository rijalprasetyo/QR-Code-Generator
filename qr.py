import tkinter as tk
from tkinter import filedialog, messagebox, colorchooser
import ttkbootstrap as ttk
from PIL import Image, ImageTk
import qrcode
import os
import sys

# Import tambahan untuk kustomisasi bentuk
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer, CircleModuleDrawer
from qrcode.image.styles.colormasks import SolidFillColorMask

class QRCodeGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced QR Code Generator")
        self.root.geometry("900x750")
        self.root.resizable(True, True)

        try:
            icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "iconQR.ico")
            if os.path.exists(icon_path): self.root.iconbitmap(icon_path)
        except Exception as e: print(f"Gagal mengatur ikon: {e}")

        self.qr_image = None
        self.photo_image = None
        
        self.fill_color = tk.StringVar(value="#000000")
        self.bg_color = tk.StringVar(value="#ffffff")
        self.module_shape = tk.StringVar(value="Persegi")
        self.error_correction = tk.StringVar(value="High (H)")

        self.create_widgets()
        self.setup_auto_updates()
        
        self.generate_qr()

    def get_resource_path(self, relative_path):
        """ Mendapatkan path absolut ke resource, bekerja untuk dev dan PyInstaller """
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)

    def hex_to_rgb(self, hex_color):
        """Konversi warna hex (#RRGGBB) ke tuple RGB (R, G, B)."""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    def create_widgets(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Configure grid weights for responsive layout
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)
        main_frame.grid_rowconfigure(0, weight=1)

        # Left panel untuk kontrol
        left_panel = ttk.Frame(main_frame, padding="10")
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        # Right panel untuk preview
        right_panel = ttk.Frame(main_frame, padding="10")
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        # === LEFT PANEL CONTENT ===
        
        # Header
        header_frame = ttk.Frame(left_panel)
        header_frame.pack(fill="x", pady=(0, 20))
        
        title_label = ttk.Label(header_frame, text="QR Code Generator", 
                               font=("Helvetica", 18, "bold"))
        title_label.pack(anchor="w")
        
        subtitle_label = ttk.Label(header_frame, text="Buat QR Code kustom dengan mudah", 
                                  font=("Helvetica", 10), bootstyle="secondary")
        subtitle_label.pack(anchor="w", pady=(2, 0))

        # Input frame
        input_frame = ttk.Labelframe(left_panel, text="📝 Input Data", padding=15)
        input_frame.pack(fill="x", pady=(0, 15))

        ttk.Label(input_frame, text="Masukkan URL atau teks:", font=("Helvetica", 10, "bold")).pack(anchor="w", pady=(0, 8))
        
        self.link_entry = ttk.Entry(input_frame, font=("Helvetica", 11))
        self.link_entry.pack(fill="x", ipady=8)
        self.link_entry.insert(0, "https://www.google.com")

        # Customization frame
        custom_frame = ttk.Labelframe(left_panel, text="🎨 Kustomisasi", padding=15)
        custom_frame.pack(fill="x", pady=(0, 15))

        # Color section
        color_section = ttk.Frame(custom_frame)
        color_section.pack(fill="x", pady=(0, 15))
        
        ttk.Label(color_section, text="Warna QR Code", font=("Helvetica", 10, "bold")).pack(anchor="w", pady=(0, 8))
        
        color_buttons_frame = ttk.Frame(color_section)
        color_buttons_frame.pack(fill="x")
        
        # Color preview squares
        color_preview_frame = ttk.Frame(color_buttons_frame)
        color_preview_frame.pack(fill="x", pady=(0, 8))
        
        self.fill_color_canvas = tk.Canvas(color_preview_frame, width=20, height=20, relief="solid", borderwidth=1)
        self.fill_color_canvas.pack(side="left", padx=(0, 8))
        self.fill_color_canvas.create_rectangle(0, 0, 20, 20, fill=self.fill_color.get(), outline="")
        
        self.fill_color_label = ttk.Label(color_preview_frame, text=f"QR Code: {self.fill_color.get()}")
        self.fill_color_label.pack(side="left", padx=(0, 20))
        
        self.bg_color_canvas = tk.Canvas(color_preview_frame, width=20, height=20, relief="solid", borderwidth=1)
        self.bg_color_canvas.pack(side="left", padx=(0, 8))
        self.bg_color_canvas.create_rectangle(0, 0, 20, 20, fill=self.bg_color.get(), outline="")
        
        self.bg_color_label = ttk.Label(color_preview_frame, text=f"Background: {self.bg_color.get()}")
        self.bg_color_label.pack(side="left")
        
        # Color buttons
        color_btn_frame = ttk.Frame(color_buttons_frame)
        color_btn_frame.pack(fill="x")
        
        fill_color_btn = ttk.Button(color_btn_frame, text="🎨 Ubah Warna QR", 
                                   command=lambda: self.choose_color('fill'), 
                                   bootstyle="primary-outline")
        fill_color_btn.pack(side="left", expand=True, fill="x", padx=(0, 8))
        
        bg_color_btn = ttk.Button(color_btn_frame, text="🎨 Ubah Warna Latar", 
                                 command=lambda: self.choose_color('bg'), 
                                 bootstyle="secondary-outline")
        bg_color_btn.pack(side="left", expand=True, fill="x")

        # Style section
        style_section = ttk.Frame(custom_frame)
        style_section.pack(fill="x")
        
        # Shape selection
        shape_frame = ttk.Frame(style_section)
        shape_frame.pack(fill="x", pady=(0, 12))
        
        ttk.Label(shape_frame, text="Bentuk Modul:", font=("Helvetica", 10, "bold")).pack(anchor="w", pady=(0, 5))
        shape_combo = ttk.Combobox(shape_frame, textvariable=self.module_shape, 
                                  values=["Persegi", "Tepi Melengkung", "Bulat"], 
                                  state="readonly", font=("Helvetica", 10))
        shape_combo.pack(fill="x", ipady=5)

        # Error correction
        error_frame = ttk.Frame(style_section)
        error_frame.pack(fill="x")
        
        ttk.Label(error_frame, text="Level Koreksi Error:", font=("Helvetica", 10, "bold")).pack(anchor="w", pady=(0, 5))
        error_combo = ttk.Combobox(error_frame, textvariable=self.error_correction, 
                                  values=["Low (L)", "Medium (M)", "Quartile (Q)", "High (H)"], 
                                  state="readonly", font=("Helvetica", 10))
        error_combo.pack(fill="x", ipady=5)

        # Generate button
        generate_btn = ttk.Button(left_panel, text="🔄 Generate QR Code", 
                                 command=self.generate_qr, bootstyle="success", 
                                 style="Accent.TButton")
        generate_btn.pack(fill="x", ipady=12, pady=(0, 15))

        # Save button
        self.save_button = ttk.Button(left_panel, text="💾 Simpan QR Code", 
                                     command=self.save_qr, bootstyle="primary", 
                                     state="disabled")
        self.save_button.pack(fill="x", ipady=12)

        # === RIGHT PANEL CONTENT ===
        
        # Preview section
        preview_header = ttk.Frame(right_panel)
        preview_header.pack(fill="x", pady=(0, 15))
        
        ttk.Label(preview_header, text="👁️ Preview", font=("Helvetica", 14, "bold")).pack(anchor="w")
        ttk.Label(preview_header, text="Pratinjau QR Code akan muncul di bawah", 
                 font=("Helvetica", 9), bootstyle="secondary").pack(anchor="w", pady=(2, 0))

        # Preview container with border
        preview_container = ttk.Frame(right_panel, relief="solid", borderwidth=1, padding=20)
        preview_container.pack(fill="both", expand=True)
        
        self.preview_label = ttk.Label(preview_container, text="🔄 Generating preview...", 
                                      anchor="center", font=("Helvetica", 11))
        self.preview_label.pack(fill="both", expand=True)

        # Info section
        info_frame = ttk.Frame(right_panel)
        info_frame.pack(fill="x", pady=(15, 0))
        
        ttk.Label(info_frame, text="💡 Tips:", font=("Helvetica", 10, "bold")).pack(anchor="w")
        tips_text = "• QR Code akan ter-update otomatis saat Anda mengetik\n• Gunakan error correction tinggi untuk QR Code yang akan dicetak\n• Format yang didukung: PNG, JPG, BMP"
        ttk.Label(info_frame, text=tips_text, font=("Helvetica", 9), 
                 bootstyle="secondary", justify="left").pack(anchor="w", pady=(5, 0))

    def setup_auto_updates(self):
        self.fill_color.trace_add("write", self.handle_auto_update)
        self.bg_color.trace_add("write", self.handle_auto_update)
        self.module_shape.trace_add("write", self.handle_auto_update)
        self.error_correction.trace_add("write", self.handle_auto_update)
        self.link_entry.bind("<KeyRelease>", self.handle_auto_update)

    def handle_auto_update(self, *args):
        self.generate_qr()
    
    def choose_color(self, target):
        initial_color = self.fill_color.get() if target == 'fill' else self.bg_color.get()
        color_code = colorchooser.askcolor(initialcolor=initial_color, 
                                          title=f"Pilih Warna {'QR Code' if target == 'fill' else 'Background'}")
        
        if color_code and color_code[1]:
            if target == 'fill':
                self.fill_color.set(color_code[1])
                self.fill_color_label.config(text=f"QR Code: {self.fill_color.get()}")
                self.fill_color_canvas.delete("all")
                self.fill_color_canvas.create_rectangle(0, 0, 20, 20, fill=self.fill_color.get(), outline="")
            else:
                self.bg_color.set(color_code[1])
                self.bg_color_label.config(text=f"Background: {self.bg_color.get()}")
                self.bg_color_canvas.delete("all")
                self.bg_color_canvas.create_rectangle(0, 0, 20, 20, fill=self.bg_color.get(), outline="")

    def generate_qr(self):
        data = self.link_entry.get()
        if not data:
            self.preview_label.config(image='', text="📝 Masukkan teks atau URL untuk memulai...")
            self.photo_image = None
            self.qr_image = None
            self.save_button.config(state="disabled")
            return

        try:
            error_levels = {
                "Low (L)": qrcode.constants.ERROR_CORRECT_L, 
                "Medium (M)": qrcode.constants.ERROR_CORRECT_M,
                "Quartile (Q)": qrcode.constants.ERROR_CORRECT_Q, 
                "High (H)": qrcode.constants.ERROR_CORRECT_H
            }
            
            qr = qrcode.QRCode(
                version=1,
                error_correction=error_levels.get(self.error_correction.get(), qrcode.constants.ERROR_CORRECT_H),
                box_size=10, 
                border=4,
            )
            qr.add_data(data)
            qr.make(fit=True)

            module_drawers = {
                "Tepi Melengkung": RoundedModuleDrawer(), 
                "Bulat": CircleModuleDrawer()
            }
            selected_drawer = module_drawers.get(self.module_shape.get())

            if selected_drawer:
                img = qr.make_image(
                    image_factory=StyledPilImage, 
                    module_drawer=selected_drawer,
                    color_mask=SolidFillColorMask(
                        back_color=self.hex_to_rgb(self.bg_color.get()),
                        front_color=self.hex_to_rgb(self.fill_color.get())
                    )
                )
            else:
                img = qr.make_image(
                    fill_color=self.fill_color.get(),
                    back_color=self.bg_color.get()
                )
            
            if img.mode != 'RGB':
                img = img.convert('RGB')
                
            self.qr_image = img
            
            # Resize untuk preview (lebih besar karena ada ruang lebih)
            img_resized = self.qr_image.resize((350, 350), Image.Resampling.LANCZOS)
            self.photo_image = ImageTk.PhotoImage(img_resized)
            self.preview_label.config(image=self.photo_image, text="")
            self.save_button.config(state="normal")

        except Exception as e:
            self.preview_label.config(image='', text=f"❌ Error:\n{str(e)}")
            self.save_button.config(state="disabled")

    def save_qr(self):
        if not self.qr_image:
            messagebox.showerror("Error", "Tidak ada QR Code untuk disimpan.")
            return

        default_name = "qrcode_custom.png"
        save_path = filedialog.asksaveasfilename(
            title="Simpan QR Code sebagai...", 
            initialfile=default_name, 
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("JPEG Image", "*.jpg"), ("Bitmap Image", "*.bmp")]
        )
        if save_path:
            try:
                self.qr_image.save(save_path)
                messagebox.showinfo("Sukses", f"QR Code berhasil disimpan di:\n{save_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Gagal menyimpan file: {e}")

if __name__ == "__main__":
    root = ttk.Window(themename="litera")
    app = QRCodeGeneratorApp(root)
    root.mainloop()