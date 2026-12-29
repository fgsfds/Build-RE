#include "TROPHY.H"

void set_hunt_menu(int);
#pragma aux set_hunt_menu modify exact [eax]

void check_high_score(void)
{
    insert_high_score();
    if (new_rank)
        set_hunt_menu(300);
}
