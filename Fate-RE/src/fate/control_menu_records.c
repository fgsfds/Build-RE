#include "menurows.h"
#include "gameset.h"

#pragma data_seg("CONST", "DATA")
#if !defined(FATE_SPLIT_DATA) || defined(FATE_DIFFICULTY)
const char easy_caption[] = "EASY";
const char medium_caption[] = "MEDIUM";
const char hard_caption[] = "HARD";
const char difficulty_return_caption[] = "PREVIOUS MENU";
const char difficulty_menu_title[] = "GAME OPTIONS";
#endif

#if !defined(FATE_SPLIT_DATA) || defined(FATE_AUDIO)
const char effect_volume_caption[] = "SOUND FX VOLUME";
const char ambient_volume_caption[] = "AMBIENT VOLUME";
const char effects_caption[] = "SOUND FX";
const char ambient_caption[] = "AMBIENT";
const char audio_return_caption[] = "PREVIOUS MENU";
const char audio_menu_title[] = "SOUND OPTIONS";
#endif

#if !defined(FATE_SPLIT_DATA) || defined(FATE_LIMITS)
const char strafe_speed_caption[] = "STRAFE SPEED";
const char strafe_accel_caption[] = "STRAFE ACCEL";
const char limits_return_caption[] = "PREVIOUS MENU";
const char control_limits_title[] = "GENERAL OPTIONS";
#endif
#pragma data_seg()

#if !defined(FATE_SPLIT_DATA) || defined(FATE_DIFFICULTY)
MenuRecord difficulty_records[4] = {
    ACTION(easy_caption), ACTION(medium_caption),
    ACTION(hard_caption), ACTION(difficulty_return_caption)
};
#endif

#if !defined(FATE_SPLIT_DATA) || defined(FATE_AUDIO)
MenuRecord audio_records[5] = {
    SLIDER(effect_volume_caption), MENU_ROW(0, 2, ambient_volume_caption),
    TOGGLE(effects_caption), MENU_ROW(0, 1, ambient_caption),
    ACTION(audio_return_caption)
};
AudioSettings stored_audio_settings = { 8, 8, 1, 1 };
static unsigned char audio_padding[3] = { 0 };
#endif

#if !defined(FATE_SPLIT_DATA) || defined(FATE_LIMITS)
MenuRecord limits_records[3] = {
    SLIDER(strafe_speed_caption), SLIDER(strafe_accel_caption), ACTION(limits_return_caption)
};
volatile long strafe_limit = 127;
long strafe_step = 8;
static unsigned char limits_padding = 0;
#endif
