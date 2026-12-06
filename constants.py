"""Screen geometry, the game's colour tokens, and every tunable number.

Keeping the numbers here means the feel of the game can be retuned without
reading the simulation code. Colours are the "Deep Field" palette: warm ivory
line-art on graded deep space, with amber, cyan and coral carrying meaning.
"""

# --- Screen ---------------------------------------------------------------
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# --- Palette --------------------------------------------------------------
BG_TOP = (14, 22, 40)
BG_BOTTOM = (5, 8, 15)
INK = (238, 230, 214)      # ship, primary line-art, headings
AMBER = (233, 166, 63)     # score, medium rock, accents
CYAN = (118, 217, 210)     # shots, thrust, small rock
CORAL = (228, 98, 76)      # danger, lives lost, large rock
MUTED = (92, 108, 134)     # secondary text, frame
STAR = (156, 172, 198)     # starfield

TITLE = "DEEP FIELD"

# --- Ship -----------------------------------------------------------------
PLAYER_RADIUS = 15
PLAYER_TURN_SPEED = 300.0        # degrees per second
PLAYER_THRUST = 330.0            # pixels per second squared
PLAYER_REVERSE_SCALE = 0.55
PLAYER_MAX_SPEED = 430.0
PLAYER_DRAG = 0.35               # velocity retained per second at rest
PLAYER_SHOOT_SPEED = 620.0
PLAYER_SHOOT_COOLDOWN = 0.16     # seconds
PLAYER_INVULN = 2.4              # seconds of invulnerability after respawn
PLAYER_START_LIVES = 3
MAX_SHOTS = 6

# --- Rocks ----------------------------------------------------------------
ASTEROID_MIN_RADIUS = 18
ASTEROID_KINDS = 3
ASTEROID_MAX_RADIUS = ASTEROID_MIN_RADIUS * ASTEROID_KINDS
ASTEROID_SPEED_MIN = 42.0
ASTEROID_SPEED_MAX = 112.0
ASTEROID_SPIN_MAX = 34.0         # degrees per second
SPLIT_SPREAD = (20.0, 52.0)      # random deflection range, degrees
SPLIT_SPEEDUP = 1.22

# --- Wave pacing ----------------------------------------------------------
WAVE_START_COUNT = 4
WAVE_SPAWN_RATE = 1.5            # seconds between edge spawns, wave 1
WAVE_SPAWN_RATE_MIN = 0.5
WAVE_SPAWN_STEP = 0.12           # seconds shaved off per wave
WAVE_CLEAR_DELAY = 1.6           # pause before the next wave

# --- Scoring --------------------------------------------------------------
SCORE_BY_KIND = {1: 100, 2: 50, 3: 20}   # kind 1 = smallest rock
WAVE_CLEAR_BONUS = 250

# --- Shot -----------------------------------------------------------------
SHOT_RADIUS = 3
SHOT_LIFETIME = 1.05

# --- Fonts ----------------------------------------------------------------
FONT_DISPLAY = "Marcellus-Regular.ttf"
FONT_MONO = "JetBrainsMono.ttf"
