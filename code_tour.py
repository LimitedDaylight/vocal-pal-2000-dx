# The Code Tour: the game explains its own code.
# Each slide shows real lines read live from the game's own file, highlights
# the important ones, and the character explains the idea.

import array
import math
import random
import re

import pygame

# ---------- The slides ----------
# concept:   label at the top
# find:      text on the first line to show
# lines:     how many lines to show
# highlight: lines containing these words glow
# say:       what she says
SLIDES = [
    {
        "concept": "VARIABLES AND CONSTANTS",
        "find": "WIDTH = 800",
        "lines": 6,
        "highlight": ["WIDTH", "HEIGHT", "FPS"],
        "say": ("Hi, I'm Vocal Pal, your legally distinct singing friend! These three lines "
                "are variables, names that hold a value. `WIDTH` is `800` and `HEIGHT` is "
                "`600`: that's my window size in pixels. `FPS` is `60`: the game redraws me "
                "`60` times a second. I wrote them in caps so I remember not to touch them."),
    },
    {
        "concept": "IMPORTS AND RANDOM",
        "find": "import array",
        "lines": 7,
        "highlight": ["random", "pygame"],
        "say": ("Python can't do everything alone, so we `import` tools! `pygame` gives me my "
                "window, pictures and sound. `random` is how I blink and shake. There's so "
                "many crammed in here, I lose track! I think `array` bends my notes, `math` "
                "makes my footer pulse, and `os` and `sys` find my files."),
    },
    {
        "concept": "NUMBERS: CASTING",
        "find": "new_frames = int(frames / rate)",
        "lines": 4,
        "highlight": ["int"],
        "say": ("Dividing can give me a decimal, like 1234.6. But a sound can't have 0.6 of a "
                "piece! So `int()` chops off the decimal and leaves a whole number. That's "
                "called casting."),
    },
    {
        "concept": "NUMBERS: COMPARISONS",
        "find": "breath = breath - DRAIN",
        "lines": 7,
        "highlight": ["~<= 0"],
        "say": ("My breath drops a little every frame. Then I ask a yes-or-no question: is "
                "`breath <= 0`? That means less than or equal to. If yes, I stop singing and "
                "gasp. `==` means equal to, and `>` means greater than."),
    },
    {
        "concept": "NUMBERS: MODULO",
        "find": "def next_scale",
        "lines": 4,
        "highlight": ["len"],
        "say": ("`%` is modulo: it's the remainder after dividing. I have 5 scales, numbered "
                "0 to 4. Each TAB adds 1, but `5 % 5` is 0, so after the last scale it loops "
                "back to the first."),
    },
    {
        "concept": "RANDOM",
        "find": "shake_x, shake_y = 0, 0",
        "lines": 5,
        "highlight": ["random"],
        "say": ("`random.randint(-3, 3)` picks a surprise whole number from -3 to 3. When I "
                "gasp, I use it to nudge my face a few pixels every frame, so I shake! "
                "Blinking works the same way: the wait between my blinks is random, so I act "
                "slightly less like a bargain-bin mascot."),
    },
    {
        "concept": "LISTS",
        "find": "VOWELS = [",
        "lines": 1,
        "more": [("vowel_index = 0", 2)],
        "highlight": ["VOWELS"],
        "say": ("I don't want to brag, but I've got quite the range of vowels! `VOWELS` is a "
                "list, holding everything in order. Mine holds all FIVE vowels I can sing: "
                "ah, eh, ee, oh, oo. Each item has a number, starting at 0, so `VOWELS[0]` is "
                "ah and `VOWELS[2]` is ee. Clicking the vowel button adds 1, moving me to the "
                "next one."),
    },
    {
        "concept": "FOR LOOPS",
        "find": "PITCH_SEMITONES = []",
        "lines": 3,
        "highlight": ["range"],
        "say": ("A `for` loop repeats a job. `range(17)` counts 0 to 16, and each time it "
                "works out a note and `append`s it to the list. 17 loops later, I've got a "
                "full 17-note range. Some singers charge extra for that."),
    },
    {
        "concept": "FUNCTIONS",
        "find": "def draw_singer",
        "lines": 2,
        "more": [('draw_part(screen, images, "hair_tail_left", center)', 3)],
        "highlight": ["draw_singer"],
        "say": ("A function is a named set of steps. This one is `draw_singer`, and it's "
                "drawing yours truly, down here! The names in the brackets are parameters, "
                "the things it needs to know, like which vowel I'm singing."),
    },
    {
        "concept": "FUNCTIONS: RETURN",
        "find": "def pitch_from_y",
        "lines": 5,
        "highlight": ["def", "return"],
        "say": ("Some functions give something back. This one takes in `y`, how high the "
                "mouse is, and `return` hands back a note number. It doesn't print or draw "
                "anything, it just sends that number back so the game knows which note I "
                "should sing. Mouse up, and I sing higher!"),
    },
    {
        "concept": "DICTIONARIES",
        "find": "VOWEL_KEYS = {",
        "lines": 7,
        "more": [("vowel = VOWEL_KEYS[event.key]", 1)],
        "highlight": ["~K_1", "~VOWEL_KEYS["],
        "say": ("A dictionary matches keys to values, like a real dictionary matches words to "
                "meanings. Here, the key is a number key and the value is a vowel. Press 1 "
                "and I look up `K_1`, find `\"ah\"`, and sing it. `pygame.K_1` is just pygame's "
                "name for the 1 key."),
    },
    {
        "concept": "BUILDING DICTIONARIES",
        "find": "images = {}",
        "lines": 4,
        "highlight": ["~images = {}", "~images[name]"],
        "say": ("You can build a dictionary from nothing. `images` starts out empty: `{}`. "
                "Then a `for` loop adds one entry for each picture, with the name as the key "
                "and the loaded picture as the value. By the end, the game can look up any of "
                "my pictures by name!"),
    },
    {
        "concept": "NESTED DATA",
        "find": "versions = []",
        "lines": 1,
        "more": [("sounds[vowel] = versions", 1),
                 ("playing = change_sound(playing, sounds[vowel][pitch_step])", 1)],
        "highlight": ["~versions = []", "~sounds[vowel] = versions", "~sounds[vowel][pitch_step]"],
        "say": ("Nested means data inside data. `sounds` is a dictionary: each vowel is a "
                "key, and its value is a whole list of 17 notes. So "
                "`sounds[vowel][pitch_step]` picks my vowel first, then the note. 5 vowels "
                "times 17 notes is 85 sounds, all made from just 5 recordings!"),
    },
    {
        "concept": "ELIF, AND, OR, NOT",
        "find": "if state == \"gasping\" or",
        "lines": 10,
        "highlight": ["~gasping\" or", "elif", "else", "~is not None"],
        "say": ("The footer decides which message to show by asking questions in order. "
                "First: am I gasping `or` am I singing `and` low on breath? If the answer "
                "is no, `elif` asks the next question. If every answer is no, `else` "
                "takes over. `and` needs both sides to be true, `or` needs just one, and "
                "`not` flips a yes into a no."),
    },
    {
        "concept": "YOUR FIRST PROGRAM",
        "find": "if __name__ == \"__main__\":",
        "lines": 2,
        "highlight": ["__name__", "~main()"],
        "say": ("That's pretty much it! Now back to the beginning! When you open this "
                "file, the game starts at `main()`, and `main()` runs everything you "
                "just saw. Now, let's go sing something! Don't worry, I'll carry the "
                "whole show. You just press the keys."),
    },
]

