#include "TROPHY.H"

void insert_high_score(void)
{
    struct score_record first, second, third, fourth, fifth;
    new_rank = 0;
    rank_cursor = 0;
    rank_clock = totalclock;
    if (current_score > high_scores.rank_one.score) {
        first.score = current_score;
        copy_score_record(&high_scores.rank_one, &second);
        copy_score_record(&high_scores.rank_two, &third);
        copy_score_record(&high_scores.rank_three, &fourth);
        copy_score_record(&high_scores.rank_four, &fifth);
        new_rank = 1;
    } else if (current_score > high_scores.rank_two.score) {
        copy_score_record(&high_scores.rank_one, &first);
        second.score = current_score;
        copy_score_record(&high_scores.rank_two, &third);
        copy_score_record(&high_scores.rank_three, &fourth);
        copy_score_record(&high_scores.rank_four, &fifth);
        new_rank = 2;
    } else if (current_score > high_scores.rank_three.score) {
        copy_score_record(&high_scores.rank_one, &first);
        copy_score_record(&high_scores.rank_two, &second);
        third.score = current_score;
        copy_score_record(&high_scores.rank_three, &fourth);
        copy_score_record(&high_scores.rank_four, &fifth);
        new_rank = 3;
    } else if (current_score > high_scores.rank_four.score) {
        copy_score_record(&high_scores.rank_one, &first);
        copy_score_record(&high_scores.rank_two, &second);
        copy_score_record(&high_scores.rank_three, &third);
        fourth.score = current_score;
        copy_score_record(&high_scores.rank_four, &fifth);
        new_rank = 4;
    } else if (current_score > high_scores.rank_five.score) {
        copy_score_record(&high_scores.rank_one, &first);
        copy_score_record(&high_scores.rank_two, &second);
        copy_score_record(&high_scores.rank_three, &third);
        copy_score_record(&high_scores.rank_four, &fourth);
        new_rank = 5;
        fifth.score = current_score;
    }
    if (new_rank) {
        copy_score_record(&first, &high_scores.rank_one);
        copy_score_record(&second, &high_scores.rank_two);
        copy_score_record(&third, &high_scores.rank_three);
        copy_score_record(&fourth, &high_scores.rank_four);
        copy_score_record(&fifth, &high_scores.rank_five);
    }
}
