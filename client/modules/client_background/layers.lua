-- The login screen (Jay, 2026-12-08: "i think the login screen would look better drawn in tibia pixel art"): his
-- pixel-art video, made into a true pixel-art loop by tools/make_login_pixel_loop.py (640x360 shown at 3x, one
-- palette, 67 frames at 12 a second). Positions are pixels of the 1920x1080 picture. LAYERS is back to front.
LAYERS = {
  { kind = 'frames', img = 'loop', x = 0, y = 0, w = 1920, h = 1080, frames = 67, fps = 12 },
  { kind = 'pulse', img = 'logoglow', x = 62, y = 15, w = 953, h = 172, lo = 0.12, hi = 1.0, power = 1.0, clock = 'shared', period = 0, grow = 0, cx = 0, cy = 0 },
  { kind = 'static', img = 'logo', x = 65, y = 17, w = 948, h = 155 },
}
ROCKS = {}
SMOKE = {}
RINGS = {}
CRYSTAL = { 0, 0 }
