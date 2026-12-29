/* Each lookup receives a signed RGB offset from the palette table. */
#include "FOG.H"

signed char fog_colors[26] = {
    0, 0, 1, 1, 1, 32, 16, 24, 12, 12, 12, 24, 24, 24, 32, 32, 32, 32
};
char fog_initialized = 0;
