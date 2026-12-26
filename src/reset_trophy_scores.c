#include "TROPHY.H"

void reset_trophy_scores(void)
{
    int i;
    hit_count = 0;
    summary_tile = hunt_random() % 6 + 1731;
    count_5635 = 0;
    count_4945 = 0;
    for (i = 0; i < 20; i++) {
        hits[i].sprite = -1;
        hits[i].tile = 0;
        hits[i].value = 0;
        hits[i].spare[0] = 0;
        hits[i].spare[1] = 0;
        hits[i].spare[2] = 0;
    }
    current_5635 = 0;
    current_4945 = 0;
    current_6658 = 0;
    current_4260 = 0;
    current_score = 0;
    new_rank = 0;
    rank_cursor = 0;
    initials[0] = 'A';
    initials[1] = 'A';
    initials[2] = 'A';
    rank_clock = 0;
    load_best_scores();
}
