#include "fltwiden.c"

#pragma aux float_to_double "__FSFD" parm [eax] modify exact [eax ecx edx];
