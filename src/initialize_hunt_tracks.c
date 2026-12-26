#include "HUNT.H"

void initialize_hunt_tracks(void)
{
    int i, used = 0;
    for (i = 0; i < 4096; i++)
        if (sprites[i].picnum != 0)
            ++used;
    if (4096 - used <= 640)
        print_notice(track_capacity_error);
    deer_track_count = 0;
    deer_drop_count = 0;
    deer_track_limit = 384;
    boar_track_count = 0;
    boar_drop_count = 0;
    boar_track_limit = 256;
    wind_angle = hunt_random() & 2047;
}
