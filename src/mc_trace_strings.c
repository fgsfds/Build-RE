/* Trace text precedes the operation names used by checked calls. */
char mc_trace_begin_text[] = "  <<Stack trace begin>>  Use MCMAP to translate!";
char mc_trace_end_text[] = "  <<Stack trace end>>";
char mc_trace_frame_text[] = "  (frame)";
char mc_trace_repeat_text[] = "  (repeat)";
char mc_trace_limit_text[] = "  Warning: max trace depth reached (%u calls)\n";
char mc_trace_invalid_text[] = "  Warning: trace ended on an unrecognized stack frame.\n";

#define MC_OPERATION(name) static char operation_##name[] = #name;
#include "MCNAMES.H"
#undef MC_OPERATION

char *mc_operation_names[] = {
#define MC_OPERATION(name) operation_##name,
#include "MCNAMES.H"
#undef MC_OPERATION
};

static unsigned char reserved_end[7] = {0};
