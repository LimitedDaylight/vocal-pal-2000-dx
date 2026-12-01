# Vocal Pal 2000 DX: hold a note on the slider or keyboard and she sings.
# Controls and AI disclosure are in README.md.

import array
import math
import os
import random
import sys

import pygame

from code_tour import run_tour

# ---------- Constants ----------
# where the pictures and sounds live: the assets folder, or inside the built .exe
ASSET_DIR = getattr(sys, "_MEIPASS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets"))

WIDTH = 800
HEIGHT = 600
FPS = 60

VOWELS = ["ah", "eh", "ee", "oh", "oo"]
BREATHE_FILE = "breathe.wav"
SELECT_FILE = "select.wav"

# notes on the slider (step 0 = C)
NUMBER_OF_NOTES = 17

# the vowel files are sung on G (step 7)
SAMPLE_STEP = 7

# semitones from the vowel files, per step
PITCH_SEMITONES = []
for step in range(NUMBER_OF_NOTES):
    PITCH_SEMITONES.append(step - SAMPLE_STEP)

# keys that play notes
KEYBOARD = {
    pygame.K_a: "a",
    pygame.K_s: "s",
    pygame.K_d: "d",
    pygame.K_f: "f",
    pygame.K_g: "g",
    pygame.K_h: "h",
    pygame.K_j: "j",
    pygame.K_k: "k",
    pygame.K_l: "l",
}

# notes (steps above C) for each key, per scale
SCALES = {
    "major":      [0, 2, 4, 5, 7, 9, 11, 12, 14],
    "minor":      [0, 2, 3, 5, 7, 8, 10, 12, 14],
    "pentatonic": [0, 2, 4, 7, 9, 12, 14, 16, 19],
    "blues":      [0, 3, 5, 6, 7, 10, 12, 15, 17],
    "chromatic":  [0, 1, 2, 3, 4, 5, 6, 7, 8],
}
SCALE_NAMES = list(SCALES)

# number keys that pick a vowel
VOWEL_KEYS = {
    pygame.K_1: "ah",
    pygame.K_2: "eh",
    pygame.K_3: "ee",
    pygame.K_4: "oh",
    pygame.K_5: "oo",
}

# every picture the game loads
IMAGE_NAMES = [
    "background", "tour_bg",
    "title_bg", "title_crowd1", "title_crowd2", "title_crowd3", "title_stage",
    "title_girl", "title_front", "title_note1", "title_note2", "title_note3",
    "btn_start", "btn_start_hi", "btn_tour", "btn_tour_hi",
    "hair_tail_left", "hair_tail_right", "hair_front",
    "head", "nose", "eyes", "eyes_closed", "eyes_wide",
    "mouth_idle", "mouth_gasp",
    "mouth_ah", "mouth_eh", "mouth_ee", "mouth_oh", "mouth_oo",
    "btn_back", "btn_back_hi", "slider_bg", "handle", "handle_active", "note_marker",
    "blush", "face_gloom", "brow", "sweat", "sweat_2",
    "top_bar", "breath_label", "breath_frame", "breath_fill_green", "breath_fill_red", "loading",
    "bottom_bar", "message_intro", "message_gasp",
    "button_ah", "button_eh", "button_ee", "button_oh", "button_oo",
]
TIPS = ["tip_notes", "tip_vowel", "tip_scale", "tip_breath", "tip_space"]
IMAGE_NAMES += TIPS
for scale_name in SCALES:
    IMAGE_NAMES.append("button_scale_" + scale_name)
for letter in KEYBOARD.values():
    IMAGE_NAMES.append("key_" + letter)

MAX_BREATH = 100
BREATH_WARNING = 35    # the breathe reminder shows while singing below this
BREATH_BAR_RED = 25    # the breath bar turns red below this
DRAIN = 0.4            # breath lost per frame singing
REFILL = 0.3           # breath gained per frame resting
INHALE_REFILL = 1.0    # breath gained per frame holding space
INHALE_VOLUME = 0.35   # the inhale is a quieter version of the gasp sound
GASP_FRAMES = 90       # length of the gasp in frames

