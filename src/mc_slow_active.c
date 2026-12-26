/* The final guard jumps back to the shared suppression check or false return. */
#include "MCISCHEC.C"

uint8 mc_slow_active(void);
#pragma aux mc_slow_active value [al] modify exact [eax]

uint8 mc_slow_active(void) {
    return mc_enabled && (*(volatile uint8 *)&mc_depth) == 1 &&
           !(*(volatile uint8 *)&mc_flags0 & 2);
}
#pragma aux mc_slow_active value [al] modify exact [eax]
