/* Separate recursion guards for the client callback and the report log. */
#include "MCSTATE.H"

volatile uint8 mc_message_busy = 0;
volatile uint8 mc_log_busy = 0;
