#include "HUNT.H"

void add_range_score(unsigned value)
{
    range_score += value;
    if (range_score > 99999)
        range_score = 0;
    status_flags = 128;
}
