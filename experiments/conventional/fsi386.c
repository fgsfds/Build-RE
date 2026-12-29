/* Six historical entries select the saturation limit in CL. Preserve
 * distinct calls, then let Watcom fold the private tail calls together. */
static long truncate_for_i32(unsigned long);
static long truncate_for_u32(unsigned long);
static long truncate_for_i16(unsigned long);
static long truncate_for_u16(unsigned long);
static long truncate_for_i8(unsigned long);
static long truncate_for_u8(unsigned long);

#include "fltint.c"
#pragma aux float_to_i32 "_GR__FSI4" parm [eax] modify exact [eax];
#pragma aux float_to_u32 "_GR__FSU4" parm [eax] modify exact [eax];
#pragma aux float_to_i16 "_GR__FSI2" parm [eax] modify exact [eax];
#pragma aux float_to_u16 "_GR__FSU2" parm [eax] modify exact [eax];
#pragma aux float_to_i8 "_GR__FSI1" parm [eax] modify exact [eax];
#pragma aux float_to_u8 "_GR__FSU1" parm [eax] modify exact [eax];

static unsigned long truncate_float(unsigned long);
#pragma aux truncate_float parm [eax] modify exact [eax ecx];

#define TRUNCATION_PATH(name) \
    static long name(unsigned long bits) { return (long)truncate_float(bits); }
TRUNCATION_PATH(truncate_for_i32)
TRUNCATION_PATH(truncate_for_u32)
TRUNCATION_PATH(truncate_for_i16)
TRUNCATION_PATH(truncate_for_u16)
TRUNCATION_PATH(truncate_for_i8)
TRUNCATION_PATH(truncate_for_u8)

static unsigned long truncate_magnitude(unsigned long);
static unsigned long truncate_shift_left(void);
static unsigned long truncate_limit(void);
static void truncate_float_zero(void);

#include "flttrunc.c"
