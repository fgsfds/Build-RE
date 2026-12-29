/* Restored from the original Deer RDH.EXE instructions. See docs/RDH.md. */
#include "HUNT.H"
#include "WALL.H"

extern unsigned char gotpic[1152];
extern unsigned char *palookup[256];
extern long frameplace;
extern long ylookup[], windowx1, windowx2, windowy1, windowy2;
extern long numframes;

void draw_rooms(long, long, long, short, long, short);
#pragma aux draw_rooms parm routine [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx]
void animate_sprites(long, long, short, long);
#pragma aux animate_sprites modify exact [eax ebx ecx edx]
void draw_masks(void);
#pragma aux draw_masks modify exact [eax ebx ecx edx]
long mirror_abs(long);
#pragma aux mirror_abs = "test eax,eax" "jns abs_done" "neg eax" "abs_done:" parm nomemory [eax] value [eax] modify exact [eax];
long mirror_scale(long, long, long);
#pragma aux mirror_scale = "imul edx" "idiv ecx" parm nomemory [eax][edx][ecx] value [eax] modify exact [eax edx];

void render_hunt_mirrors(long x, long y, long z, short horizon, short angle, long smoothratio)
{
    /* Keeping bottom before the distance locals reproduces the camera
     * and row-distance slots in Watcom's frame. */
    long i, selected, bottom;
    long distance, d, center, top;
    long upper_shade, lower_shade, warp, pixel;
    unsigned char *upper, *lower, *upper_palette, *lower_palette, old_upper;

    if ((gotpic[7059 >> 3] & 8) <= 0)
        return;

    /* Pick the nearest mirror wall by Manhattan distance. */
    selected = 0;
    distance = 0x7fffffff;
    for (i = mirror_count - 1; i >= 0; i--) {
        d = mirror_abs(walls[sectors[mirror_sectors[i]].wallptr].x - x);
        d = mirror_abs(walls[sectors[mirror_sectors[i]].wallptr].y - y) + d;
        if (d < distance) {
            distance = d;
            selected = i;
        }
    }

    draw_rooms(x, y, 2 * sectors[mirror_sectors[selected]].floorz - z, angle, 201 - horizon,
               mirror_sectors[selected]);
    animate_sprites(x, y, angle, smoothratio);
    draw_masks();

    /* Swap rows from opposite ends of the window. Shade by distance from the horizon. */
    center =
        mirror_scale(horizon - 100, windowx2 - windowx1, 320) + ((windowy1 + windowy2) >> 1);
    top = windowy1;
    bottom = windowy2;
    for (; top < bottom; top++, bottom--) {
        /* Each row uses its own read of the Build page address. */
        const volatile long *page = &frameplace;

        upper = (unsigned char *)(*page + ylookup[top]);
        lower = (unsigned char *)(*page + ylookup[bottom]);
        upper_palette = palookup[2];
        upper_shade =
            (mirror_abs(top - center) >> 2) < 31 ? (mirror_abs(top - center) >> 2) : 31;
        upper_palette += (upper_shade << 8);
        lower_palette = palookup[2];
        lower_shade =
            (mirror_abs(bottom - center) >> 2) < 31 ? (mirror_abs(bottom - center) >> 2) : 31;
        lower_palette += (lower_shade << 8);
        /* Build increments numframes in nextpage(). Read it once per phase. */
        {
            const volatile long *frame_count = &numframes;
            unsigned forward_phase = (unsigned)bottom + *frame_count;
            unsigned reverse_phase = (unsigned)bottom - *frame_count;
            warp = (sintable[(reverse_phase << 8) & 2047] +
                    sintable[(forward_phase << 7) & 2047]) >>
                   14;
            lower += warp;
        }
        for (pixel = windowx1; pixel <= windowx2; pixel++) {
            old_upper = upper[pixel];
            upper[pixel] = upper_palette[lower[pixel]];
            lower[pixel] = lower_palette[old_upper];
        }
    }
    gotpic[7059 >> 3] &= 0xf7;
}
