import math
from .display import pixels

EFFECTS = (
    ("Levels", "00df91 ffc133 ff4058"),
    ("Mirror", "00deff 7764ff ff48bb"),
    ("Wave", "1666ff 12dbfc eaffff"),
    ("Orbit", "ff347d ff7e32 ffed84"),
    ("Rain", "104bac 00e69d c8ffdc"),
    ("Pulse", "6e30f7 f53dca ffd7fc"),
    ("K.I.T.T.", "380303 ff1006 ffa12e"),
)

KITT = 6
# Eight samples per second. Short attacks, decays and gaps suggest syllables.
SPEECH = (
    4, 3, 1, 2, 5, 4, 2, 0, 0, 3, 2, 4, 3, 1, 0, 0,
    0, 2, 4, 2, 1, 3, 5, 3, 2, 0, 2, 3, 1, 0, 0, 0,
    1, 4, 3, 5, 4, 2, 0, 3, 2, 1, 0, 0, 0, 0, 1, 3,
)


def voice_panel(grid, tick, sound):
    level = SPEECH[tick % len(SPEECH)] if sound is None else round(sound * 5)
    for y, color in ((2, 3), (5, 3), (10, 2), (13, 2)):
        for row in grid[y:y+2]:
            row[0] = row[15] = color
    for y, color in ((11, 1), (13, 3), (15, 1)):
        grid[y][5:11] = [color] * 6
    # Mirror each pair about the horizontal midline of the voice display.
    for distance in range(5):
        for y in (4 - distance, 5 + distance):
            grid[y][6:10] = [2 if distance < level else 1] * 4
            if distance < 3:
                color = 2 if distance < level - 2 else 1
                grid[y][2:5] = grid[y][11:14] = [color] * 3


def motion_frame(index, tick, colors=None, sound=None):
    """Optional normalized sound level controls amplitude. None uses the original animation."""
    palette = [list(bytes.fromhex(c.lstrip("#"))) for c in (colors or EFFECTS[index][1].split())]
    grid = [[0] * 16 for _ in range(16)]
    if index == KITT:
        voice_panel(grid, tick, sound)
        return pixels(grid, palette)
    if sound == 0:
        return pixels(grid, palette)
    amplitude = 1 if sound is None else sound
    t = tick * 0.39
    for x in range(16):
        level = round(8 + 4 * math.sin(x * 1.3 + t) + 3 * math.cos(.6 * x - t * 1.8))
        if sound is not None:
            level = round(amplitude * (8 + level / 2))
        for y in range(16):
            u, v = x - 7.5, y - 7.5
            r = math.hypot(u, v)
            color = 0
            if index == 0 and y >= 16 - level:
                color = 3 if y < 5 else 2 if y < 9 else 1
            elif index == 1 and abs(v) < level / 2:
                color = 1 if abs(v) < 2 else 2 if abs(v) < 4 else 3
            elif index == 2:
                delta = abs(v - amplitude * (4 * math.sin(x * .6 + t) + 2 * math.cos(x * .95 - t)))
                color = 3 if delta < .7 else 2 if delta < 1.5 else 1 if delta < 2.5 else 0
            elif index == 3 and 3.6 * amplitude < r < 6.7 * amplitude:
                color = int((math.atan2(v, u) - t) * 1.91 % 4)
            elif index == 4 and y >= 16 - round(amplitude * 16):
                gap = (x * 7 + x * x * 3 + tick * (1 + x % 2) - y) % 21
                color = 3 if gap == 0 else 2 if gap < 4 else 1 if gap < 8 else 0
            elif index == 5 and (sound is None or r <= amplitude * 11):
                color = int((r - tick * .6) % 5)
                if color > 3:
                    color = 0
            grid[y][x] = color
    return pixels(grid, palette)
