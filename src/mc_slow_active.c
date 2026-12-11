/* The guarded tail resumes shared mc_is_checking logic. */
#include "MCISCHEC.C"

uint8 mc_slow_active(void) {
    return mc_enabled && (*(volatile uint8 *)&mc_depth) == 1 &&
           !(*(volatile uint8 *)&mc_flags0 & 2);
}
#pragma aux mc_slow_active value [al] modify exact [eax]
