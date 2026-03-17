import numpy as np
import matplotlib.pyplot as plt
import os
import random
import time
import threading

# Global flag to control image generation
generation_active = True

# Function to generate random radar data for birds
def generate_bird_data(n_samples):
    time = np.linspace(0, 10, n_samples)
    velocity = 5 + 3 * np.sin(0.5 * np.pi * time) + np.random.normal(0.8, 0.5, n_samples)
    signal_strength = -20 + np.random.normal(0, 5, n_samples)
    return time, velocity, signal_strength

# Function to generate random radar data for drones
def generate_drone_data(n_samples):
    time = np.linspace(0, 10, n_samples)
    velocity = np.full(n_samples, 10) + np.random.normal(0, 0.1, n_samples)
    signal_strength = -15 + np.random.normal(0, 3, n_samples)
    return time, velocity, signal_strength

# Function to create a radar plot from bird or drone data
def create_radar_plot(time, velocity, signal_strength, title, is_greyscale):
    plt.figure(figsize=(8, 4))
    
    cmap = 'gray' if is_greyscale else 'jet'
    
    plt.scatter(time, velocity, c=signal_strength, cmap=cmap, marker='o', s=10)
    plt.colorbar(label='Signal strength (dBm)')
    plt.title(title)
    plt.xlabel("Time (s)")
    plt.ylabel("Velocity (m/s)")
    return plt

# Function to save the radar plot as a jpg file
def save_radar_plot(plot, folder_path, file_name):
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
    file_path = os.path.join(folder_path, f"{file_name}.jpg")
    plot.savefig(file_path)
    plot.close()  # Close the plot after saving

# Function to generate and save images with a fixed 5-second interval
def generate_random_images(folder_path, max_images=100):
    global generation_active
    images_saved = 0

    while images_saved < max_images:
        if not generation_active:
            print("Image generation stopped.")
            break

        is_drone = random.choice([True, False])
        is_greyscale = random.choice([True, False])

        if is_drone:
            time_drone, velocity_drone, signal_strength_drone = generate_drone_data(n_samples=512)
            title = "Drone Radar Data"
            file_name = f"drone{images_saved+1}"
        else:
            time_bird, velocity_bird, signal_strength_bird = generate_bird_data(n_samples=512)
            title = "Bird Radar Data"
            file_name = f"bird{images_saved+1}"

        if is_greyscale:
            file_name += "_greyscale"

        radar_plot = create_radar_plot(time_drone if is_drone else time_bird,
                                       velocity_drone if is_drone else velocity_bird,
                                       signal_strength_drone if is_drone else signal_strength_bird,
                                       title, is_greyscale)

        save_radar_plot(radar_plot, folder_path, file_name)
        images_saved += 1
        time.sleep(5)

    if generation_active:
        print("Process completed.")

# Function to start the image generation process
def start_image_generation(folder_path, max_images=100):
    global generation_active
    generation_active = True
    generation_thread = threading.Thread(target=generate_random_images, args=(folder_path, max_images))
    generation_thread.start()
    return generation_thread

# Function to stop the image generation process
def stop_image_generation():
    global generation_active
    generation_active = False
