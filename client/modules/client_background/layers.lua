-- The login screen (Jay, 2026-12-08: "i think the login screen would look better drawn in tibia pixel art"; on this
-- loop: "yes that looks right, put that one in the client"): his pixel-art video from Grok exactly as made, full
-- colour, 133 frames at 24 a second; tools/make_login_loop.py only blends the last half second into the first, and
-- `make_login_loop.py --install` writes the frames (img/loop000.png ...) into the installed client; they are not in git.
-- Positions are pixels of the 1920x1080 picture. LAYERS is back to front.
LAYERS = {
  { kind = 'frames', img = 'loop', digits = 3, smooth = true, keep = true, x = 0, y = 0, w = 1920, h = 1080, frames = 133, fps = 24 },
  { kind = 'pulse', img = 'logoglow', x = 62, y = 15, w = 953, h = 172, lo = 0.12, hi = 1.0, power = 1.0, clock = 'shared', period = 0, grow = 0, cx = 0, cy = 0 },
  { kind = 'static', img = 'logo', x = 65, y = 17, w = 948, h = 155 },
}
ROCKS = {}
SMOKE = {}
RINGS = {}
CRYSTAL = { 0, 0 }
