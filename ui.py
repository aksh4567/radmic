import tkinter as tk
from PIL import Image, ImageTk  # Import Pillow for handling GIFs

def create_oval_button(master, text, command, row, column, padx, pady, col):
    def on_enter(e):
        button.config(bg="lightgray", fg=col)  # Change to light gray on hover

    def on_leave(e):
        button.config(bg="#3b96f7", fg=col)  # Restore original color when mouse leaves

    canvas = tk.Canvas(master, width=160, height=50, bg="#3b96f7", highlightthickness=0)
    canvas.grid(row=row, column=column, padx=padx, pady=pady)

    canvas.create_oval(0, 0, 160, 50, fill="#3b96f7", outline="#3b96f7")  # Match the button background to window

    button = tk.Button(master, text=text, command=command, font=("Helvetica", 12, "bold"),
                       fg="green", bg="#3b96f7", activebackground="lightgray", activeforeground="black", 
                       relief="flat", borderwidth=0, width=20, height=2)

    button_window = canvas.create_window(80, 25, window=button)  # Center the button

    button.bind("<Enter>", on_enter)
    button.bind("<Leave>", on_leave)

    return button

def load_gif(gif_path):
    gif_frames = []
    gif_image = Image.open(gif_path)
    
    try:
        while True:
            frame = ImageTk.PhotoImage(gif_image.copy())
            gif_frames.append(frame)
            gif_image.seek(len(gif_frames))  # Move to the next frame
    except EOFError:
        pass  # Stop when no more frames are available

    return gif_frames

def setup_ui(root, start_monitoring, stop_monitoring, animate_gif):
    root.title("Tkinter Designer GUI")
    root.geometry("800x600")  # Set a suitable size for the window
    root.configure(bg="#3b96f7")  # Background color similar to the image

    title_label = tk.Label(root, text="Drone Detection System", font=("Helvetica", 18), bg="#3b96f7", fg="white")
    title_label.pack(pady=20)

    center_frame = tk.Frame(root, bg="#3b96f7")
    center_frame.place(relx=0.5, rely=0.65, anchor=tk.CENTER)  # Center frame in the middle of the window

    start_button = create_oval_button(center_frame, "Start Monitoring", start_monitoring, row=1, column=0, padx=8, pady=5, col="green")
    stop_button = create_oval_button(center_frame, "Stop Monitoring", stop_monitoring, row=1, column=1, padx=8, pady=5, col="red")
    stop_button.config(state=tk.DISABLED)  # Disable stop button initially

    scanning_label = tk.Label(root, text="Scanning...", font=("Helvetica", 16), bg="#3b96f7", fg="white")

    footer_label = tk.Label(root, text="UI for bird & drone detection model.", font=("Helvetica", 12), bg="#3b96f7", fg="white")
    footer_label.pack(side=tk.BOTTOM, pady=10)

    return start_button, stop_button, scanning_label
