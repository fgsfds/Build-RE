#include "fltedge.c"

#pragma aux float_positive_zero "_GRF4UnderFlow";
#pragma aux float_largest_finite "_GRF4OverFlow" parm [eax] value [eax] modify exact [eax];

/* GRAPH keeps two marker words in BSS. */
unsigned short GR_fltused_, GR_small_code_;

/* Both exceptions return the same signed, largest finite result.
 * WCC386 folds this tail call into a second name at the same offset. */
unsigned long float_divide_by_zero(unsigned long);
#pragma aux float_divide_by_zero "_GRF4DivZero" parm [eax] value [eax] modify exact [eax];
unsigned long float_divide_by_zero(unsigned long bits)
{
    return float_largest_finite(bits);
}
