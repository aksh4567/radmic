import tkinter as tk
from PIL import Image, ImageTk
import os
import numpy as np
from tensorflow.keras.preprocessing import image
from tensorflow.keras.models import load_model
import threading
import radar_image_gen as rig

# Load your trained model (update the path to your model)
model = load_model("C:\\Users\\dell\\Downloads\\SIH1606(1)\\trained_model.h5")

# Define the target size for image processing
img_width, img_height = 128, 128

# Directory to monitor for new images (update the path to the directory you're monitoring)
monitor_directory = "C:\\Users\\dell\\Downloads\\SIH1606(1)\\radar_data"

# Global variables
monitoring_active = False
text_active = False
bird_counter = 0
drone_counter = 0
bird_alert_window = None
drone_alert_window = None
processed_files = set()
gif_frames = []
current_frame = 0
gif_label = None
image_generation_thread = None

def preprocess_image(img_path):
    img = image.load_img(img_path, target_size=(img_width, img_height))
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    img_array /= 255.0
    return img_array

def is_bird_image(img_path):
    img_array = preprocess_image(img_path)
    prediction = model.predict(img_array)
    return prediction[0][0] < 0.5

def is_drone_image(img_path):
    img_array = preprocess_image(img_path)
    prediction = model.predict(img_array)
    return prediction[0][0] > 0.5

def monitor_images():
    global bird_counter, drone_counter
    if monitoring_active:
        for filename in os.listdir(monitor_directory):
            file_path = os.path.join(monitor_directory, filename)
            if filename.endswith('.jpg') and file_path not in processed_files:
                processed_files.add(file_path)
                if is_bird_image(file_path):
                    bird_counter += 1
                    show_bird_alert(f"Bird encountered! Count: {bird_counter}")
                elif is_drone_image(file_path):
                    drone_counter += 1
                    show_drone_alert(f"Drone encountered! Count: {drone_counter}")
        root.after(5000, monitor_images)

def start_monitoring():
    global monitoring_active, text_active, image_generation_thread
    monitoring_active = True
    text_active = True
    scanning_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
    gif_label.place(relx=0.5, rely=0.3, anchor=tk.CENTER)
    start_button.config(state=tk.DISABLED)
    stop_button.config(state=tk.NORMAL)

    output_folder = "C:\\Users\\dell\\Downloads\\SIH1606(1)\\radar_data"
    image_generation_thread = rig.start_image_generation(output_folder, max_images=100)
    monitor_images()

    animate_gif()

    start_button.config(fg="green")
    stop_button.config(fg="red")

def stop_monitoring():
    global monitoring_active, text_active, image_generation_thread
    monitoring_active = False
    text_active = False
    scanning_label.place_forget()
    gif_label.place_forget()
    start_button.config(state=tk.NORMAL)
    stop_button.config(state=tk.DISABLED)

    rig.stop_image_generation()

    if image_generation_thread is not None:
        image_generation_thread.join()
        image_generation_thread = None

    start_button.config(fg="green")
    stop_button.config(fg="red")

def show_bird_alert(message):
    global bird_alert_window

    if bird_alert_window is None or not bird_alert_window.winfo_exists():
        bird_alert_window = tk.Toplevel(root)
        bird_alert_window.title("Bird Alert")
        bird_alert_window.geometry("400x300")
        bird_alert_window.configure(bg="#f2f2f2")

        canvas = tk.Canvas(bird_alert_window, bg="#f2f2f2")
        scrollbar = tk.Scrollbar(bird_alert_window, orient="vertical", command=canvas.yview)
        alert_frame = tk.Frame(canvas, bg="#f2f2f2")

        alert_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=alert_frame, anchor="nw")
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Frame for centering the button
        button_frame = tk.Frame(bird_alert_window, bg="#f2f2f2")
        button_frame.pack(pady=10, side="bottom", fill="x")

        close_button = tk.Button(button_frame, text="Close", font=("Helvetica", 12, "bold"), fg="white", bg="red", command=bird_alert_window.destroy)
        close_button.pack()

        bird_alert_window.alert_frame = alert_frame

    # Add new alert to the existing alert_frame
    alert_message_label = tk.Label(bird_alert_window.alert_frame, text=message, font=("Helvetica", 14, "bold"), fg="green", bg="#f2f2f2", justify=tk.CENTER)
    alert_message_label.pack(pady=10, padx=10, anchor="center")
    bird_alert_window.update_idletasks()