# ---------- Look ----------
TEXT_SPEED = 0.6                 # letters per frame
BLIP_EVERY = 2                   # play a blip every this many letters
BLIP_SECONDS = 0.07              # length of one blip
BLIP_PITCHES = [-3, -1, 0, 2, 4]  # blips vary a little in pitch (semitones)
BLIP_VOLUME = 0.5
MOUTH_FRAMES = 5                 # frames each mouth shape stays
CODE_POS = (40, 122)
CODE_MAX_WIDTH = 690            # code wider than this uses the smaller font
LINE_HEIGHT = 20
LINE_GAP = 24                    # space between lines of speech
MAX_SPEECH_LINES = 6
GUTTER = 44
BUBBLE_RECT = pygame.Rect(238, 372, 516, 168)
FACE_SPOT = (30, 366)
FACE_CROP = pygame.Rect(205, 95, 390, 390)
FACE_SIZE = 164

KEYWORDS = {
    "def", "return", "if", "elif", "else", "for", "while", "in", "import",
    "from", "and", "or", "not", "break", "continue", "True", "False", "None",
    "class", "with", "as", "pass",
}
TOKENS = re.compile(r"(#.*$)|(\"[^\"]*\"|'[^']*')|(\b\d+(?:\.\d+)?\b)|(\b[A-Za-z_]\w*\b)|(.)")
COLOR_PLAIN = (225, 235, 255)
COLOR_COMMENT = (110, 200, 120)
COLOR_STRING = (255, 170, 90)
COLOR_NUMBER = (255, 215, 120)
COLOR_KEYWORD = (110, 190, 255)
COLOR_NUMBERS_GUTTER = (110, 130, 170)
COLOR_CODE_WORD = (255, 215, 90)     # code words in her speech, same yellow as the glowing lines


