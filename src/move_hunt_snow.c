#include "HUNT.H"

/* Empty Watcom register constraints keep the two coordinates in EDI and ESI
 * across inside() calls. No instructions are emitted by these helpers. */
long in_eax(long);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact [];
long in_edi(long);
#pragma aux in_edi = parm nomemory [edi] value [edi] modify exact [];
long in_edx(long);
#pragma aux in_edx = parm nomemory [edx] value [edx] modify exact [];
long in_esi(long);
#pragma aux in_esi = parm nomemory [esi] value [esi] modify exact [];

void move_hunt_snow(void)
{
    struct sprite_record *s;
    int k, valid;
    short selected, sector;
    long x, y;

    /* Keep the next list link and respawn data live across the sector search. */
    struct {
        int index;
        long z;
        struct player_record *ps;
        int next;
    } state;

    check_player_pointer(&players[screenpeek], snow_player_label);
    state.ps = &players[screenpeek];
    for (state.index = headspritestat[801]; state.index >= 0; state.index = state.next) {
        state.next = nextspritestat[state.index];
        s = &sprites[state.index];
        sector = s->sectnum;
        s->z += 768;
        if (sector < 0 || sector >= numsectors)
            print_notice(snow_sector_error);
        else if (s->z > sectors[in_edx(sector)].floorz) {
            /* Respawn within 8192 units of the viewed player. */
            x = in_edi(in_eax((hunt_random() & 16383) + state.ps->posx) - 8192);
            y = in_esi(in_eax((hunt_random() & 16383) + state.ps->posy) - 8192);
            selected = -1;
            state.z = -102400;
            for (k = 0; k < numsectors; k++) {
                if (inside(x, y, k)) {
                    if (k < 0 || k >= numsectors)
                        valid = 0;
                    else
                        valid = 1;
                    if (valid) {
                        selected = k;
                        break;
                    }
                }
            }
            if (selected >= 0 && selected < numsectors) {
                s->x = x;
                s->y = y;
                s->z = state.z;
                change_sprite_sector(state.index, selected);
                if (s->sectnum != selected)
                    print_notice(snow_change_error);
            }
        }
    }
}
