#include "WEAPONS.H"

void display_shotgun(short player)
{
    unsigned delay;
    long x, y;
    if (shotgun_state < 0 || shotgun_state >= 15) {
        print_notice(shotgun_render_state_error);
        return;
    }
    if (player < 0 || player > numplayers) {
        print_notice(shotgun_render_player_error);
        return;
    }
    if (players[player].moving || players[player].running) {
        delay = 10;
        if (players[player].running)
            delay = 5;
        if (totalclock - shotgun_bob_clock > delay) {
            ++shotgun_bob;
            if (shotgun_bob >= 8)
                shotgun_bob = 0;
            shotgun_bob_clock = totalclock;
        }
    } else {
        if (shotgun_bob)
            ++shotgun_bob;
        if (shotgun_bob >= 8)
            shotgun_bob = 0;
    }
    if (shotgun_bob >= 8) {
        print_notice(shotgun_bob_error);
        return;
    }
    draw_scope_reticle();
    x = shotgun_frames[shotgun_state].x;
    y = shotgun_frames[shotgun_state].y;
    x += shotgun_bob_x[shotgun_bob];
    x <<= 16;
    y += shotgun_bob_y[shotgun_bob];
    y <<= 16;
    rotate_sprite(x, y, 0xa000, 0, shotgun_frames[shotgun_state].tile, 0, 0, 10, view_x1,
                  view_y1, view_x2, view_y2);
    if (shotgun_state == 5 && players[player].running)
        set_shotgun_state(3);
    else
        set_shotgun_state(shotgun_frames[shotgun_state].next);
}
