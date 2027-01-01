/* These callback addresses are stored here, not invoked. Register-only
 * identities select the original ABI registers without emitting instructions. */
#include "prtfmt.h"

typedef void (*Callback)(void);

extern void scan_converter(const char *, double *);
extern Callback print_handler, scan_handler;

extern Callback pointer_edx(Callback);
#pragma aux pointer_edx = parm [edx] value [edx] modify exact [];
extern Callback pointer_ebx(Callback);
#pragma aux pointer_ebx = parm [ebx] value [ebx] modify exact [];

void register_callbacks(void);
#pragma aux register_callbacks modify exact [];
void register_callbacks(void)
{
    Callback print = pointer_edx((Callback)print_converter);
    Callback scan = pointer_ebx((Callback)scan_converter);
    print_handler = print;
    scan_handler = scan;
}
