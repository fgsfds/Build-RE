// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

/* Adapted from LameDuke's clipmove. See LICENSES/README.md.
   Save the first sign in EBX before testing the previous line. Both
   register contracts are empty. Watcom emits both comparisons. */
extern long saved_sign(long);
#pragma aux saved_sign = parm [ebx] value [ebx] modify exact []
extern int sign_test(int);
#pragma aux sign_test = parm [eax] value [eax] modify exact []

extern long lot7p_clip_x1[512], lot7p_clip_x2[512];
extern long lot7p_clip_y1[512], lot7p_clip_y2[512];
extern short lot7p_hit_lines[4], lot7p_clip_objects[512];
extern short lot7p_sector_queue[512], lot7p_queue_count, lot7p_sector_count;
extern void lot7p_build_clip_lines(long, long, long, long, long, short, long, long, long, unsigned char);
extern int lot7p_trace_clip_lines(long, long, long, long, long *, long *);
extern void lot7p_nudge_from_clip_line(long *, long *, short);
extern int lot7p_point_in_sector(long, long, int);
extern unsigned lot7p_sqrt_table[2048];

/* near_tag restores EBP, EDI, ESI and removes six stack arguments. */
extern int release_move(int);
#pragma aux release_move = "add esp,52" parm [eax] value [eax] modify exact []
extern int lot7p_return_move(int);
#pragma aux lot7p_return_move aborts parm [eax] modify exact [eax]

extern unsigned table_root(int);
#pragma aux table_root = \
    "or eax, eax" "jz short done" "jns short lookup" "neg eax" \
    "lookup: bsr ecx, eax" "cmp ecx, 11" "jge short rescale" \
    "mov eax, lot7p_sqrt_table[eax*4]" "shr eax, 10" "jmp done" \
    "rescale: sub cl, 9" "and cl, 0feh" "shr eax, cl" \
    "mov eax, lot7p_sqrt_table[eax*4]" "shr cl, 1" "shl eax, cl" \
    "shr eax, 10" "done:" parm [eax] value [eax] modify exact [eax ebx ecx edx]

/* Coordinates, products and shifts wrap at 32 bits. */
#define SUB(a, b) ((unsigned long)(a) - (b))
#define MUL(a, b) ((unsigned long)(a) * (b))

#define LINE_X(w) SUB(lot7p_clip_x2[w], lot7p_clip_x1[w])
#define LINE_Y(w) SUB(lot7p_clip_y2[w], lot7p_clip_y1[w])

int lot7p_clip_move(long *x, long *y, long *z, short *sector, long xvect, long yvect,
                     long wall_dist, long ceiling_dist, long floor_dist, unsigned char type)
{
    int negative;
    int value;
    long i, j, first, other;
    long old_x, old_y, goal_x, goal_y, hit_x, hit_y, lx, ly, result;
    short wall, count, missing;
    long along_x, along_y, length, amount;

    result = 0;
    value = xvect | yvect;
    if (!value)
        goto leave;
    old_x = xvect;
    old_y = yvect;
    goal_x = (unsigned long)*x + (xvect >> 14);
    goal_y = (unsigned long)*y + (yvect >> 14);
    lot7p_build_clip_lines(*x, *y, *z, goal_x, goal_y, *sector,
                           wall_dist, ceiling_dist, floor_dist, type);
    wall = 0;
    count = 3;
    while ((xvect | yvect) != 0 && wall >= 0 && count > 0) {
        wall = lot7p_trace_clip_lines(*x, *y, xvect, yvect, &hit_x, &hit_y);
        if (wall >= 0) {
            lx = LINE_X(wall);
            ly = LINE_Y(wall);
            /* A blocking edge needs a nonzero table length. Unlike
               later Build versions this path divides by that length,
               then applies two 7-bit shifts to the projected movement. */
            length = table_root(MUL(lx, lx) + MUL(ly, ly));
            along_x = (long)((unsigned long)lx << 14) / length;
            along_y = (long)((unsigned long)ly << 14) / length;
            amount = (long)(SUB(goal_x, hit_x) * along_x + SUB(goal_y, hit_y) * along_y) >> 7;
            xvect = (long)MUL(along_x, amount) >> 7;
            yvect = (long)MUL(along_y, amount) >> 7;

            /* Stop at a corner when this wall reverses the projection
               of the original velocity relative to an earlier hit. */
            first = MUL(lx, old_x >> 6) + MUL(ly, old_y >> 6);
            for (i = count + 1; i <= 3; ++i) {
                other = LINE_X(lot7p_hit_lines[i]) * (old_x >> 6) +
                        LINE_Y(lot7p_hit_lines[i]) * (old_y >> 6);
                negative = saved_sign(sign_test(first < 0));
                if (negative != (other < 0))
                    goto finish;
            }
            goal_x = (unsigned long)hit_x + (xvect >> 14);
            goal_y = (unsigned long)hit_y + (yvect >> 14);
            lot7p_nudge_from_clip_line(&goal_x, &goal_y, wall);
            xvect = SUB(goal_x, hit_x) << 14;
            yvect = SUB(goal_y, hit_y) << 14;
            if (count == 3)
                result = lot7p_clip_objects[wall];
            lot7p_hit_lines[count] = wall;
        }
        *x = hit_x;
        *y = hit_y;
        --count;
    }

    /* Successful searches return immediately. The original still
       tests the miss flag before each fallback. */
    missing = 1;
    for (j = 0; j < lot7p_queue_count; ++j)
        if (lot7p_point_in_sector(*x, *y, lot7p_sector_queue[j]) == 1) {
            *sector = lot7p_sector_queue[j];
            goto finish;
        }
    if (missing == 1)
        for (j = 0; j < lot7p_sector_count; ++j)
            if (lot7p_point_in_sector(*x, *y, (short)j) == 1) {
                *sector = j;
                goto finish;
            }
    if (missing == 1)
        *sector = -1;
finish:
    value = result;
leave:
    return lot7p_return_move(release_move(value));
}
