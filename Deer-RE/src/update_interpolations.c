#include "INTERPOL.H"

void update_interpolations(void)
{
    int i;
    for (i = interpolation_count - 1; i >= 0; --i)
        interpolation_previous[i] = *interpolation_targets[i];
}