def make_blips(sound, make_pitched_sound):
    """Short talking blips cut from the middle of a vowel sound."""
    frequency, sample_format, channels = pygame.mixer.get_init()
    if sample_format != -16:
        return []
    samples = array.array("h")
    samples.frombytes(sound.get_raw())
    frames = len(samples) // channels
    length = int(BLIP_SECONDS * frequency)
    start = max(0, int(frames * 0.35))
    length = min(length, frames - start)

    blip = array.array("h")
    for i in range(length):
        # quick fade in and fade out so the blip does not click
        fade = min(1.0, i / (0.01 * frequency), (length - i) / (0.025 * frequency))
        for c in range(channels):
            blip.append(int(samples[(start + i) * channels + c] * fade))
    base = pygame.mixer.Sound(buffer=blip.tobytes())

    blips = []
    for semitones in BLIP_PITCHES:
        version = make_pitched_sound(base, 2 ** (semitones / 12))
        version.set_volume(BLIP_VOLUME)
        blips.append(version)
    return blips


def make_fonts():
    code = pygame.font.SysFont("consolas,couriernew,dejavusansmono,monospace", 15)
    code_small = pygame.font.SysFont("consolas,couriernew,dejavusansmono,monospace", 13)
    words = pygame.font.SysFont("trebuchetms,verdana,arial,dejavusans", 19, bold=True)
    words_small = pygame.font.SysFont("trebuchetms,verdana,arial,dejavusans", 16, bold=True)
    small = pygame.font.SysFont("trebuchetms,verdana,arial,dejavusans", 14, bold=True)
    return code, code_small, words, words_small, small


def read_source(path):
    """All the lines of the game's own file."""
    with open(path, encoding="utf-8") as file:
        return file.read().splitlines()


def find_rows(source, find, count):
    """Rows of (line number, text) starting at the first line containing `find`."""
    for index, line in enumerate(source):
        if find in line:
            return [(index + 1 + n, text) for n, text in enumerate(source[index:index + count])]
    return [(1, "(could not find: " + find + ")")]


def find_chunk(source, slide):
    """All rows for one slide. Extra chunks ("more") are joined with a gap row."""
    rows = find_rows(source, slide["find"], slide["lines"])
    for find, count in slide.get("more", []):
        rows.append((None, "..."))
        rows += find_rows(source, find, count)
    return rows


def is_highlighted(line, slide):
    for word in slide["highlight"]:
        if word.startswith("~"):            # "~text" matches plain text, symbols included
            if word[1:] in line:
                return True
        elif re.search(r"\b" + re.escape(word) + r"\b", line):
            return True
    return False


def draw_code_line(screen, font, line, x, y):
    """Draw one line of code in colors."""
    for match in TOKENS.finditer(line):
        text = match.group(0)
        if match.group(1):
            color = COLOR_COMMENT
        elif match.group(2):
            color = COLOR_STRING
        elif match.group(3):
            color = COLOR_NUMBER
        elif match.group(4) and text in KEYWORDS:
            color = COLOR_KEYWORD
        else:
            color = COLOR_PLAIN
        screen.blit(font.render(text, True, color), (x, y))
        x += font.size(text)[0]


def draw_code(screen, font, rows, slide, frame):
    glow = 40 + 30 * math.sin(frame * 0.08)
    for row, (number, line) in enumerate(rows):
        y = CODE_POS[1] + row * LINE_HEIGHT
        if number is not None and is_highlighted(line, slide):
            bar = pygame.Surface((716, LINE_HEIGHT), pygame.SRCALPHA)
            bar.fill((255, 220, 80, int(glow)))
            screen.blit(bar, (CODE_POS[0] - 6, y))
        if number is not None:
            label = font.render(str(number), True, COLOR_NUMBERS_GUTTER)
            screen.blit(label, (CODE_POS[0] + GUTTER - 10 - label.get_width(), y))
        draw_code_line(screen, font, line, CODE_POS[0] + GUTTER, y)


def wrap(font, text, width):
    """Split text into lines that fit the width."""
    lines = []
    current = ""
    for word in text.split(" "):
        trial = (current + " " + word).strip()
        if font.size(trial)[0] <= width:
            current = trial
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def parse_say(markup):
    """Split speech into plain text and a True/False per letter.
    Words wrapped in `backticks` are code words and get colored."""
    text = ""
    flags = []
    is_code = False
    for letter in markup:
        if letter == "`":
            is_code = not is_code
        else:
            text += letter
            flags.append(is_code)
    return text, flags


