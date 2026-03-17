import numpy as np
import matplotlib.pyplot as plt
import os

# Function to generate random radar data for birds
def generate_bird_data(n_samples):
    # Random time and velocity data with bird-like erratic patterns
    time = np.linspace(0, 10, n_samples)
    velocity = 5 + 3 * np.sin(0.5 * np.pi * time) + np.random.normal(0.8, 0.5, n_samples)  # erratic bird velocity
    signal_strength = -20 + np.random.normal(0, 5, n_samples)  # random bird signal strength
    
    return time, velocity, signal_strength

# Function to generate random radar data for drones
def generate_drone_data(n_samples):
    # Random time and velocity data with drone-like stable patterns
    time = np.linspace(0, 10, n_samples)
    velocity = np.full(n_samples, 10) + np.random.normal(0, 0.1, n_samples)  # stable drone velocity
    signal_strength = -15 + np.random.normal(0, 3, n_samples)  # stable drone signal strength
    
    return time, velocity, signal_strength

# Function to create a radar plot from bird or drone data
def create_radar_plot(time, velocity, signal_strength, title):
    # Create a figure and plot data
    plt.figure(figsize=(8, 4))
    
    # Simulating an STFT-like visualization with a scatter plot
    # Changing the colormap to 'gray' for grayscale images
    plt.scatter(time, velocity, c=signal_strength, cmap='gray', marker='o', s=10)
    plt.colorbar(label='Signal strength (dBm)')
    
    # Setting labels and title
    plt.title(title)
    plt.xlabel("Time (s)")
    plt.ylabel("Velocity (m/s)")
    
    return plt

# Function to save the radar plot as a jpg file
def save_radar_plot(plot, folder_path, file_name):
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
    
    # Save the plot as a jpg image
    file_path = os.path.join(folder_path, f"{file_name}.jpg")
    plot.savefig(file_path)  # Just save the plot without any 'cmap' argument here
    plot.close()  # Close the plot after saving

# Main function to generate and save bird radar images
def generate_and_save_bird_images(n_images, folder_path):
    for i in range(n_images):
        # Generate bird radar data
        time_bird, velocity_bird, signal_strength_bird = generate_bird_data(n_samples=512)
        
        # Create and save radar plot for bird
        bird_plot = create_radar_plot(time_bird, velocity_bird, signal_strength_bird, title="Bird Radar Data")
        save_radar_plot(bird_plot, folder_path, f"bird{i+1}")
        
        print(f"Bird image {i+1} saved.")

# Main function to generate and save drone radar images
def generate_and_save_drone_images(n_images, folder_path):
    for i in range(n_images):
        # Generate drone radar data
        time_drone, velocity_drone, signal_strength_drone = generate_drone_data(n_samples=512)
        
        # Create and save radar plot for drone
        drone_plot = create_radar_plot(time_drone, velocity_drone, signal_strength_drone, title="Drone Radar Data")
        save_radar_plot(drone_plot, folder_path, f"drone{i+1}")
        
        print(f"Drone image {i+1} saved.")

# Parameters
n_images = int(input("Enter data quantity: "))  # Number of bird and drone images to generate
bird_output_folder = "C:\\Users\\dell\\Downloads\\SIH1606(1)\\data\\greyscale data\\validation\\bird"
drone_output_folder = "C:\\Users\\dell\\Downloads\\SIH1606(1)\\data\\greyscale data\\validation\\drone"

# Generate and save bird radar images
generate_and_save_bird_images(n_images, bird_output_folder)

# Generate and save drone radar images
generate_and_save_drone_images(n_images, drone_output_folder)
