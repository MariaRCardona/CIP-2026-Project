import tkinter as tk
from tkinter import PhotoImage
import random
import math
import webbrowser
import os

# --- GLOBAL CONFIGURATION ---
WIDTH = 450
HEIGHT = 650

DISC_CENTER_X = 232
DISC_CENTER_Y = 362

FALLBACK_BG_COLOR = "#121214"
FUCHSIA_COLOR = "#FF007A"
TURQUOISE_COLOR = "#00E5FF"

# GO button (best practice: avoid hardcoding)
BUTTON = {
    "x1": 185,
    "y1": 440,
    "x2": 265,
    "y2": 480
}

# Animation settings
SPIN_SPEED = 0.28
SPIN_FRAMES = 50
FRAME_DELAY_MS = 20


# --- DATA LAYER ---
def get_database():
    return [
        {"title": "In the End - Linkin Park (2001)", "url": "https://www.youtube.com/watch?v=eVTXPUF4Oz4"},
        {"title": "Toxic - Britney Spears (2003)", "url": "https://www.youtube.com/watch?v=LOZuxwVk7TU"},
        {"title": "Mr. Brightside - The Killers (2004)", "url": "https://www.youtube.com/watch?v=gGdGFtwCNBE"},
        {"title": "Seven Nation Army - The White Stripes (2003)", "url": "https://www.youtube.com/watch?v=0J2QdDbelmY"},
        {"title": "Hips Don't Lie - Shakira (2006)", "url": "https://www.youtube.com/watch?v=DUT5rEU6pqM"},
        {"title": "Yeah! - Usher ft. Lil Jon (2004)", "url": "https://www.youtube.com/watch?v=GxBSyx85Kp8"},
        {"title": "Everybody - Backstreet Boys (1997)", "url": "https://www.youtube.com/watch?v=6M6samPEMpM"}
    ]


# --- UTILITIES ---
def open_url_safe(url):
    if url.startswith("http"):
        webbrowser.open(url)


# --- RENDER ---
def draw_background_image(canvas, img_object):
    if img_object:
        canvas.create_image(WIDTH // 2, HEIGHT // 2, image=img_object)
    else:
        canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill=FALLBACK_BG_COLOR, outline="")


def draw_transparent_vinyl(canvas, angle):
    for radius in [110, 95, 80, 65, 50]:
        canvas.create_oval(
            DISC_CENTER_X - radius, DISC_CENTER_Y - radius,
            DISC_CENTER_X + radius, DISC_CENTER_Y + radius,
            outline="#ffffff", width=1
        )

    for i in range(4):
        phase = angle + (i * (math.pi / 2))
        x1 = DISC_CENTER_X + 110 * math.cos(phase)
        y1 = DISC_CENTER_Y + 110 * math.sin(phase)
        x2 = DISC_CENTER_X + 35 * math.cos(phase)
        y2 = DISC_CENTER_Y + 35 * math.sin(phase)
        canvas.create_line(x1, y1, x2, y2, fill="#ffffff", width=2)

    canvas.create_oval(
        DISC_CENTER_X - 20, DISC_CENTER_Y - 20,
        DISC_CENTER_X + 20, DISC_CENTER_Y + 20,
        fill=FUCHSIA_COLOR, outline=""
    )
    canvas.create_oval(
        DISC_CENTER_X - 5, DISC_CENTER_Y - 5,
        DISC_CENTER_X + 5, DISC_CENTER_Y + 5,
        fill="#FFFFFF", outline=""
    )


def draw_tonearm(canvas):
    canvas.create_line(370, 150, 370, 240, fill="#FFFFFF", width=4)
    canvas.create_line(370, 240, 310, 275, fill="#E2E8F0", width=2)


def draw_go_button(canvas):
    canvas.create_rectangle(
        BUTTON["x1"], BUTTON["y1"],
        BUTTON["x2"], BUTTON["y2"],
        fill=TURQUOISE_COLOR, outline="#FFFFFF", width=1
    )
    canvas.create_text(
        (BUTTON["x1"] + BUTTON["x2"]) // 2,
        (BUTTON["y1"] + BUTTON["y2"]) // 2,
        text="GO!", font=("Arial", 12, "bold"), fill="#121214"
    )


def draw_result_screen(canvas, song_text):
    canvas.create_rectangle(40, 520, 410, 610, fill="#1A1921", outline=TURQUOISE_COLOR, width=1)
    canvas.create_text(WIDTH // 2, 545,
                       text="🎵 SELECTED RECOMMENDATION:",
                       font=("Arial", 9, "bold"),
                       fill=TURQUOISE_COLOR)
    canvas.create_text(WIDTH // 2, 575,
                       text=song_text,
                       font=("Helvetica", 11, "bold"),
                       fill="#FFFFFF")


# --- CONTROLLER ---
def update_full_screen(canvas, state, img_object):
    canvas.delete("all")
    draw_background_image(canvas, img_object)
    draw_transparent_vinyl(canvas, state["angle"])
    draw_tonearm(canvas)
    draw_go_button(canvas)
    draw_result_screen(canvas, state["current_song"])


def animate_player(root, canvas, state, frames_left, selected_track, img_object):
    if frames_left > 0:
        state["angle"] += SPIN_SPEED
        update_full_screen(canvas, state, img_object)

        root.after(
            FRAME_DELAY_MS,
            lambda: animate_player(
                root, canvas, state,
                frames_left - 1,
                selected_track,
                img_object
            )
        )
    else:
        state["spinning"] = False
        state["current_song"] = selected_track["title"]
        update_full_screen(canvas, state, img_object)
        open_url_safe(selected_track["url"])


# --- MAIN ---
def main():
    database = get_database()

    root = tk.Tk()
    root.title("RetroHits Y2K - Playlist Generator")
    root.geometry(f"{WIDTH}x{HEIGHT}")
    root.resizable(False, False)

    canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT,
                       bg=FALLBACK_BG_COLOR, highlightthickness=0)
    canvas.pack()

    current_directory = os.path.dirname(os.path.abspath(__file__))
    image_path = os.path.join(current_directory, "background.png")

    bg_image = None
    try:
        bg_image = PhotoImage(file=image_path)
        print(f"[OK] Background image loaded: {image_path}")
    except Exception as e:
        print(f"[WARNING] No background image found: {e}")

    state = {
        "angle": 0.0,
        "current_song": "Click GO to tune in!",
        "spinning": False
    }

    def handle_click(event):
        if state["spinning"]:
            return

        if BUTTON["x1"] <= event.x <= BUTTON["x2"] and BUTTON["y1"] <= event.y <= BUTTON["y2"]:
            state["spinning"] = True
            state["current_song"] = "Searching through Y2K archives..."

            track = random.choice(database)

            animate_player(
                root, canvas, state,
                SPIN_FRAMES,
                track,
                bg_image
            )

    canvas.bind("<Button-1>", handle_click)

    update_full_screen(canvas, state, bg_image)

    root.mainloop()


if __name__ == "__main__":
    main()