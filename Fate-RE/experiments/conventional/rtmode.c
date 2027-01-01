/* Build the same descriptor sources used by the exact link. */
#if defined(RT_OPEN)
#include "open.c"
#pragma aux file_creation_mask "___umaskval";
#pragma aux set_io_mode "__SetIOMode_";
#pragma aux default_file_mode "__fmode";
#elif defined(RT_READ)
#include "read.c"
#elif defined(RT_WRITE)
#include "write.c"
#pragma aux report_stack_overflow "__STKOVERFLOW_";
#else
#error Select a descriptor entry point
#endif

/* Give WCC386 the CLIB3R names after the calling conventions.
 * A later modify clause would discard the spelling. */
#pragma aux get_io_mode "__IOMode_";
#pragma aux set_errno "__set_errno_";
#pragma aux set_dos_errno "__set_errno_dos_";
