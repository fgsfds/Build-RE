/* Initial hunt scores and the editable initials for a new ranking. */
#include "TROPHY.H"

unsigned hit_count = 0;
int summary_tile = 1731;
unsigned count_5635 = 0;
unsigned count_4945 = 0;

#define EMPTY_RANK { 0, {'A', 'A', 'A'}, {0} }
struct score_table high_scores = {
    0, 0, 0, 0, EMPTY_RANK, EMPTY_RANK, EMPTY_RANK, EMPTY_RANK, EMPTY_RANK
};

unsigned current_5635 = 0;
unsigned current_4945 = 0;
unsigned current_6658 = 0;
unsigned current_4260 = 0;
unsigned current_score = 0;
unsigned new_rank = 0;
int rank_cursor = 0;
unsigned char initials[3] = {'A', 'A', 'A'};
int rank_clock = 0;
char *score_text_buffer = score_scratch;
