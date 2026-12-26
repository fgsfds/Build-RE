#include "HUNT.H"

extern const char bait_insert_error[], bait_insert_pointer_error[], bait_throw_player_label[],
    bait_throw_pointer_label[], bait_throw_sector_error[];

/* This register constraint emits no instructions. It keeps the horizontal
 * offset and the unscaled cosine in EDX when Watcom multiplies by five. */
long in_edx(long);
#pragma aux in_edx = parm nomemory [edx] value [edx] modify exact [];

void throw_hunt_bait(short player, int weapon)
{
    struct player_record *ps;
    struct sprite_record *s;
    short bait;
    if (totalclock - decoy_clock < 120)
        return;
    if (decoy_count == 0) {
        show_quote(149, &players[player]);
        return;
    }
    if (weapon > 3)
        return;
    check_player(player, bait_throw_player_label);
    check_player_pointer(&players[player], bait_throw_pointer_label);
    ps = &players[player];
    if (ps->cursectnum < 0 || ps->cursectnum >= numsectors) {
        log_number(bait_throw_sector_error, ps->cursectnum);
        return;
    }

    bait = insert_sprite(ps->cursectnum, 810);
    if (bait < 0 || bait >= 4096) {
        print_notice(bait_insert_error);
        return;
    }
    s = &sprites[bait];
    if (!s) {
        print_notice(bait_insert_pointer_error);
        return;
    }

    s->x = ps->posx + (sintable[in_edx((ps->ang + 512) & 2047)] >> 7);
    s->y = ps->posy + (in_edx(sintable[ps->ang & 2047]) >> 7);
    s->z = ps->posz + 4096;
    s->ang = ps->ang & 2047;
    /* Both horizontal velocities are five times the table value, scaled by 256. */
    {
        long cosine = sintable[(ps->ang + 512) & 2047];
        s->xvel = (in_edx(cosine) + cosine * 4) >> 8;
    }
    {
        long sine = sintable[ps->ang & 2047];
        s->yvel = (sine * 4 + sine) >> 8;
    }
    s->zvel = (80 - (short)ps->horiz) * 64;

    if (weapon == 0) {
        s->picnum = 7072;
        s->cstat = 0;
        show_quote(146, ps);
    } else {
        s->cstat = 0;
        s->cstat |= 0x8000;
        s->picnum = 7073;
        show_quote(148, ps);
        player_sound(88, players[player].i);
    }
    s->owner = 0;
    s->clipdist = 4;
    s->xrepeat = 10;
    s->yrepeat = 10;
    s->shade = 0;
    s->xoffset = 0;
    s->yoffset = 0;
    s->lotag = 0;
    s->hitag = 0;
    s->extra = 0;
    s->pal = 0;
    --decoy_count;
    redraw_hunt_status();
    decoy_clock = totalclock;
}
