#include "INTERPOL.H"

void restore_interpolations(void)
{
    int i;
    for (i = interpolation_count - 1; i >= 0; --i)
        *interpolation_targets[i] = interpolation_saved[i];
}
