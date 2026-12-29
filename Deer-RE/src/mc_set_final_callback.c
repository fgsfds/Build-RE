#include "MCRUN.H"

void mc_default_final_callback(void);
#pragma aux mc_default_final_callback modify exact [eax ebx ecx edx]

runtime_callback *__pascal mc_set_final_callback(runtime_callback *callback)
{
    runtime_callback *previous = mc_final_callback;

    mc_final_callback = callback == 0 ? mc_default_final_callback : callback;
    return previous;
}
