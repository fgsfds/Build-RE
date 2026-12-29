#include "MCSTATE.H"

void __pascal mc_message(const char *text)
{
    if (!mc_message_busy) {
        mc_message_busy = 1;
        if (mc_severity)
            --mc_severity;
        mc_message_handler(text);
        mc_message_busy = 0;
    }
}
