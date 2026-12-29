/* The bootstrap clears the first five words together, then clears all
 * four bytes of the flags. The tracing code uses only their low byte. */
#include "MCSTACK.H"

struct stack_snapshot mc_saved_stack;
uint32 mc_stack_flags;
