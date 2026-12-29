#include "TROPHY.H"

void load_best_scores(void)
{
    int fd;
    fd = open_scores(score_file, 0x202);
    if (fd == -1) {
        print_notice(load_open_error);
        return;
    }
    seek_scores(fd, 0, 0);
    if (read_scores(fd, &high_scores, sizeof(high_scores)) == -1) {
        print_notice(load_read_error);
        close_scores(fd);
        return;
    }
    close_scores(fd);
}
