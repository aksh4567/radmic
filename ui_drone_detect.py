import tkinter as tk
from tkinter import messagebox
import threading
import os
import numpy as np
from tensorflow.keras.preprocessing import image
from tensorflow.keras.models import load_model
from PIL import Image, ImageTk  # Import Pillow for handling GIFs
import time
import radar_image_gen as rig  # Import the radar_image_generator module

# Load your trained model (update the path to your model)
model = load_model("C:\\Users\\dell\\Downloads\\SIH1606(1)\\trained_model.h5")

# Define the target size for image processing
img_width, img_height = 128, 128

# Directory to monitor for new images (update the path to the directory you're monitoring)
monitor_directory = "C:\\Users\\dell\\Downloads\\SIH1606(1)\\radar_data"

# Global variables to control monitoring and alerts
alert_displayed = False
monitoring_active = False
text_active = False  # Flag to control text visibility
gif_label = None  # Global variable to store the GIF label reference
gif_image = None  # Global variable to store the PhotoImage reference
image_generation_thread = None  # Global variable to store the image generation thread
drone_counter = 0  # Counter to track the number of drones encountered
alert_window = None  # Global variable for the alert window
alert_message_label = None  # Label to display alert messages
processed_files = set()  # Set to store processed files

# Global variables to store the GIF animation frames and handle animation
gif_frames = []  # List to hold the GIF frames
current_frame = 0  # To track the current frame

# Function to load the GIF and extract its frames
def load_gif(gif_path):
    global gif_frames
    gif_frames.clear()  # Clear any existing frames
    gif_image = Image.open(gif_path)
    
    # Extract each frame from the GIF and store them
    try:
        while True:
            frame = ImageTk.PhotoImage(gif_image.copy())
            gif_frames.append(frame)
            gif_image.seek(len(gif_frames))  # Move to the next frame
    except EOFError:
        pass  # Stop when no more frames are available

# Function to update the GIF frames
def animate_gif():
    global current_frame, gif_label, gif_frames
    if gif_frames:
        current_frame = (current_frame + 1) % len(gif_frames)  # Loop through frames
        gif_label.config(image=gif_frames[current_frame])  # Update label with current frame
        root.after(100, animate_gif)  # Schedule the next frame update after 100 ms

# Function to preprocess the image for model prediction
def preprocess_image(img_path):
    img = image.load_img(img_path, target_size=(img_width, img_height))
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)  # Add batch dimension
    img_array /= 255.0  # Rescale pixel values
    return img_array

# Function to check if the image is from a drone
def is_drone_image(img_path):
    img_array = preprocess_image(img_path)
    prediction = model.predict(img_array)
    return prediction[0][0] > 0.5  # Assuming a threshold of 0.5 for drone detection

# Background thread for monitoring images
def monitor_images():
    global alert_displayed, drone_counter
    if monitoring_active:
        for filename in os.listdir(monitor_directory):
            file_path = os.path.join(monitor_directory, filename)
            if filename.endswith('.jpg') and file_path not in processed_files:  # Check if file is new
                processed_files.add(file_path)  # Mark this file as processed

                if is_drone_image(file_path):
                    drone_counter += 1  # Increment the drone counter
                    show_alert(f"Drone ({drone_counter}) encountered!")
                    root.after(5000, reset_alert_flag)  # Reset alert flag after 5 seconds

        # Call this function again after 5 seconds
        root.after(5000, monitor_images)

# Function to reset the alert flag after a delay
def reset_alert_flag():
    global alert_displayed
    alert_displayed = False  # Allow new alerts to be displayed

# Function to start monitoring and image generation
def start_monitoring():
    global monitoring_active, text_active, gif_label, gif_frames, image_generation_thread
    monitoring_active = True
    text_active = True  # Show scanning text
    scanning_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)  # Display the "Scanning..." text
    start_button.config(state=tk.DISABLED)
    stop_button.config(state=tk.NORMAL)

    # Start the image generation process
    output_folder = "C:\\Users\\dell\\Downloads\\SIH1606(1)\\radar_data"
    image_generation_thread = rig.start_image_generation(output_folder, max_images=100)

    # Start monitoring images
    monitor_images()

    # Load the GIF and start the animation when monitoring starts
    load_gif("C:\\Users\\dell\\Downloads\\SIH1606(1)\\radar.gif")
    gif_label = tk.Label(root, bg="#3b96f7")
    gif_label.place(relx=0.5, rely=0.28888, anchor=tk.CENTER)

    animate_gif()  # Start animating the GIF

    # Change button text color to green when monitoring starts
    start_button.config(fg="green")
    stop_button.config(fg="red")

