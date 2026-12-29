#include "WEAPONS.H"

void display_rifle(short player, int scoped)
{
    unsigned delay;
    long x, tile, y;
    int state;
    if (rifle_state < 0 || rifle_state >= 17) {
        print_notice(rifle_render_state_error);
        return;
    }
    if (player < 0 || player > numplayers) {
        print_notice(rifle_render_player_error);
        return;
    }
    if (players[player].moving || players[player].running) {
        delay = 10;
        if (players[player].running)
            delay = 5;
        if (totalclock - rifle_bob_clock > delay) {
            ++rifle_bob;
            if (rifle_bob >= 8)
                rifle_bob = 0;
            rifle_bob_clock = totalclock;
        }
    } else {
        if (rifle_bob)
            ++rifle_bob;
        if (rifle_bob >= 8)
            rifle_bob = 0;
    }
    if (rifle_bob >= 8) {
        print_notice(rifle_bob_error);
        return;
    }
    state = rifle_state;
    if (scoped == 1) {
        tile = rifle_frames[state].tile;
        x = rifle_frames[state].x + rifle_bob_x[rifle_bob];
        y = rifle_frames[state].y + rifle_bob_y[rifle_bob];
    } else {
        tile = rifle_view_frames[state].tile;
        x = rifle_view_frames[state].x + rifle_bob_x[rifle_bob];
        y = rifle_view_frames[state].y + rifle_bob_y[rifle_bob];
    }
    if (rifle_state == 5 && scoped == 1)
        draw_hunt_scope(160 + rifle_bob_x[rifle_bob], 100 + rifle_bob_y[rifle_bob]);
    else
        draw_scope_reticle();
    x <<= 16;
    y <<= 16;
    rotate_sprite(x, y, 0x8000, 0, tile, 0, 0, 10, view_x1, view_y1, view_x2, view_y2);
    if (scoped == 1 && rifle_state == 5 &&
        (players[player].moving || players[player].running)) {
        set_rifle_state(3);
        return;
    }
    if (rifle_state == 5 && players[player].running) {
        set_rifle_state(3);
        return;
    }
    set_rifle_state(rifle_frames[rifle_state].next);
}
