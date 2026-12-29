#include "TROPHY.H"

extern const char copy_error[];

void copy_score_record(struct score_record *src, struct score_record *dst)
{
    if (!src || !dst)
        print_notice(copy_error);
    else {
        dst->score = src->score;
        dst->initials[0] = src->initials[0];
        dst->initials[1] = src->initials[1];
        dst->initials[2] = src->initials[2];
    }
}
