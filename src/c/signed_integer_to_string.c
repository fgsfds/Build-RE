extern char *lot7p_unsigned_integer_to_string(unsigned long, char *, unsigned int);
/* The qualified unsigned callee preserves ECX. */
#pragma aux lot7p_unsigned_integer_to_string modify [eax ebx edx]
#define SIGNED_TO_STRING lot7p_signed_integer_to_string
#define UNSIGNED_TO_STRING lot7p_unsigned_integer_to_string
#include "sigtostr.h"