BLINK_FRAMES = 8        # length of a blink
MIN_BLINK_GAP = 120     # shortest wait between blinks
MAX_BLINK_GAP = 300     # longest wait between blinks

SCREEN_CENTER = (WIDTH // 2, HEIGHT // 2)
FACE_CENTER = (400, 300)

# pitch slider
SLIDER_X = 690
SLIDER_TOP = 170
SLIDER_BOTTOM = 470
STEP_HEIGHT = (SLIDER_BOTTOM - SLIDER_TOP) / len(PITCH_SEMITONES)
# resting spot of the handle
SLIDER_CENTER = int(SLIDER_BOTTOM - (SAMPLE_STEP + 0.5) * STEP_HEIGHT)

# clicking in this box starts a note
SLIDER_ZONE = pygame.Rect(SLIDER_X - 70, SLIDER_TOP - 50, 140,
                          SLIDER_BOTTOM - SLIDER_TOP + 100)

# buttons
BUTTON_RECT = pygame.Rect(8, 222, 200, 80)         # vowel
SCALE_BUTTON_RECT = pygame.Rect(8, 322, 200, 80)   # scale
BACK_RECT = pygame.Rect(8, 540, 106, 48)             # back to the title, in the footer

# face pieces that fade in as breath drops:
# (picture, breath where it starts, breath it takes to fade in fully, most visible)
CONCERN = [
    ("sweat", 75, 10, 160),
    ("sweat_2", 40, 10, 160),
]
GLOOM = ("face_gloom", 55, 55, 255)   # shading over the upper face

# the brow picture is the left brow; the right one is the same picture mirrored.
# They tilt as breath drops: start at this breath, fully tilted 20 breath later.
BROW_POS = (-68, 8)     # left brow, from the center of the face
BROW_TILT = 18          # degrees
BROW_START = 60

# footer bar and its messages
BOTTOM_BAR_CENTER = (400, 555)
MESSAGE_CENTER = (400, 560)
INTRO_IDLE_FRAMES = 15 * FPS    # intro shows at the start and after this long with no input
TIP_GAP = 8 * FPS               # wait between tips
TIP_SHOW = 4 * FPS              # how long a tip stays
TIP_FADE = 30                   # frames to fade in or out

# breath bar
TOP_BAR_CENTER = (400, 55)
LABEL_CENTER = (105, 46)
BAR_CENTER = (400, 45)
BAR_FILL_POS = (204, 34)
BAR_FILL_WIDTH = 392
BAR_FILL_HEIGHT = 22


# ---------- Sound functions ----------
def asset(filename):
    """Full path to a picture or sound file."""
    return os.path.join(ASSET_DIR, filename)


def make_pitched_sound(sound, rate):
    """Copy of a sound resampled by rate (2.0 = octave up)."""
    _, sample_format, channels = pygame.mixer.get_init()
    if sample_format != -16:
        return sound    # can't resample this format

    samples = array.array("h")
    samples.frombytes(sound.get_raw())
    frames = len(samples) // channels
    new_frames = int(frames / rate)

    result = array.array("h")
    for i in range(new_frames):
        position = i * rate
        index = int(position)
        fraction = position - index
        next_index = min(index + 1, frames - 1)
        for c in range(channels):
            first = samples[index * channels + c]
            second = samples[next_index * channels + c]
            result.append(int(first + (second - first) * fraction))

    return pygame.mixer.Sound(buffer=result.tobytes())


def load_sounds():
    """Dictionary of vowel -> one sound per note."""
    sounds = {}
    for vowel in VOWELS:
        original = pygame.mixer.Sound(asset(vowel + ".wav"))
        versions = []
        for semitones in PITCH_SEMITONES:
            if semitones == 0:
                versions.append(original)
            else:
                rate = 2 ** (semitones / 12)
                versions.append(make_pitched_sound(original, rate))
        sounds[vowel] = versions
    return sounds


def make_note_keys(scale_name):
    """Map each key to a slider step for this scale."""
    note_keys = {}
    for key, step in zip(KEYBOARD, SCALES[scale_name]):
        if step < NUMBER_OF_NOTES:
            note_keys[key] = step
    return note_keys


def next_scale(scale_index):
    """Next scale index and its keys."""
    scale_index = (scale_index + 1) % len(SCALE_NAMES)
    return scale_index, make_note_keys(SCALE_NAMES[scale_index])


def change_sound(playing, new_sound):
    """Fade out the old sound, start the new one."""
    if playing is not None:
        playing.fadeout(80)
    new_sound.play(loops=-1, fade_ms=30)      # loop forever
    return new_sound


def pitch_from_y(y):
    """Slider height to note step."""
    fraction = (SLIDER_BOTTOM - y) / (SLIDER_BOTTOM - SLIDER_TOP)
    step = int(fraction * len(PITCH_SEMITONES))
    return max(0, min(step, len(PITCH_SEMITONES) - 1))


def y_from_pitch(step):
    """Note step to slider height."""
    return int(SLIDER_BOTTOM - (step + 0.5) * STEP_HEIGHT)


# ---------- Picture and drawing functions ----------
def load_images():
    """Load all pictures."""
    images = {}
    for name in IMAGE_NAMES:
        images[name] = pygame.image.load(asset(name + ".png")).convert_alpha()
    return images


def draw_part(screen, images, name, center=FACE_CENTER):
    """Draw a picture centered at a spot."""
    picture = images[name]
    screen.blit(picture, picture.get_rect(center=center))


def fade_amount(piece, breath):
    """How visible a face piece is (0 to 255) at this breath."""
    name, start, width, most = piece
    alpha = int((start - breath) / width * 255)
    return max(0, min(alpha, most))


def draw_fading(screen, images, piece, center, breath):
    """Draw a face piece, fading in as breath drops below its start."""
    alpha = fade_amount(piece, breath)
    if alpha > 0:
        images[piece[0]].set_alpha(alpha)
        draw_part(screen, images, piece[0], center)


def draw_brows(screen, images, center, breath):
    """Draw both brows, tilting them more as breath drops."""
    tilt = BROW_TILT * max(0, min(1, (BROW_START - breath) / 20))
    left = pygame.transform.rotozoom(images["brow"], tilt, 1)
    flipped = pygame.transform.flip(images["brow"], True, False)
    right = pygame.transform.rotozoom(flipped, -tilt, 1)
    x, y = center[0] + BROW_POS[0], center[1] + BROW_POS[1]
    screen.blit(left, left.get_rect(center=(x, y)))
    x = center[0] - BROW_POS[0]
    screen.blit(right, right.get_rect(center=(x, y)))


def draw_singer(screen, images, vowel, state, blinking, breath, inhaling):
    """Draw the face."""
    # shake while gasping
    shake_x, shake_y = 0, 0
    if state == "gasping":
        shake_x = random.randint(-3, 3)
        shake_y = random.randint(-3, 3)
    center = (FACE_CENTER[0] + shake_x, FACE_CENTER[1] + shake_y)

    # tails behind the head, then head, blush, shading, nose
    draw_part(screen, images, "hair_tail_left", center)
    draw_part(screen, images, "hair_tail_right", center)
    draw_part(screen, images, "head", center)
    draw_part(screen, images, "blush", center)
    draw_fading(screen, images, GLOOM, center, breath)
    draw_part(screen, images, "nose", center)

    # eyes
    if state == "gasping":
        eyes_name = "eyes_wide"
    elif blinking:
        eyes_name = "eyes_closed"
    else:
        eyes_name = "eyes"
    draw_part(screen, images, eyes_name, center)

    # mouth
    if state == "singing":
        mouth_name = "mouth_" + vowel
    elif state == "gasping":
        mouth_name = "mouth_gasp"
    elif inhaling:
        mouth_name = "mouth_oh"
    else:
        mouth_name = "mouth_idle"
    draw_part(screen, images, mouth_name, center)

    # sweat drops appear as breath runs out, then the front hair goes over the face
    for piece in CONCERN:
        draw_fading(screen, images, piece, center, breath)
    draw_part(screen, images, "hair_front", center)

    # brows go on top so they show over the bangs
    draw_brows(screen, images, center, breath)


def draw_breath_bar(screen, images, breath):
    """Draw the top bar with the breath meter in it."""
    draw_part(screen, images, "top_bar", TOP_BAR_CENTER)
    draw_part(screen, images, "breath_frame", BAR_CENTER)
    # fill is red when low; only the left part of the picture is drawn
    if breath < BREATH_BAR_RED:
        fill = images["breath_fill_red"]
    else:
        fill = images["breath_fill_green"]
    fill_width = int(BAR_FILL_WIDTH * breath / MAX_BREATH)
    screen.blit(fill, BAR_FILL_POS, (0, 0, fill_width, BAR_FILL_HEIGHT))
    draw_part(screen, images, "breath_label", LABEL_CENTER)


def draw_slider(screen, images, handle_y, state, pitch_step):
    """Draw the slider and handle."""
    draw_part(screen, images, "slider_bg", SLIDER_ZONE.center)

    # glass selector over the current note's letter
    if state == "singing":
        draw_part(screen, images, "note_marker",
                  (SLIDER_ZONE.left - 8, y_from_pitch(pitch_step) + 1))

    # handle lights up while singing
    if state == "singing":
        handle_name = "handle_active"
    else:
        handle_name = "handle"
    draw_part(screen, images, handle_name, (SLIDER_X, handle_y))


def draw_key_caps(screen, images, note_keys):
    """Draw key letters by their notes."""
    for key, step in note_keys.items():
        draw_part(screen, images, "key_" + KEYBOARD[key],
                  (SLIDER_ZONE.right + 14, y_from_pitch(step)))


def tip_gap_frames_left(frame):
    """Frames left in the quiet gap between tips (0 while a tip is showing)."""
    time_in_cycle = frame % (TIP_GAP + TIP_SHOW)
    return max(0, TIP_GAP - time_in_cycle)


def footer_shows_tips(state, breath, idle_frames):
    """True when the footer has nothing more important than a tip to say."""
    if state == "gasping":
        return False
    if state == "singing" and breath < BREATH_WARNING:
        return False
    if state == "idle" and idle_frames >= INTRO_IDLE_FRAMES:
        return False
    return True


def current_tip(frame, space_tip_left=0):
    """The tip picture and how visible it is (0 to 255), or None between tips."""
    if space_tip_left > 0:
        # the one-time space tip, shown after the first note key
        shown = TIP_SHOW - space_tip_left
        fade = min(shown, space_tip_left, TIP_FADE) / TIP_FADE
        return "tip_space", int(255 * fade)
    cycle = TIP_GAP + TIP_SHOW
    time_in_cycle = frame % cycle
    if time_in_cycle < TIP_GAP:
        return None
    shown = time_in_cycle - TIP_GAP
    fade = min(shown, TIP_SHOW - shown, TIP_FADE) / TIP_FADE
    return TIPS[(frame // cycle) % len(TIPS)], int(255 * fade)


def draw_footer(screen, images, state, breath, idle_frames, frame, space_tip_left=0):
    """Draw the footer bar and the one message that fits right now."""
    draw_part(screen, images, "bottom_bar", BOTTOM_BAR_CENTER)

    if state == "gasping" or (state == "singing" and breath < BREATH_WARNING):
        draw_part(screen, images, "message_gasp", MESSAGE_CENTER)
    elif state == "idle" and idle_frames >= INTRO_IDLE_FRAMES:
        # the intro pulses
        size = 1 + 0.04 * math.sin(frame / 8)
        picture = pygame.transform.rotozoom(images["message_intro"], 0, size)
        screen.blit(picture, picture.get_rect(center=MESSAGE_CENTER))
    else:
        tip = current_tip(frame, space_tip_left)
        if tip is not None:
            name, alpha = tip
            images[name].set_alpha(alpha)
            draw_part(screen, images, name, MESSAGE_CENTER)


# ---------- Main program ----------
# title screen buttons: (picture name, where the picture goes, clickable area)
TITLE_BUTTONS = [
    ("btn_start", (30, 430), pygame.Rect(44, 444, 340, 52)),
    ("btn_tour",  (30, 488), pygame.Rect(44, 502, 340, 52)),
]
# the game's own file, so the code tour can read it
SOURCE_FILE = __file__ if os.path.exists(__file__) else os.path.join(ASSET_DIR, "main.py")


def open_tour(screen, images, clock):
    """Open the code tour. Returns False if the window was closed."""
    voice = pygame.mixer.Sound(asset("ah.wav"))
    pygame.mixer.music.set_volume(TOUR_MUSIC_VOLUME)
    still_open = run_tour(screen, images, clock, draw_singer, SOURCE_FILE, MAX_BREATH, VOWELS,
                          voice, make_pitched_sound)
    pygame.mixer.music.set_volume(MUSIC_VOLUME)
    return still_open


# music for the title screen and the code tour (Kevin MacLeod, see the README for credit)
MUSIC_FILE = "casa_bossa_nova.mp3"
MUSIC_VOLUME = 0.4
TOUR_MUSIC_VOLUME = 0.2     # quieter in the tour so her voice stays clear
MUSIC_FADE_MS = 600


def start_music():
    """Loop the menu music. If it can't play, the game just stays quiet."""
    try:
        pygame.mixer.music.load(asset(MUSIC_FILE))
        pygame.mixer.music.set_volume(MUSIC_VOLUME)
        pygame.mixer.music.play(-1)
    except pygame.error:
        pass


# the title screen's moving parts
CROWD_ROWS = [   # (picture, bounce height in pixels, shortest and longest bounce in seconds)
    ("title_crowd1", 3, 0.55, 0.90),
    ("title_crowd2", 4, 0.45, 0.80),
    ("title_crowd3", 5, 0.40, 0.70),
]
GIRL_POS = (512, 128)      # top left corner of her picture
HOP_HEIGHT = 30            # how high she jumps when clicked
HOP_FRAMES = 34
CHEER_FRAMES = 70          # how long the crowd goes wild after a click
NOTE_PICTURES = ["title_note1", "title_note2", "title_note3"]
NOTE_START = (GIRL_POS[0] + 30, GIRL_POS[1] - 5)   # music notes float up from above her head


def set_hand_cursor(hand):
    """Show a pointing hand (True) or the normal arrow (False)."""
    try:
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hand else pygame.SYSTEM_CURSOR_ARROW)
    except pygame.error:
        pass


def random_bounce_length(shortest, longest):
    """A random bounce length, in frames."""
    return random.randint(int(shortest * FPS), int(longest * FPS))


def show_title(screen, images, clock):
    """Title screen. Returns True to start the game, False to quit."""
    selected = 0

    # every crowd row bounces on its own random timing
    crowd = []
    for name, height, shortest, longest in CROWD_ROWS:
        length = random_bounce_length(shortest, longest)
        crowd.append({"name": name, "height": height, "shortest": shortest,
                      "longest": longest, "length": length,
                      "frame": random.randint(0, length)})

    girl = images["title_girl"]
    girl_mask = pygame.mask.from_surface(girl)
    vowel_sounds = [pygame.mixer.Sound(asset(vowel + ".wav")) for vowel in VOWELS]
    last_sound = None
    hop = -1          # -1 means she is standing still
    cheer = 0         # frames of crowd cheering left
    notes = []        # the music notes floating up
    hand_shown = False

    def over_girl(position):
        x = position[0] - GIRL_POS[0]
        y = position[1] - GIRL_POS[1]
        return (0 <= x < girl.get_width() and 0 <= y < girl.get_height()
                and girl_mask.get_at((x, y)))

    def click_girl():
        """She hops, sings a random note, and the crowd cheers."""
        nonlocal hop, cheer, last_sound
        hop = 0
        cheer = CHEER_FRAMES
        if last_sound is not None:
            last_sound.fadeout(150)
        sound = random.choice(vowel_sounds)
        rate = 2 ** (random.choice(PITCH_SEMITONES) / 12)
        last_sound = make_pitched_sound(sound, rate)
        last_sound.play()
        for number, name in enumerate(NOTE_PICTURES):
            notes.append({"name": name, "x": NOTE_START[0] + number * 40 + random.randint(-8, 8),
                          "y": NOTE_START[1] + random.randint(-10, 10),
                          "sway": random.uniform(0, 6.28), "age": -random.randint(0, 12)})

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key in (pygame.K_UP, pygame.K_w):
                    selected = (selected - 1) % len(TITLE_BUTTONS)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected = (selected + 1) % len(TITLE_BUTTONS)
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    if selected == 0:
                        return True
                    set_hand_cursor(False)
                    hand_shown = False
                    if not open_tour(screen, images, clock):
                        return False

            elif event.type == pygame.MOUSEMOTION:
                for number, button in enumerate(TITLE_BUTTONS):
                    if button[2].collidepoint(event.pos):
                        selected = number

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if over_girl(event.pos):
                    click_girl()
                for number, button in enumerate(TITLE_BUTTONS):
                    if button[2].collidepoint(event.pos):
                        selected = number
                        if number == 0:
                            set_hand_cursor(False)
                            return True
                        set_hand_cursor(False)
                        hand_shown = False
                        if not open_tour(screen, images, clock):
                            return False

        # pointing hand over the buttons and over her
        mouse = pygame.mouse.get_pos()
        hand = over_girl(mouse) or any(b[2].collidepoint(mouse) for b in TITLE_BUTTONS)
        if hand != hand_shown:
            set_hand_cursor(hand)
            hand_shown = hand

        # background, then each crowd row bouncing on its own
        screen.blit(images["title_bg"], (0, 0))
        for row in crowd:
            row["frame"] += 2 if cheer > 0 else 1
            if row["frame"] >= row["length"]:
                row["frame"] = 0
                row["length"] = random_bounce_length(row["shortest"], row["longest"])
            height = row["height"] * (2 if cheer > 0 else 1)
            lift = round(height * math.sin(math.pi * row["frame"] / row["length"]))
            screen.blit(images[row["name"]], (0, -lift))
        if cheer > 0:
            cheer -= 1
        screen.blit(images["title_stage"], (0, 0))

        # her, hopping when clicked
        picture = girl
        feet = (GIRL_POS[0] + girl.get_width() // 2, GIRL_POS[1] + girl.get_height())
        lift = 0
        if hop >= 0:
            progress = hop / HOP_FRAMES
            lift = round(HOP_HEIGHT * 4 * progress * (1 - progress))
            if progress < 0.15 or progress > 0.85:
                squash = 0.94      # squashed when she pushes off and lands
            else:
                squash = 1.04      # stretched in the air
            picture = pygame.transform.smoothscale(
                girl, (round(girl.get_width() * (2 - squash)), round(girl.get_height() * squash)))
            hop += 1
            if hop >= HOP_FRAMES:
                hop = -1
        screen.blit(picture, picture.get_rect(midbottom=(feet[0], feet[1] - lift)))

        screen.blit(images["title_front"], (0, 0))

        # music notes drifting up and fading out
        for note in notes[:]:
            note["age"] += 1
            if note["age"] < 0:
                continue
            if note["age"] > 80:
                notes.remove(note)
                continue
            x = note["x"] + 14 * math.sin(note["sway"] + note["age"] / 10)
            y = note["y"] - note["age"] * 1.6
            picture = images[note["name"]]
            picture.set_alpha(max(0, 255 - note["age"] * 3))
            screen.blit(picture, (x, y))
            picture.set_alpha(255)

        for number, button in enumerate(TITLE_BUTTONS):
            name = button[0] + ("_hi" if number == selected else "")
            screen.blit(images[name], button[1])
        pygame.display.flip()
        clock.tick(FPS)


def main():
    pygame.init()
    pygame.mixer.init(frequency=44100, size=-16, channels=2)
    pygame.display.set_icon(pygame.image.load(asset("icon.png")))
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Vocal Pal 2000 DX")
    clock = pygame.time.Clock()
    images = load_images()
    sounds = None

    while True:
        start_music()
        if not show_title(screen, images, clock):
            break
        pygame.mixer.music.fadeout(MUSIC_FADE_MS)    # no music in the game itself
        pygame.mixer.music.stop()

        if sounds is None:
            # loading screen (only the first time)
            draw_part(screen, images, "background", SCREEN_CENTER)
            draw_part(screen, images, "loading", SCREEN_CENTER)
            pygame.display.flip()
            sounds = load_sounds()

        if not play_game(screen, images, clock, sounds):
            break

    pygame.quit()


def play_game(screen, images, clock, sounds):
    """The singing game. Returns True to go back to the title, False to quit."""
    breathe_sound = pygame.mixer.Sound(asset(BREATHE_FILE))
    inhale_sound = pygame.mixer.Sound(asset(BREATHE_FILE))
    inhale_sound.set_volume(INHALE_VOLUME)
    select_sound = pygame.mixer.Sound(asset(SELECT_FILE))

    state = "idle"          # idle, singing, or gasping
    scale_index = 0         # current scale
    note_keys = make_note_keys(SCALE_NAMES[scale_index])
    playing = None          # sound playing now
    input_source = "mouse"  # mouse or key
    held_key = None         # key being held
    vowel_index = 0
    vowel = VOWELS[vowel_index]
    pitch_step = SAMPLE_STEP
    handle_y = SLIDER_CENTER
    breath = MAX_BREATH
    gasp_timer = 0
    inhaling = False                 # holding space to breathe in
    frame = 0                        # frames since the game started
    idle_frames = INTRO_IDLE_FRAMES  # frames since the last click or key press
    blink_timer = 0         # frames left in blink
    next_blink = random.randint(MIN_BLINK_GAP, MAX_BLINK_GAP)

    pressed_a_key = False            # becomes True at the first note key
    space_tip_wanted = False         # the space tip is waiting for a quiet moment
    space_tip_left = 0               # frames left to show the space tip
    go_back = False

    running = True
    while running:
        # ----- input -----
        for event in pygame.event.get():
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN):
                idle_frames = 0

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if BACK_RECT.collidepoint(event.pos):
                    go_back = True
                    running = False
                elif BUTTON_RECT.collidepoint(event.pos):
                    # next vowel
                    vowel_index = (vowel_index + 1) % len(VOWELS)
                    vowel = VOWELS[vowel_index]
                    select_sound.play()
                    if state == "singing":      # switch mid-note
                        playing = change_sound(playing, sounds[vowel][pitch_step])
                elif SCALE_BUTTON_RECT.collidepoint(event.pos):
                    scale_index, note_keys = next_scale(scale_index)
                    select_sound.play()
                elif state == "idle" and SLIDER_ZONE.collidepoint(event.pos):
                    # start a note from the slider
                    state = "singing"
                    input_source = "mouse"
                    pitch_step = pitch_from_y(event.pos[1])
                    handle_y = y_from_pitch(pitch_step)
                    playing = change_sound(playing, sounds[vowel][pitch_step])

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if state == "singing" and input_source == "mouse":
                    pygame.mixer.fadeout(200)    # fade every channel, so no note can get stuck
                    playing = None
                    state = "idle"
                    handle_y = SLIDER_CENTER

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    go_back = True
                    running = False
                elif event.key in note_keys and state != "gasping":
                    # play a note
                    if not pressed_a_key:
                        pressed_a_key = True
                        space_tip_wanted = True
                    state = "singing"
                    input_source = "key"
                    held_key = event.key
                    pitch_step = note_keys[event.key]
                    handle_y = y_from_pitch(pitch_step)
                    playing = change_sound(playing, sounds[vowel][pitch_step])
                elif event.key == pygame.K_TAB:
                    scale_index, note_keys = next_scale(scale_index)
                    select_sound.play()
                elif event.key in VOWEL_KEYS:
                    # pick a vowel
                    vowel = VOWEL_KEYS[event.key]
                    vowel_index = VOWELS.index(vowel)
                    select_sound.play()
                    if state == "singing":
                        playing = change_sound(playing, sounds[vowel][pitch_step])

            elif event.type == pygame.KEYUP:
                if state == "singing" and input_source == "key" and event.key == held_key:
                    pygame.mixer.fadeout(200)    # fade every channel, so no note can get stuck
                    playing = None
                    state = "idle"
                    handle_y = SLIDER_CENTER

        # ----- update -----
        mouse_y = pygame.mouse.get_pos()[1]

        # holding space while resting breathes in faster
        space_held = pygame.key.get_pressed()[pygame.K_SPACE]
        was_inhaling = inhaling
        inhaling = state == "idle" and space_held and breath < MAX_BREATH
        if inhaling and not was_inhaling:
            inhale_sound.play()
        elif was_inhaling and not inhaling:
            inhale_sound.fadeout(150)

        if state == "idle":
            if inhaling:
                breath = min(MAX_BREATH, breath + INHALE_REFILL)
            else:
                breath = min(MAX_BREATH, breath + REFILL)

        elif state == "singing":
            # mouse height picks the note
            if input_source == "mouse":
                new_step = pitch_from_y(mouse_y)
                if new_step != pitch_step:
                    pitch_step = new_step
                    playing = change_sound(playing, sounds[vowel][pitch_step])
            handle_y = y_from_pitch(pitch_step)

            breath = breath - DRAIN
            if breath <= 0:
                playing.stop()
                playing = None
                breathe_sound.play()
                state = "gasping"
                gasp_timer = GASP_FRAMES
                handle_y = SLIDER_CENTER

        elif state == "gasping":
            gasp_timer = gasp_timer - 1
            breath = breath + MAX_BREATH / GASP_FRAMES
            if gasp_timer <= 0:
                breath = MAX_BREATH
                state = "idle"

        # ----- space tip -----
        # after the first note key, show the space tip once, in a quiet gap between tips
        if space_tip_wanted and tip_gap_frames_left(frame) >= TIP_SHOW and footer_shows_tips(state, breath, idle_frames):
            space_tip_wanted = False
            space_tip_left = TIP_SHOW
        if space_tip_left > 0:
            space_tip_left = space_tip_left - 1

        # ----- blinking -----
        if blink_timer > 0:
            blink_timer = blink_timer - 1
        else:
            next_blink = next_blink - 1
            if next_blink <= 0:
                blink_timer = BLINK_FRAMES
                next_blink = random.randint(MIN_BLINK_GAP, MAX_BLINK_GAP)

        # ----- draw -----
        draw_part(screen, images, "background", SCREEN_CENTER)
        draw_singer(screen, images, vowel, state, blink_timer > 0, breath, inhaling)
        draw_breath_bar(screen, images, breath)
        draw_slider(screen, images, handle_y, state, pitch_step)
        draw_key_caps(screen, images, note_keys)
        draw_part(screen, images, "button_" + vowel, BUTTON_RECT.center)
        draw_part(screen, images, "button_scale_" + SCALE_NAMES[scale_index],
                  SCALE_BUTTON_RECT.center)

        draw_footer(screen, images, state, breath, idle_frames, frame, space_tip_left)
        back_picture = "btn_back_hi" if BACK_RECT.collidepoint(pygame.mouse.get_pos()) else "btn_back"
        draw_part(screen, images, back_picture, (BACK_RECT.centerx, BACK_RECT.centery + 2))

        pygame.display.flip()
        clock.tick(FPS)
        frame += 1
        idle_frames += 1

    pygame.mixer.stop()      # silence any note or breath still sounding
    return go_back


if __name__ == "__main__":
    main()
