import tkinter as tk
from tkinter import ttk
import cv2
import numpy as np
from PIL import Image, ImageTk
import time
import threading
import winsound

class AntiDoomscrollApp:
    def __init__(self, root):
        self.root = root
        self.root.title("antidoomscroll")
        self.root.geometry("820x650")
        self.root.configure(bg="#121212")
        self.root.resizable(False, False)

        self.cap = None
        self.running_cam = False
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )

        self.fixed_delay = 10.0
        self.baseline_y = None
        self.smooth_face_y = None
        self.last_face_y = None
        self.no_face_start = None
        self.look_down_start = None
        self.last_beep = 0
        self.sensitivity = tk.DoubleVar(value=55.0)
        self.available_cameras = []
        self.selected_cam = tk.StringVar()

        self.container = tk.Frame(self.root, bg="#121212")
        self.container.pack(fill="both", expand=True)

        self.show_welcome_screen()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def fade_transition(self, next_screen_func):
        alpha = 1.0
        def fade_out():
            nonlocal alpha
            alpha -= 0.08
            if alpha <= 0:
                self.root.attributes("-alpha", 0.0)
                next_screen_func()
                fade_in()
            else:
                self.root.attributes("-alpha", alpha)
                self.root.after(20, fade_out)

        def fade_in():
            nonlocal alpha
            alpha += 0.08
            if alpha >= 1.0:
                self.root.attributes("-alpha", 1.0)
            else:
                self.root.attributes("-alpha", alpha)
                self.root.after(20, fade_in)

        fade_out()

    def detect_cameras(self):
        found = []
        for idx in range(5):
            temp_cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
            if temp_cap.isOpened():
                found.append(f"Camera {idx}")
                temp_cap.release()
        if not found:
            found.append("Camera 0")
        return found

    def show_welcome_screen(self):
        self.clear_container()
        frame = tk.Frame(self.container, bg="#121212")
        frame.place(relx=0.5, rely=0.5, anchor="center")

        title = tk.Label(
            frame,
            text="antidoomscroll",
            font=("Segoe UI", 36, "bold"),
            fg="#F5F5F5",
            bg="#121212"
        )
        title.pack(pady=(0, 10))

        subtitle = tk.Label(
            frame,
            text="keep your head up. stay focused.",
            font=("Segoe UI", 12),
            fg="#888888",
            bg="#121212"
        )
        subtitle.pack()

        self.root.after(2200, lambda: self.fade_transition(self.show_permission_screen))

    def show_permission_screen(self):
        self.clear_container()
        frame = tk.Frame(self.container, bg="#121212")
        frame.place(relx=0.5, rely=0.5, anchor="center")

        msg = tk.Label(
            frame,
            text="we need to access your facecam for our feature,\nallow it?",
            font=("Segoe UI", 18),
            fg="#F5F5F5",
            bg="#121212",
            justify="center"
        )
        msg.pack(pady=(0, 35))

        btn_frame = tk.Frame(frame, bg="#121212")
        btn_frame.pack()

        btn_yes = tk.Button(
            btn_frame,
            text="yes",
            font=("Segoe UI", 12, "bold"),
            width=12,
            pady=8,
            bg="#F5F5F5",
            fg="#121212",
            activebackground="#D4D4D4",
            relief="flat",
            cursor="hand2",
            command=lambda: self.fade_transition(self.show_camera_screen)
        )
        btn_yes.pack(side="left", padx=15)

        btn_no = tk.Button(
            btn_frame,
            text="no",
            font=("Segoe UI", 12, "bold"),
            width=12,
            pady=8,
            bg="#262626",
            fg="#F5F5F5",
            activebackground="#3A3A3A",
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            command=lambda: self.fade_transition(self.show_declined_screen)
        )
        btn_no.pack(side="left", padx=15)

    def show_declined_screen(self):
        self.clear_container()
        frame = tk.Frame(self.container, bg="#121212")
        frame.place(relx=0.5, rely=0.5, anchor="center")

        msg = tk.Label(
            frame,
            text="u choose no, then i guess see you",
            font=("Segoe UI", 18),
            fg="#A3A3A3",
            bg="#121212"
        )
        msg.pack(pady=(0, 30))

        btn_close = tk.Button(
            frame,
            text="close",
            font=("Segoe UI", 11),
            width=12,
            pady=6,
            bg="#262626",
            fg="#F5F5F5",
            relief="flat",
            cursor="hand2",
            command=self.on_close
        )
        btn_close.pack()

    def show_camera_screen(self):
        self.clear_container()

        self.available_cameras = self.detect_cameras()
        self.selected_cam.set(self.available_cameras[0])

        top_bar = tk.Frame(self.container, bg="#121212")
        top_bar.pack(fill="x", padx=25, pady=(15, 10))

        lbl_brand = tk.Label(
            top_bar,
            text="antidoomscroll",
            font=("Segoe UI", 14, "bold"),
            fg="#F5F5F5",
            bg="#121212"
        )
        lbl_brand.pack(side="left")

        self.status_label = tk.Label(
            top_bar,
            text="STATUS: FOCUSED",
            font=("Segoe UI", 11, "bold"),
            fg="#4ADE80",
            bg="#121212"
        )
        self.status_label.pack(side="right")

        cam_bar = tk.Frame(self.container, bg="#121212")
        cam_bar.pack(fill="x", padx=90, pady=(0, 6))

        tk.Label(
            cam_bar,
            text="camera source:",
            font=("Segoe UI", 9),
            fg="#888888",
            bg="#121212"
        ).pack(side="left", padx=(0, 10))

        cam_menu = ttk.Combobox(
            cam_bar,
            textvariable=self.selected_cam,
            values=self.available_cameras,
            state="readonly",
            width=16
        )
        cam_menu.pack(side="left")
        cam_menu.bind("<<ComboboxSelected>>", self.switch_camera)

        tk.Label(
            cam_bar,
            text="delay: 10s (locked)",
            font=("Segoe UI", 9),
            fg="#888888",
            bg="#121212"
        ).pack(side="right")

        self.video_label = tk.Label(self.container, bg="#1E1E1E", width=640, height=380)
        self.video_label.pack(pady=5)

        controls = tk.Frame(self.container, bg="#121212")
        controls.pack(fill="x", padx=60, pady=12)

        sens_frame = tk.Frame(controls, bg="#121212")
        sens_frame.pack(expand=True)
        tk.Label(sens_frame, text="calibration threshold (drop px)", fg="#888888", bg="#121212", font=("Segoe UI", 9)).pack()
        tk.Scale(
            sens_frame, from_=30.0, to=130.0, resolution=5.0, orient="horizontal",
            variable=self.sensitivity, bg="#121212", fg="#F5F5F5",
            highlightthickness=0, troughcolor="#262626", length=280
        ).pack()

        btn_bar = tk.Frame(self.container, bg="#121212")
        btn_bar.pack(pady=(0, 15))

        btn_cal = tk.Button(
            btn_bar,
            text="calibrate posture",
            font=("Segoe UI", 10),
            width=18,
            pady=6,
            bg="#F5F5F5",
            fg="#121212",
            relief="flat",
            cursor="hand2",
            command=self.calibrate_posture
        )
        btn_cal.pack(side="left", padx=8)

        btn_back = tk.Button(
            btn_bar,
            text="stop & exit",
            font=("Segoe UI", 10),
            width=14,
            pady=6,
            bg="#262626",
            fg="#F5F5F5",
            relief="flat",
            cursor="hand2",
            command=self.stop_camera_and_exit
        )
        btn_back.pack(side="left", padx=8)

        self.open_selected_camera()
        self.running_cam = True
        self.update_frame()

    def open_selected_camera(self):
        if self.cap is not None:
            self.cap.release()
        cam_name = self.selected_cam.get()
        try:
            cam_index = int(cam_name.split()[-1])
        except ValueError:
            cam_index = 0
        self.cap = cv2.VideoCapture(cam_index, cv2.CAP_DSHOW)
        self.baseline_y = None
        self.smooth_face_y = None
        self.last_face_y = None
        self.look_down_start = None
        self.no_face_start = None

    def switch_camera(self, event=None):
        self.open_selected_camera()

    def calibrate_posture(self):
        if self.smooth_face_y is not None:
            self.baseline_y = self.smooth_face_y
            self.look_down_start = None
            self.no_face_start = None

    def play_alert_sound(self):
        winsound.Beep(900, 300)

    def update_frame(self):
        if not self.running_cam:
            return

        if self.cap is not None and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                img_h, img_w, _ = frame.shape
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                gray = cv2.equalizeHist(gray)
                faces = self.face_cascade.detectMultiScale(
                    gray,
                    scaleFactor=1.15,
                    minNeighbors=7,
                    minSize=(100, 100)
                )

                now = time.time()
                is_looking_down = False
                face_temporarily_hidden = False

                if len(faces) > 0:
                    self.no_face_start = None
                    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
                    raw_center_y = y + (h / 2)

                    if self.smooth_face_y is None:
                        self.smooth_face_y = raw_center_y
                    else:
                        self.smooth_face_y = (0.75 * self.smooth_face_y) + (0.25 * raw_center_y)

                    self.last_face_y = self.smooth_face_y

                    if self.baseline_y is None:
                        self.baseline_y = self.smooth_face_y

                    line_y = int(self.baseline_y + self.sensitivity.get())
                    cv2.line(frame, (0, line_y), (img_w, line_y), (255, 191, 36), 1)
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (74, 222, 128), 2)

                    if self.smooth_face_y - self.baseline_y > self.sensitivity.get():
                        is_looking_down = True
                else:
                    if self.no_face_start is None:
                        self.no_face_start = now
                    hidden_duration = now - self.no_face_start
                    if hidden_duration < 2.5:
                        face_temporarily_hidden = True
                    else:
                        is_looking_down = True

                if face_temporarily_hidden:
                    self.look_down_start = None
                    self.status_label.config(text="STATUS: FACE COVERED", fg="#94A3B8")
                elif is_looking_down:
                    if self.look_down_start is None:
                        self.look_down_start = now
                    elapsed = now - self.look_down_start
                    if elapsed >= self.fixed_delay:
                        self.status_label.config(text="STATUS: STOP SCROLLING", fg="#F87171")
                        overlay = frame.copy()
                        cv2.rectangle(overlay, (0, 0), (img_w, img_h), (0, 0, 180), -1)
                        cv2.addWeighted(overlay, 0.35, frame, 0.65, 0, frame)
                        cv2.putText(
                            frame, "STOP SCROLLING!", (int(img_w * 0.14), int(img_h * 0.45)),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 4
                        )
                        cv2.putText(
                            frame, "focus back on your work", (int(img_w * 0.22), int(img_h * 0.56)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2
                        )
                        if now - self.last_beep > 1.2:
                            self.last_beep = now
                            threading.Thread(target=self.play_alert_sound, daemon=True).start()
                    else:
                        remaining = self.fixed_delay - elapsed
                        self.status_label.config(text=f"HEAD DOWN ({remaining:.1f}s)", fg="#FBBF24")
                else:
                    self.look_down_start = None
                    self.status_label.config(text="STATUS: FOCUSED", fg="#4ADE80")

                frame_resized = cv2.resize(frame, (640, 380))
                img = Image.fromarray(cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB))
                imgtk = ImageTk.PhotoImage(image=img)
                self.video_label.imgtk = imgtk
                self.video_label.configure(image=imgtk)

        self.root.after(15, self.update_frame)

    def stop_camera_and_exit(self):
        self.running_cam = False
        if self.cap is not None:
            self.cap.release()
        self.root.destroy()

    def on_close(self):
        self.stop_camera_and_exit()

if __name__ == "__main__":
    root = tk.Tk()
    app = AntiDoomscrollApp(root)
    root.mainloop()