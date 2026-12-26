#include "HUNT.H"

void register_kill_info(short tile, long weight, long distance)
{

    if (tile < 0 || tile >= 9216) {
        print_notice(invalid_kill_tile);
        return;
    }
    if (weight < 0) {
        print_notice(invalid_kill_weight);
        return;
    }
    switch (tile) {
        case 5635:
            kill_icon = 1720;
            break;
        case 7110:
            kill_icon = 7114;
            break;
        case 4945:
            kill_icon = 1719;
            break;
        case 7111:
            kill_icon = 7115;
            break;
        case 4260:
            kill_icon = 1721;
            break;
        case 7113:
            kill_icon = 7116;
            break;
        case 6658:
            kill_icon = 1722;
            break;
        case 7112:
            kill_icon = 7117;
            break;
        default:
            kill_icon = 0;
            kill_weight = 0;
            return;
    }
    kill_weight = weight;
    kill_distance = distance;
    status_flags |= 8;
}
