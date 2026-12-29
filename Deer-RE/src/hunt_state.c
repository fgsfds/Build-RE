/* The counters for hunting, target practice and status share initialized storage. */
#include "HUNT.H"

int deer_track_count = 0;
int deer_drop_count = 0;
int deer_track_limit = 384;
int boar_track_count = 0;
int boar_drop_count = 0;
int boar_track_limit = 256;
short wind_angle = 0;

unsigned hunt_ticks = 0;
unsigned hunt_subsecond = 0;
unsigned hunt_seconds = 0;
unsigned hunt_minutes = 0;
unsigned timer0 = 0;
unsigned timer1 = 0;
unsigned timer2 = 0;
unsigned timer3 = 0;
int map_enabled = 0;

unsigned range_minutes = 0;
unsigned range_seconds = 0;
unsigned range_tick_clock = 0;
int range_state = 0;
unsigned range_hits = 0;
unsigned range_end_clock = 0;
unsigned status_flags = 1;
unsigned range_score = 0;
short kill_icon = 0;
long kill_weight = 0;
long kill_distance = 0;
unsigned status_frames = 0;

unsigned decoy_clock = 0;
int bait_bob[32] = {
    0, 16, 32, 48, 64, 80, 96, 112, 128, 144, 160, 176, 192, 208, 224, 240,
    256, 240, 224, 208, 192, 176, 160, 144, 128, 112, 96, 80, 64, 48, 32, 16
};
long decoy_count = 4;
unsigned idle_speech_clock = 0;
unsigned event_speech_clock = 0;
unsigned last_speech_clock = 0;
