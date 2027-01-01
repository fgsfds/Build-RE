#include "player.h"
#include "team.h"

extern long switch_delay;

/* The original two-pointer assembly helper swaps four bytes at
 * each field. It uses the incoming ECX (the replace flag, 0 or 1)
 * as a DOS scratch address. Keep that helper in assembly. Never
 * treat the flag as a C pointer or narrow the swap to a short. */
extern void swap_member_word(void *, void *);

#ifdef GAME_UPDATE
extern long counter[4096];
extern void resetweapons(short);
/* The slot owner is passed in full to the Build sprite remover. */
extern int delete_slot_sprite(long);
#pragma aux delete_slot_sprite "deletesprite_";
#endif

/* Both arguments designate valid local indices. Keep slot writable,
 * since the final exchange leaves the old slot in this local. */
void switch_to_player(int slot, int player, int replace)
{
    struct Player *p;
#ifdef GAME_UPDATE
    if (!home[slot].active)
        return;
#endif
    if (replace)
        switch_delay = 0;
    if (!switch_delay) {
#ifndef GAME_UPDATE
        if (!home[slot].active)
            return;
#endif
        p = &ps[player];
#ifdef GAME_UPDATE
        home[p->team_slot].current = 0;
        home[slot].current = 1;
#endif
        swap_member_word(&home[slot].s->x, &p->posx);
        swap_member_word(&home[slot].s->y, &p->posy);
#ifdef GAME_UPDATE
        swap_member_word(&home[slot].s->z, &sprite[p->i].z);
#else
        swap_member_word(&home[slot].s->z, &p->posz);
#endif
        swap_member_word(&home[slot].s->ang, &p->ang);
#ifdef GAME_UPDATE
        swap_member_word(&home[slot].tile, &home[p->team_slot].tile);
#else
        swap_member_word(&home[slot].s->picnum, &home[p->team_slot].s->picnum);
        p->curr_weapon = home[slot].weapon;
#endif
        swap_member_word(&home[slot].owner, &home[p->team_slot].owner);
#ifdef GAME_UPDATE
        resetweapons(myconnectindex);
        p->curr_weapon = home[slot].weapon;
        counter[home[slot].owner] = -1;
#endif
        swap_member_word(&slot, &p->team_slot);
        if (replace) {
            home[p->team_slot].active = 1;
            home[slot].active = 0;
#ifdef GAME_UPDATE
            delete_slot_sprite(home[slot].owner);
#endif
        }
#ifdef GAME_UPDATE
        p->posz = 10000;
        switch_delay = 3;
#else
        switch_delay = 5;
#endif
    } else {
        switch_delay -= 1UL;
        if (switch_delay <= 0)
            switch_delay = 0;
    }
}
