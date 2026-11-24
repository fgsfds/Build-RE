# Copyright (C) 2010-2019 EDuke32 developers and contributors
# Copyright (C) 2019 sirlemonhead, Nuke.YKT
# Derived from PCExhumed menu.cpp, GPL-2.0; see licenses/GPL-2.0.txt.
# PowerSlave-RE modifications (2026-11-24): typed DOS map record serialization.
"""Typed map initializers, with no original executable input.

Plaques: x, y, two tile frames, then a text frame (tile, dx, dy).
Fire styles: four (tile, dx, dy) frames. Level fires: count, three (type, x, y).
Pinned source: NBlood 497385d64b97f4fd13b6efb3929df0f2ab3adc87.
"""
from struct import pack

MapLevelOffsets = (
    (0,),
    (50,),
    (10,),
    (20,),
    (0,),
    (45,),
    (-20,),
    (20,),
    (5,),
    (0,),
    (-10,),
    (10,),
    (30,),
    (-20,),
    (0,),
    (20,),
    (0,),
    (0,),
    (0,),
    (0,),
)

mapNamePlaques = (
    (100, 170, 3376, 0, 0, 3377, 0, 0, 3411, 18, 6),
    (230, 10, 3378, 0, 0, 3379, 0, 0, 3414, 18, 6),
    (180, 125, 3380, 0, 0, 3381, 0, 0, 3417, 18, 6),
    (10, 95, 3382, 0, 0, 3383, 0, 0, 3420, 18, 6),
    (210, 160, 3384, 0, 0, 3385, 0, 0, 3423, 18, 6),
    (10, 110, 3371, 0, 0, 3386, 0, 0, 3426, 18, 6),
    (10, 50, 3387, 0, 0, 3388, 0, 0, 3429, 18, 6),
    (140, 0, 3389, 0, 0, 3390, 0, 0, 3432, 18, 6),
    (30, 20, 3391, 0, 0, 3392, 0, 0, 3435, 18, 6),
    (200, 150, 3409, 0, 0, 3410, 0, 0, 3418, 20, 4),
    (145, 170, 3393, 0, 0, 3394, 0, 0, 3438, 18, 6),
    (80, 80, 3395, 0, 0, 3396, 0, 0, 3441, 18, 6),
    (15, 0, 3397, 0, 0, 3398, 0, 0, 3444, 18, 5),
    (220, 35, 3399, 0, 0, 3400, 0, 0, 3447, 18, 6),
    (190, 40, 3401, 0, 0, 3402, 0, 0, 3450, 18, 6),
    (20, 130, 3403, 0, 0, 3404, 0, 0, 3453, 19, 6),
    (220, 160, 3405, 0, 0, 3406, 0, 0, 3456, 18, 6),
    (20, 10, 3407, 0, 0, 3408, 0, 0, 3459, 18, 6),
    (200, 10, 3412, 0, 0, 3413, 0, 0, 3419, 18, 5),
    (20, 10, 3415, 0, 0, 3416, 0, 0, 3421, 19, 4),
)

FireTiles = (
    (3484, 0, 3, 3485, 0, 0, 3486, 0, 3, 3487, 0, 0),
    (3488, 1, 0, 3489, 1, 0, 3490, 0, 1, 3491, 1, 1),
    (3492, 1, 2, 3493, 1, 0, 3494, 1, 2, 3495, 1, 0),
)

MapLevelFires = (
    (3, 0, 107, 95, 1, 58, 140, 2, 28, 38),
    (3, 2, 240, 0, 0, 237, 32, 1, 200, 30),
    (2, 2, 250, 57, 0, 250, 43, 2, 200, 70),
    (2, 1, 82, 59, 2, 84, 16, 0, 10, 95),
    (2, 2, 237, 50, 1, 215, 42, 1, 210, 50),
    (3, 0, 40, 7, 1, 75, 6, 2, 100, 10),
    (3, 0, 58, 61, 1, 85, 80, 2, 111, 63),
    (3, 0, 260, 65, 1, 228, 0, 2, 259, 15),
    (2, 0, 81, 38, 2, 58, 38, 2, 30, 20),
    (3, 0, 259, 49, 1, 248, 76, 2, 290, 65),
    (3, 2, 227, 66, 0, 224, 98, 1, 277, 30),
    (2, 0, 100, 10, 2, 48, 76, 2, 80, 80),
    (3, 0, 17, 2, 1, 29, 49, 2, 53, 28),
    (3, 0, 266, 42, 1, 283, 99, 2, 243, 108),
    (2, 0, 238, 19, 2, 240, 92, 2, 190, 40),
    (2, 0, 27, 0, 1, 70, 40, 0, 20, 130),
    (3, 0, 275, 65, 1, 235, 8, 2, 274, 6),
    (3, 0, 75, 45, 1, 152, 105, 2, 24, 68),
    (3, 0, 290, 25, 1, 225, 63, 2, 260, 110),
    (0, 1, 20, 10, 1, 20, 10, 1, 20, 10),
)

def packed_records():
    result = pack("<20b", *(row[0] for row in MapLevelOffsets))
    for row in mapNamePlaques:
        result += pack("<11h", *row)
    for row in FireTiles:
        result += pack("<12h", *row)
    for row in MapLevelFires:
        result += pack("<10h", *row)
    return result


def gas_source():
    lines = ["# Typed DrawTheMap records; see tools/map_menu_data.py and its GPL notice."]
    for name, rows, directive in (("MapLevelOffsets", MapLevelOffsets, ".byte"),
                                   ("mapNamePlaques", mapNamePlaques, ".short"),
                                   ("FireTiles", FireTiles, ".short"),
                                   ("MapLevelFires", MapLevelFires, ".short")):
        lines.append(name + ":")
        for row in rows:
            lines.append("    " + directive + " " + ", ".join(map(str, row)))
    return "\n".join(lines) + "\n"
