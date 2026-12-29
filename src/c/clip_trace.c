// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

/* Adapted from LameDuke's keepaway and raytrace. See LICENSES/README.md. */
extern long lot7p_clip_x1[512], lot7p_clip_x2[512];
extern long lot7p_clip_y1[512], lot7p_clip_y2[512];

extern int magnitude(int);
#pragma aux magnitude = "or eax, eax" "jns short nonneg" "neg eax" "nonneg:" parm [eax] value [eax] modify exact [eax]

/* The plane renderer releases our four locals and restores EBP, EDI,
   ESI and ECX on the positive-side exit. */
extern void lot7p_return_nudge(void);
#pragma aux lot7p_return_nudge aborts parm [] modify exact []

/* Evaluate the determinant modulo 2^32, then test its signed value. */
#define WALL_SIDE() ((long)( \
    ((unsigned long)lot7p_clip_x2[wall] - lot7p_clip_x1[wall]) * \
    ((unsigned long)*y - lot7p_clip_y1[wall]) - \
    ((unsigned long)*x - lot7p_clip_x1[wall]) * \
    ((unsigned long)lot7p_clip_y2[wall] - lot7p_clip_y1[wall])))

/* Start with X only when the wall spans more X than Y. Ties start with Y. */
void lot7p_nudge_from_clip_line(long *x, long *y, short wall)
{
    short axis;
    unsigned long step_x, step_y;
    long side;

    step_x = 0;
    step_y = 0;
    if (lot7p_clip_x2[wall] > lot7p_clip_x1[wall]) step_y = 1;
    if (lot7p_clip_x2[wall] < lot7p_clip_x1[wall]) step_y = -1;
    if (lot7p_clip_y2[wall] > lot7p_clip_y1[wall]) step_x = -1;
    if (lot7p_clip_y2[wall] < lot7p_clip_y1[wall]) step_x = 1;

    if (magnitude((unsigned long)lot7p_clip_x2[wall] - lot7p_clip_x1[wall]) >
        magnitude((unsigned long)lot7p_clip_y2[wall] - lot7p_clip_y1[wall]))
        axis = 0;
    else
        axis = 1;

    side = WALL_SIDE();
    while (side <= 0) {
        if (axis == 0)
            *x += step_x;
        else
            *y += step_y;
        axis ^= 1;
        side = WALL_SIDE();
    }
    lot7p_return_nudge();
}

#undef WALL_SIDE

extern short lot7p_clip_count;
extern long scale(long, long, long);
#pragma aux scale = "imul ebx" "idiv ecx" parm [eax] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]

/* Release the 52-byte frame before jumping to the column renderer's
   POP EBP, EDI, ESI / RET 8. Both exits return a signed wall index. */
extern int release_trace(int);
#pragma aux release_trace = "add esp,52" parm [eax] value [eax] modify exact []
extern int lot7p_return_trace(int);
#pragma aux lot7p_return_trace aborts parm [eax] modify exact [eax]

/* (x1,y1)..(x2,y2) is the wall, (x3,y3)..(x4,y4) the movement.
   clip_move supplies two separate output slots on its stack. */
int lot7p_trace_clip_lines(long x, long y, long xvect, long yvect, long *out_x, long *out_y)
{
    short line;
    int result;
    unsigned long side, x2, y1, y3, x4, x1, y2, x3, y4;
    unsigned long denominator, numerator, hit_x, hit_y;
    unsigned long dx, dy, product;
    unsigned long end_side, start_side, left_side, right_side;
    long attempts;
    /* Keep the winning index in its own short stack slot. */
    volatile short best;

    x3 = x;
    y3 = y;
    x4 = x3 + (xvect >> 14);
    y4 = y3 + (yvect >> 14);
    *out_x = x4;
    *out_y = y4;
    best = -1;

    for (line = 0; line < lot7p_clip_count; line++) {
        x1 = lot7p_clip_x1[line];
        y1 = lot7p_clip_y1[line];
        x2 = lot7p_clip_x2[line];
        y2 = lot7p_clip_y2[line];

        /* Both segments must straddle the other line. All products
           and differences wrap before the signed side tests. */
        start_side = (x2 - x1) * (y3 - y1);
        dx = x3 - x1;
        dy = y2 - y1;
        start_side -= dx * dy;
        end_side = (x2 - x1) * (y4 - y1);
        end_side -= (x4 - x1) * (y2 - y1);
        if ((long)start_side < 0 || (long)end_side >= 0)
            continue;

        product = (x4 - x3) * (y1 - y3);
        left_side = product - (x1 - x3) * (y4 - y3);
        right_side = (x4 - x3) * (y2 - y3) - (x2 - x3) * (y4 - y3);
        if ((long)left_side > 0 || (long)right_side <= 0)
            continue;

        denominator = (x2 - x1) * (y3 - y4) - (x3 - x4) * (y2 - y1);
        if (denominator == 0)
            continue;

        /* Back off in single numerator steps until rounding puts the
           intersection strictly on the permitted side. */
        numerator = (x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1);
        attempts = 256;
        do {
            hit_x = x3 + scale(x4 - x3, numerator, denominator);
            hit_y = y3 + scale(y4 - y3, numerator, denominator);
            dx = x2 - x1;
            dy = hit_y - y1;
            product = dx * dy;
            dx = hit_x - x1;
            dy = y2 - y1;
            side = product - dx * dy;
            numerator--;
            attempts--;
            if (attempts < 0) {
                *out_x = x3;
                *out_y = y3;
                result = line;
                goto finish;
            }
        } while ((long)side <= 0);

        /* Keep the first wall at a given Manhattan distance. */
        if ((long)((unsigned long)magnitude(x3 - hit_x) + magnitude(y3 - hit_y)) <
            (long)((unsigned long)magnitude(x3 - *out_x) + magnitude(y3 - *out_y))) {
            *out_x = hit_x;
            *out_y = hit_y;
            best = line;
        }
    }

    result = best;
finish:
    return lot7p_return_trace(release_trace(result));
}
