#include "WEAPONS.H"

void display_bow(short player)
{
    unsigned delay;
    long x, y;
    if (bow_state < 0 || bow_state >= 7) {
        print_notice(bow_render_state_error);
        return;
    }
    if (player < 0 || player > numplayers) {
        print_notice(bow_render_player_error);
        return;
    }
    if (players[player].moving || players[player].running) {
        delay = 10;
        if (players[player].running)
            delay = 5;
        if (totalclock - bow_bob_clock > delay) {
            ++bow_bob;
            if (bow_bob >= 8)
                bow_bob = 0;
            bow_bob_clock = totalclock;
        }
    } else {
        if (bow_bob)
            ++bow_bob;
        if (bow_bob >= 8)
            bow_bob = 0;
    }
    if (bow_bob >= 8) {
        print_notice(bow_bob_error);
        return;
    }
    draw_scope_reticle();
    x = bow_frames[bow_state].x;
    y = bow_frames[bow_state].y;
    x += bow_bob_x[bow_bob];
    x <<= 16;
    y += bow_bob_y[bow_bob];
    y <<= 16;
    rotate_sprite(x, y, 0xa000, 0, bow_frames[bow_state].tile, 0, 0, 10, view_x1, view_y1,
                  view_x2, view_y2);
    set_bow_state(bow_frames[bow_state].next);
}
