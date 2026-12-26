#include "TROPHY.H"

int random_score_fraction(int value, int percent)
{
    int range = value * percent / 100;
    return hunt_random() % range;
}
