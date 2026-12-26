#include "TROPHY.H"

void save_best_scores(void)
{
    int fd = open_scores(score_file, 0x222, 0x180);
    if (fd == -1)
        print_notice(save_open_error);
    else {
        seek_scores(fd, 0, 0);
        if (current_5635 > high_scores.best_5635)
            high_scores.best_5635 = current_5635;
        if (current_4945 > high_scores.best_4945)
            high_scores.best_4945 = current_4945;
        if (current_6658 > high_scores.best_6658)
            high_scores.best_6658 = current_6658;
        if (current_4260 > high_scores.best_4260)
            high_scores.best_4260 = current_4260;
        seek_scores(fd, 0, 0);
        if (write_scores(fd, &high_scores, sizeof(high_scores)) != sizeof(high_scores)) {
            print_notice(save_write_error);
            close_scores(fd);
            return;
        }
        close_scores(fd);
        new_rank = 0;
    }
}
