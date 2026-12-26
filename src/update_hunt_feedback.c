#include "FEEDBACK.H"

/* Distinct declarations preserve original call sites; all bind to the same helper. */
void try_feedback_0(int, int);
#pragma aux try_feedback_0 modify exact [eax edx]
void try_feedback_1(int, int);
#pragma aux try_feedback_1 modify exact [eax edx]
void try_feedback_3(int, int);
#pragma aux try_feedback_3 modify exact [eax edx]
void try_feedback_4(int, int);
#pragma aux try_feedback_4 modify exact [eax edx]
void try_feedback_5(int, int);
#pragma aux try_feedback_5 modify exact [eax edx]
void try_feedback_6(int, int);
#pragma aux try_feedback_6 modify exact [eax edx]
void try_feedback_7(int, int);
#pragma aux try_feedback_7 modify exact [eax edx]

void update_hunt_feedback(void)
{
    int choice;
    if (feedback_mode > 3) {
        if (feedback_flags == 512)
            try_feedback_0(hunt_random() % 2 + 105, 164);
        feedback_flags = 0;
        return;
    }
    if ((int)(totalclock - last_speech_clock) < 480) {
        feedback_flags = 0;
        return;
    }
    if (feedback_flags == 0) {
        if ((int)(totalclock - idle_speech_clock) > 2400) {
            try_feedback_1(hunt_random() % 4 + 91, 200);
            goto update_clocks;
        }
        goto clear_flags;
    }

    if (feedback_flags & 8) {
        try_feedback_1(hunt_random() % 2 + 100, 255);
        goto update_clocks;
    }
    if (feedback_flags & 4) {
        if (feedback_flags & 32)
            try_feedback_3(hunt_random() % 2 + 98, 216);
        goto update_clocks;
    }
    if (feedback_flags & 16) {
        if (feedback_flags & 32)
            try_feedback_4(102, 216);
        goto update_clocks;
    }

    if (feedback_flags & 2048) {
        try_feedback_5(108, 250);
        idle_speech_clock = totalclock;
        goto clear_flags;
    }
    if (feedback_flags & 4096) {
        try_feedback_6(109, 80);
        idle_speech_clock = totalclock;
        goto clear_flags;
    }
    if (feedback_flags & 16384) {
        try_feedback_7(107, 255);
        idle_speech_clock = totalclock;
        goto clear_flags;
    }
    if ((feedback_flags & 256) && !(feedback_flags & 64) &&
        (int)(totalclock - event_speech_clock) > 7200) {
        print_notice(idle_speech_notice);
        choice = hunt_random() % 3;
        if (choice == 2 && feedback_mode != 3)
            choice = 1;
        try_feedback_1(choice + 95, 200);
        goto update_clocks;
    }
    goto clear_flags;
update_clocks:
    idle_speech_clock = totalclock;
    event_speech_clock = totalclock;
clear_flags:
    feedback_flags = 0;
}

void flag_hunt_feedback(unsigned event)
{
    unsigned flags = feedback_flags;
    if (event < 65536) {
        switch (event) {
            case 1:
                flags = 0;
                break;
            case 2:
                flags = 0;
                idle_speech_clock = totalclock;
                event_speech_clock = totalclock;
                break;
            case 256:
                flags |= event;
                idle_speech_clock = totalclock;
                break;
            case 16:
                flags |= event;
                break;
            case 32:
            case 64:
                event_speech_clock = totalclock;
                flags |= event;
                break;
            default:
                flags |= event;
                break;
        }
    }
    feedback_flags = flags;
}