def show_drone_alert(message):
    global drone_alert_window

    if drone_alert_window is None or not drone_alert_window.winfo_exists():
        drone_alert_window = tk.Toplevel(root)
        drone_alert_window.title("Drone Alert")
        drone_alert_window.geometry("400x300")
        drone_alert_window.configure(bg="#f2f2f2")

        canvas = tk.Canvas(drone_alert_window, bg="#f2f2f2")
        scrollbar = tk.Scrollbar(drone_alert_window, orient="vertical", command=canvas.yview)
        alert_frame = tk.Frame(canvas, bg="#f2f2f2")

        alert_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=alert_frame, anchor="nw")
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Frame for centering the button
        button_frame = tk.Frame(drone_alert_window, bg="#f2f2f2")
        button_frame.pack(pady=10, side="bottom", fill="x")

        close_button = tk.Button(button_frame, text="Close", font=("Helvetica", 12, "bold"), fg="white", bg="red", command=drone_alert_window.destroy)
        close_button.pack()

        drone_alert_window.alert_frame = alert_frame

    # Add new alert to the existing alert_frame
    alert_message_label = tk.Label(drone_alert_window.alert_frame, text=message, font=("Helvetica", 14, "bold"), fg="red", bg="#f2f2f2", justify=tk.CENTER)
    alert_message_label.pack(pady=10, padx=10, anchor="center")
    drone_alert_window.update_idletasks()

def load_gif(gif_path):
    global gif_frames
    gif_frames.clear()
    gif_image = Image.open(gif_path)
    
    try:
        while True:
            frame = ImageTk.PhotoImage(gif_image.copy())
            gif_frames.append(frame)
            gif_image.seek(len(gif_frames))
    except EOFError:
        pass

def animate_gif():
    global current_frame, gif_label, gif_frames
    if gif_frames:
        current_frame = (current_frame + 1) % len(gif_frames)
        gif_label.config(image=gif_frames[current_frame])
        root.after(100, animate_gif)

def create_buttons(master, text, command, row, column, padx, pady, col):
    def on_enter(e):
        button.config(bg="lightgray", fg=col)

    def on_leave(e):
        button.config(bg="#3b96f7", fg=col)

    canvas = tk.Canvas(master, width=160, height=50, bg="#3b96f7", highlightthickness=0)
    canvas.grid(row=row, column=column, padx=padx, pady=pady)

    canvas.create_oval(0, 0, 160, 50, fill="#3b96f7", outline="#3b96f7")

    button = tk.Button(master, text=text, command=command, font=("Helvetica", 12, "bold"),
                       fg="green", bg="#3b96f7", activebackground="lightgray", activeforeground="black",
                       relief="flat", borderwidth=0, width=20, height=2)

    button_window = canvas.create_window(80, 25, window=button)

    button.bind("<Enter>", on_enter)
    button.bind("<Leave>", on_leave)

    return button

root = tk.Tk()
root.title("Tkinter Designer GUI")
root.geometry("800x600")
root.configure(bg="#3b96f7")

title_label = tk.Label(root, text="Bird & Drone Detection System", font=("Helvetica", 18), bg="#3b96f7", fg="white")
title_label.pack(pady=20)

center_frame = tk.Frame(root, bg="#3b96f7")
center_frame.place(relx=0.5, rely=0.65, anchor=tk.CENTER)

start_button = create_buttons(center_frame, "Start Monitoring", start_monitoring, row=1, column=0, padx=8, pady=5, col="green")
stop_button = create_buttons(center_frame, "Stop Monitoring", stop_monitoring, row=1, column=1, padx=8, pady=5, col="red")
stop_button.config(state=tk.DISABLED)

scanning_label = tk.Label(root, text="Scanning...", font=("Helvetica", 16), bg="#3b96f7", fg="white")
gif_label = tk.Label(root, bg="#3b96f7")

footer_label = tk.Label(root, text="UI for bird & drone detection model.", font=("Helvetica", 12), bg="#3b96f7", fg="white")
footer_label.pack(side=tk.BOTTOM, pady=10)

load_gif("C:\\Users\\dell\\Downloads\\SIH1606(1)\\radar.gif")

root.mainloop()