def draw_bubble_text(screen, font, text, flags, shown):
    """Draw the first `shown` letters of her speech."""
    y = BUBBLE_RECT.top + 12
    used = 0
    for line in wrap(font, text, BUBBLE_RECT.width - 36):
        x = BUBBLE_RECT.left + 18
        visible = line[:max(0, shown - used)]
        start = 0
        while start < len(visible):
            # draw a run of letters that share one color
            code = flags[used + start]
            end = start
            while end < len(visible) and flags[used + end] == code:
                end += 1
            part = visible[start:end]
            color = COLOR_CODE_WORD if code else (255, 255, 255)
            screen.blit(font.render(part, True, (5, 30, 100)), (x + 1, y + 2))
            screen.blit(font.render(part, True, color), (x, y))
            x += font.size(part)[0]
            start = end
        used += len(line) + 1
        y += LINE_GAP


def draw_badge(screen, font, text, x, y):
    label = font.render(text, True, (255, 255, 255))
    rect = pygame.Rect(x, y, label.get_width() + 28, 26)
    pygame.draw.rect(screen, (190, 80, 10), rect.move(0, 2), border_radius=13)
    pygame.draw.rect(screen, (255, 150, 40), rect, border_radius=13)
    pygame.draw.rect(screen, (255, 255, 255), rect, width=2, border_radius=13)
    screen.blit(label, (rect.left + 14, rect.top + 4))


def draw_face(screen, images, draw_singer, breath, vowel, talking, blinking):
    """Her head, shrunk to fit the little picture frame."""
    canvas = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    state = "singing" if talking else "idle"
    draw_singer(canvas, images, vowel, state, blinking, breath, False)
    head = canvas.subsurface(FACE_CROP)
    screen.blit(pygame.transform.smoothscale(head, (FACE_SIZE, FACE_SIZE)), FACE_SPOT)


def run_tour(screen, images, clock, draw_singer, source_path, breath, vowels, voice, make_pitched_sound):
    """Run the tour. Returns False if the window was closed."""
    code_big, code_small, words_big, words_small, small_font = make_fonts()
    source = read_source(source_path)
    blips = make_blips(voice, make_pitched_sound)

    slide_number = 0
    typed = 0.0
    frame = 0
    vowel = vowels[0]
    blink_timer = 0

    while True:
        slide = SLIDES[slide_number]
        say, say_flags = parse_say(slide["say"])
        # use the smaller font if the speech would not fit in the bubble
        words_font = words_big
        if len(wrap(words_big, say, BUBBLE_RECT.width - 36)) > MAX_SPEECH_LINES:
            words_font = words_small

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            go_next = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return True
                elif event.key in (pygame.K_RIGHT, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    go_next = True
                elif event.key == pygame.K_LEFT and slide_number > 0:
                    slide_number -= 1
                    typed = 0.0
                    continue
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                go_next = True

            if go_next:
                if typed < len(say):
                    typed = len(say)            # finish the sentence first
                elif slide_number < len(SLIDES) - 1:
                    slide_number += 1
                    typed = 0.0
                else:
                    return True                 # last slide: back to the title

        # ----- update -----
        talking = typed < len(say)
        if talking:
            before = int(typed)
            typed += TEXT_SPEED
            after = min(int(typed), len(say))
            # blip when a new letter appears (not on spaces)
            if blips and after > before and after % BLIP_EVERY == 0 and say[after - 1] != " ":
                random.choice(blips).play()
            if frame % MOUTH_FRAMES == 0:
                vowel = random.choice(vowels)
        if blink_timer > 0:
            blink_timer -= 1
        elif random.random() < 0.01:
            blink_timer = 8

        # ----- draw -----
        screen.blit(images["tour_bg"], (0, 0))
        rows = find_chunk(source, slide)
        code_font = code_big
        if any(code_big.size(text)[0] > CODE_MAX_WIDTH for _, text in rows):
            code_font = code_small
        draw_badge(screen, small_font, slide["concept"], 28, 78)
        counter = small_font.render(
            str(slide_number + 1) + " / " + str(len(SLIDES)), True, (255, 255, 255))
        screen.blit(counter, (772 - counter.get_width(), 83))
        draw_code(screen, code_font, rows, slide, frame)
        draw_face(screen, images, draw_singer, breath, vowel, talking, blink_timer > 0)
        draw_bubble_text(screen, words_font, say, say_flags, int(typed))

        hint = small_font.render(
            "ENTER or RIGHT: next     LEFT: back     ESC: leave", True, (190, 215, 255))
        screen.blit(hint, (400 - hint.get_width() // 2, 574))

        pygame.display.flip()
        clock.tick(60)
        frame += 1
