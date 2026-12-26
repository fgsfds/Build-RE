#include "TROPHY.H"

int is_trophy_eligible(unsigned tile, int weapon)
{
    int r = hunt_random() & 255;
    switch (tile) {
        case 4945:
            if (weapon == 0 && r > 64)
                return 0;
            if (weapon == 6 && r > 80)
                return 0;
            if (weapon == 2 && r > 128)
                return 0;
            return 1;
        case 5635:
            if (weapon == 6 && r > 128)
                return 0;
        case 6658:
        case 4260:
            return 1;
    }
    return 0;
}
