import math
from .display import pixels

EFFECTS = (
    ("Levels", "00df91 ffc133 ff4058"),
    ("Mirror", "00deff 7764ff ff48bb"),
    ("Wave", "1666ff 12dbfc eaffff"),
    ("Orbit", "ff347d ff7e32 ffed84"),
    ("Rain", "104bac 00e69d c8ffdc"),
    ("Pulse", "6e30f7 f53dca ffd7fc"),
)


def motion_frame(index, tick):
    """Independent pixel motion, driven only by the local clock."""
    palette = [[0, 0, 0]] + [list(bytes.fromhex(c)) for c in EFFECTS[index][1].split()]
    grid = [[0] * 16 for _ in range(16)]
    t = tick * 0.39
    for x in range(16):
        level = round(8 + 4 * math.sin(x * 1.3 + t) + 3 * math.cos(.6 * x - t * 1.8))
        for y in range(16):
            u, v = x - 7.5, y - 7.5
            r = math.hypot(u, v)
            color = 0
            if index == 0 and y >= 16 - level:
                color = 3 if y < 5 else 2 if y < 9 else 1
            elif index == 1 and abs(v) < level / 2:
                color = 1 if abs(v) < 2 else 2 if abs(v) < 4 else 3
            elif index == 2:
                delta = abs(v - 4 * math.sin(x * .6 + t) - 2 * math.cos(x * .95 - t))
                color = 3 if delta < .7 else 2 if delta < 1.5 else 1 if delta < 2.5 else 0
            elif index == 3 and 3.6 < r < 6.7:
                color = int((math.atan2(v, u) - t) * 1.91 % 4)
            elif index == 4:
                gap = (x * 7 + x * x * 3 + tick * (1 + x % 2) - y) % 21
                color = 3 if gap == 0 else 2 if gap < 4 else 1 if gap < 8 else 0
            elif index == 5:
                color = int((r - tick * .6) % 5)
                if color > 3:
                    color = 0
            grid[y][x] = color
    return pixels(grid, palette)
