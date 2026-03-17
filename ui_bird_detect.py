import tkinter as tk
from tkinter import messagebox
import threading
import os
import numpy as np
from tensorflow.keras.preprocessing import image
from tensorflow.keras.models import load_model
from PIL import Image, ImageTk
import radar_image_gen as rig  # Import the radar_image_generator module

# Load your trained model (update the path to your model)
model = load_model("C:\\Users\\dell\\Downloads\\SIH1606(1)\\trained_model.h5")

# Define the target size for image processing
img_width, img_height = 128, 128

# Directory to monitor for new images (update the path to the directory you're monitoring)
monitor_directory = "C:\\Users\\dell\\Downloads\\SIH1606(1)\\radar_data"

# Global variables
alert_displayed = False
monitoring_active = False
text_active = False
gif_label = None
gif_image = None
image_generation_thread = None
bird_counter = 0  # Counter to track the number of birds encountered
alert_window = None
alert_message_label = None
processed_files = set()  # Set to store processed files

# Global variables for GIF animation
gif_frames = []
current_frame = 0

# Function to load the GIF and extract its frames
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

# Function to update the GIF frames
def animate_gif():
    global current_frame, gif_label, gif_frames
    if gif_frames:
        current_frame = (current_frame + 1) % len(gif_frames)
        gif_label.config(image=gif_frames[current_frame])
        root.after(100, animate_gif)

# Function to preprocess the image for model prediction
def preprocess_image(img_path):
    img = image.load_img(img_path, target_size=(img_width, img_height))
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    img_array /= 255.0  # Rescale pixel values
    return img_array

# Function to check if the image is from a bird
def is_bird_image(img_path):
    img_array = preprocess_image(img_path)
    prediction = model.predict(img_array)
    return prediction[0][0] < 0.5  # Less than 0.5 means bird, greater than 0.5 means drone

# Background thread for monitoring images
def monitor_images():
    global alert_displayed, bird_counter
    if monitoring_active:
        for filename in os.listdir(monitor_directory):
            file_path = os.path.join(monitor_directory, filename)
            if filename.endswith('.jpg') and file_path not in processed_files:
                processed_files.add(file_path)

                if is_bird_image(file_path):
                    bird_counter += 1
                    show_alert(f"Bird ({bird_counter}) encountered!")
                else:
                    show_alert("Drone encountered!")
                
                root.after(5000, reset_alert_flag)

        root.after(5000, monitor_images)

# Function to reset the alert flag after a delay
def reset_alert_flag():
    global alert_displayed
    alert_displayed = False

# Function to start monitoring and image generation
def start_monitoring():
    global monitoring_active, text_active, gif_label, gif_frames, image_generation_thread
    monitoring_active = True
    text_active = True
    scanning_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
    start_button.config(state=tk.DISABLED)
    stop_button.config(state=tk.NORMAL)

    output_folder = "C:\\Users\\dell\\Downloads\\SIH1606(1)\\radar_data"
    image_generation_thread = rig.start_image_generation(output_folder, max_images=100)

    monitor_images()

    load_gif("C:\\Users\\dell\\Downloads\\SIH1606(1)\\radar.gif")
    gif_label = tk.Label(root, bg="#3b96f7")
    gif_label.place(relx=0.5, rely=0.28888, anchor=tk.CENTER)

    animate_gif()

    start_button.config(fg="green")
    stop_button.config(fg="red")

# Function to stop monitoring and image generation
def stop_monitoring():
    global monitoring_active, text_active, gif_label, image_generation_thread
    monitoring_active = False
    text_active = False
    scanning_label.place_forget()
    start_button.config(state=tk.NORMAL)
    stop_button.config(state=tk.DISABLED)

    rig.stop_image_generation()

    if image_generation_thread is not None:
        image_generation_thread.join()
        image_generation_thread = None

    if gif_label:
        gif_label.place_forget()

    start_button.config(fg="green")
    stop_button.config(fg="red")

# Function to display an alert with bird/drone number
def show_alert(message):
    global alert_window, alert_message_label

    if alert_window is None or not alert_window.winfo_exists():
        alert_window = tk.Toplevel(root)
        alert_window.title("Alert")
        alert_window.geometry("300x200")
        alert_window.configure(bg="white")

        alert_message_label = tk.Label(alert_window, text="", font=("Helvetica", 12), fg="red", bg="white", justify=tk.LEFT)
        alert_message_label.pack(pady=10)

        close_button = tk.Button(alert_window, text="Close", font=("Helvetica", 12), fg="green", bg="white", command=alert_window.destroy)
        close_button.pack(pady=10)

    current_text = alert_message_label.cget("text")
    new_text = current_text + "\n" + message if current_text else message
    alert_message_label.config(text=new_text)

# Custom function to create an oval button with hover effect
def create_oval_button(master, text, command, row, column, padx, pady, col):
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

# UI Code
root = tk.Tk()
root.title("Bird Detection System")
root.geometry("800x600")
root.configure(bg="#3b96f7")

title_label = tk.Label(root, text="Bird Detection System", font=("Helvetica", 18), bg="#3b96f7", fg="white")
title_label.pack(pady=20)

center_frame = tk.Frame(root, bg="#3b96f7")
center_frame.place(relx=0.5, rely=0.65, anchor=tk.CENTER)

start_button = create_oval_button(center_frame, "Start Monitoring", start_monitoring, row=1, column=0, padx=8, pady=5, col="green")
stop_button = create_oval_button(center_frame, "Stop Monitoring", stop_monitoring, row=1, column=1, padx=8, pady=5, col="red")
stop_button.config(state=tk.DISABLED)

scanning_label = tk.Label(root, text="Scanning...", font=("Helvetica", 16), bg="#3b96f7", fg="white")

footer_label = tk.Label(root, text="UI for bird detection model.", font=("Helvetica", 12), bg="#3b96f7", fg="white")
footer_label.pack(side=tk.BOTTOM, pady=10)

root.mainloop()
