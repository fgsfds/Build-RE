/* The console input slot is public in the original DOS library. */
#include "doskey.h"
#pragma aux pending_console_char "__cbyte";
#include "rtgetch.c"
