#include "fmtstate.h"

extern lot7p_float_output lot7p_float_output_callback;

char __far *lot7p_dispatch_floating_output(char *buffer, char **args,
                                          struct lot7p_output_state *state)
{
    return lot7p_float_output_callback(buffer, args, state);
}
