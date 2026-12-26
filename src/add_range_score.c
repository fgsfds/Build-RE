#include "HUNT.H"

extern unsigned range_score, range_score_flash;

void add_range_score(unsigned value)
{
    range_score += value;
    if (range_score > 99999)
        range_score = 0;
    range_score_flash = 128;
}
