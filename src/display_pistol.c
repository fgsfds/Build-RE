#include "WEAPONS.H"

void display_pistol(short player)
{
    unsigned delay;
    long x, y;
    if (pistol_state < 0 || pistol_state >= 15) {
        print_notice(pistol_render_state_error);
        return;
    }
    if (player < 0 || player > numplayers) {
        print_notice(pistol_render_player_error);
        return;
    }
    if (players[player].moving || players[player].running) {
        delay = 10;
        if (players[player].running)
            delay = 5;
        if (totalclock - pistol_bob_clock > delay) {
            ++pistol_bob;
            if (pistol_bob >= 8)
                pistol_bob = 0;
            pistol_bob_clock = totalclock;
        }
    } else {
        if (pistol_bob)
            ++pistol_bob;
        if (pistol_bob >= 8)
            pistol_bob = 0;
    }
    if (pistol_bob >= 8) {
        print_notice(pistol_bob_error);
        return;
    }
    draw_scope_reticle();
    x = pistol_frames[pistol_state].x;
    y = pistol_frames[pistol_state].y;
    x += pistol_bob_x[pistol_bob];
    x <<= 16;
    y += pistol_bob_y[pistol_bob];
    y <<= 16;
    rotate_sprite(x, y, 0xa000, 0, pistol_frames[pistol_state].tile, 0, 0, 10, view_x1, view_y1,
                  view_x2, view_y2);
    set_pistol_state(pistol_frames[pistol_state].next);
}