# Function to stop monitoring and image generation
def stop_monitoring():
    global monitoring_active, text_active, gif_label, image_generation_thread
    monitoring_active = False
    text_active = False
    scanning_label.place_forget()  # Hide the "Scanning..." text
    start_button.config(state=tk.NORMAL)
    stop_button.config(state=tk.DISABLED)

    # Stop the image generation process
    rig.stop_image_generation()

    # Wait for the image generation thread to finish
    if image_generation_thread is not None:
        image_generation_thread.join()
        image_generation_thread = None

    # Hide the GIF when monitoring stops
    if gif_label:
        gif_label.place_forget()

    # Change button text color to red when monitoring stops
    start_button.config(fg="green")
    stop_button.config(fg="red")

# Function to display an alert with drone number
def show_alert(message):
    global alert_window, alert_message_label

    # If the alert window doesn't exist, create it
    if alert_window is None or not alert_window.winfo_exists():
        alert_window = tk.Toplevel(root)
        alert_window.title("Alert")
        alert_window.geometry("300x200")
        alert_window.configure(bg="white")

        # Label to display alert messages
        alert_message_label = tk.Label(alert_window, text="", font=("Helvetica", 12), fg="red", bg="white", justify=tk.LEFT)
        alert_message_label.pack(pady=10)

        # Close button
        close_button = tk.Button(alert_window, text="Close", font=("Helvetica", 12), fg="green", bg="white", command=alert_window.destroy)
        close_button.pack(pady=10)

    # Update the alert message in the same window
    current_text = alert_message_label.cget("text")
    new_text = current_text + "\n" + message if current_text else message
    alert_message_label.config(text=new_text)

# Custom function to create an oval button with hover effect
def create_oval_button(master, text, command, row, column, padx, pady, col):
    # Function to handle hover effect
    def on_enter(e):
        button.config(bg="lightgray", fg=col)  # Change to light gray on hover

    def on_leave(e):
        button.config(bg="#3b96f7", fg=col)  # Restore original color when mouse leaves

    # Create a canvas to hold the button shape
    canvas = tk.Canvas(master, width=160, height=50, bg="#3b96f7", highlightthickness=0)
    canvas.grid(row=row, column=column, padx=padx, pady=pady)

    # Create a rounded rectangle using the canvas (for visual effect)
    canvas.create_oval(0, 0, 160, 50, fill="#3b96f7", outline="#3b96f7")  # Match the button background to window

    # Create the button itself
    button = tk.Button(master, text=text, command=command, font=("Helvetica", 12, "bold"),
                       fg="green", bg="#3b96f7", activebackground="lightgray", activeforeground="black", 
                       relief="flat", borderwidth=0, width=20, height=2)

    # Place the button inside the canvas (centered)
    button_window = canvas.create_window(80, 25, window=button)  # Center the button

    # Bind hover effects
    button.bind("<Enter>", on_enter)  # Change to light gray when hovering
    button.bind("<Leave>", on_leave)  # Restore original color when mouse leaves

    return button

# UI Code
# Create the main window
root = tk.Tk()
root.title("Tkinter Designer GUI")
root.geometry("800x600")  # Set a suitable size for the window
root.configure(bg="#3b96f7")  # Background color similar to the image

# Title Label
title_label = tk.Label(root, text="Drone Detection System", font=("Helvetica", 18), bg="#3b96f7", fg="white")
title_label.pack(pady=20)

# Middle Frame to hold buttons and center them
center_frame = tk.Frame(root, bg="#3b96f7")
center_frame.place(relx=0.5, rely=0.65, anchor=tk.CENTER)  # Center frame in the middle of the window

# Create oval buttons with hover effects
start_button = create_oval_button(center_frame, "Start Monitoring", start_monitoring, row=1, column=0, padx=8, pady=5, col="green")
stop_button = create_oval_button(center_frame, "Stop Monitoring", stop_monitoring, row=1, column=1, padx=8, pady=5, col="red")
stop_button.config(state=tk.DISABLED)  # Disable stop button initially

# Label for displaying "Scanning..."
scanning_label = tk.Label(root, text="Scanning...", font=("Helvetica", 16), bg="#3b96f7", fg="white")

# Footer Text
footer_label = tk.Label(root, text="UI for bird & drone detection model.", font=("Helvetica", 12), bg="#3b96f7", fg="white")
footer_label.pack(side=tk.BOTTOM, pady=10)

# Run the application
root.mainloop()
