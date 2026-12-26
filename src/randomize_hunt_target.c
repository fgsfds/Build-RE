#include "HUNT.H"

void randomize_hunt_target(short sprite)
{
    int r;
    check_sprite(sprite, target_sprite_label);
    r = hunt_random() % 5;
    switch (r) {
        case 0:
            sprites[sprite].picnum = 7110;
            sprites[sprite].xrepeat = 18;
            sprites[sprite].yrepeat = 24;
            break;
        case 1:
            sprites[sprite].picnum = 7111;
            sprites[sprite].xrepeat = 13;
            sprites[sprite].yrepeat = 14;
            break;
        case 2:
            sprites[sprite].picnum = 7112;
            sprites[sprite].xrepeat = 22;
            sprites[sprite].yrepeat = 16;
            break;
    }
}
