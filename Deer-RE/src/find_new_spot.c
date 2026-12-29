/* Restored from the original Deer RDH.EXE instructions. See docs/RDH.md. */
#include "WEAPONS.H"

extern const char new_spot_trace1[], new_spot_trace2[], new_spot_trace3[], new_spot_trace4[];
void trace_sprite(struct sprite_record *, const char *);
#pragma aux trace_sprite modify exact [eax]
void trace_sector(struct sector_record *, const char *);
#pragma aux trace_sector modify exact [eax]
int random_spot(long *, long *, short *);
#pragma aux random_spot modify exact [eax ebx edx]
void set_sprite(short, long, long, long);
#pragma aux set_sprite modify exact [eax ebx ecx edx]
int engine_change_sector(short, short);
#pragma aux engine_change_sector modify exact [eax edx]

/* Keep the sprite pointer in ECX across the trace. This emits no instructions. */
struct sprite_record *keep_sprite(struct sprite_record *);
#pragma aux keep_sprite = parm nomemory [ecx] value [ecx] modify [];

int find_new_spot(short i)
{
    long x = 0, y = 0;
    short sect = 0;
    struct sprite_record *s;
    struct sector_record *q;

    check_sprite(i, new_spot_trace1);
    s = keep_sprite(&sprites[i]);
    trace_sprite(s, new_spot_trace2);
    if (!random_spot(&x, &y, &sect))
        return 0;
    trace_sector_index(sect, new_spot_trace3);
    trace_sector(&sectors[sect], new_spot_trace4);
    q = &sectors[sect];

    /* Deer compares the pointer itself with the two numeric constants. */
    if (q == (struct sector_record *)2000 || q == (struct sector_record *)2001)
        return 0;
    switch (s->picnum) {
        case 0x1351:
        case 0x1603:
        case 0x1a02:
            if (q->hitag)
                return 0;
            break;
        case 0x10a4:
            if (q->hitag)
                return 0;
            break;
    }

    /* The original passes the sector number as z before setting the final height. */
    set_sprite(i, x, y, sect);
    engine_change_sector(i, sect);
    if (s->picnum == 0x10a4)
        s->z = -307200;
    else
        s->z = q->floorz;
    return 1;
}
