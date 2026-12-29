/* The signed tail branches to the unsigned entry in the same segment. */
#include "u32float.c"
#include "i32float.c"

#pragma aux u32_to_float "_GR__U4FS" modify exact [eax];
#pragma aux i32_to_float "_GR__I4FS";
