#include "FEEDBACK.H"

void speech_sound(short);
#pragma aux speech_sound modify exact [eax]

void phrase_hunt_feedback(int sound, int probability)
{
    if (sound < 0 || sound >= 500) {
        print_notice(invalid_speech_sound);
        return;
    }
    check_player(myconnectindex, speech_player_label);
    if (players[myconnectindex].game_mode == 4 && (hunt_random() & 255) <= probability) {
        speech_sound((short)sound);
        last_speech_clock = totalclock;
    }
}
