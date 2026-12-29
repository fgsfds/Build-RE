#include "FEEDBACK.H"

void initialize_hunt_feedback(int mode)
{
    feedback_flags = 0;
    idle_speech_clock = totalclock;
    event_speech_clock = totalclock;
    feedback_mode = mode;
    last_speech_clock = 0;
}
