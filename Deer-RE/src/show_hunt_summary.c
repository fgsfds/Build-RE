#include "TROPHY.H"

extern const char trip_heading[], best_heading[], deer_format[], boar_format[], turkey_format[],
    duck_format[], praise_high[], praise_mid[], praise_low[], praise_none[], range_format[];

extern unsigned count_in_esi(unsigned);
#pragma aux count_in_esi = parm [esi] value [esi] modify exact [];

void show_hunt_summary(int mode)
{
    unsigned boar, deer, ducks, turkeys, range;
    if (mode == 2) {
        edit_score_initials();
        return;
    }
    rotate_sprite(160L << 16, 0, 65536, 0, summary_tile, 0, 0, 90, 0, 0, screen_width - 1,
                  screen_height - 1);
    if (mode == 1) {
        deer = high_scores.best_5635;
        boar = high_scores.best_4945;
        ducks = high_scores.best_4260;
        range = high_scores.rank_one.score;
        turkeys = high_scores.best_6658;
    } else {
        deer = current_5635;
        boar = current_4945;
        ducks = current_4260;
        range = current_score;
        turkeys = current_6658;
    }
    if (deer > 0)
        rotate_sprite(4L << 16, 0, 0x9000, 0, 1741, 0, 0, 26, 0, 0, screen_width - 1,
                      screen_height - 1);
    if (boar > 0)
        rotate_sprite(98L << 16, 6L << 16, 0x9000, 0, 1740, 0, 0, 26, 0, 0, screen_width - 1,
                      screen_height - 1);
    if (turkeys > 0)
        rotate_sprite(172L << 16, 128L << 16, 0x6fa0, 0, 1743, 0, 0, 26, 0, 0, screen_width - 1,
                      screen_height - 1);
    if (ducks > 0)
        rotate_sprite(232L << 16, 128L << 16, 0x6fa0, 0, 1742, 0, 0, 26, 0, 0, screen_width - 1,
                      screen_height - 1);
    if (mode == 0)
        draw_text(4, 104, trip_heading, 0);
    else
        draw_text(4, 104, best_heading, 0);
    debug_line((unsigned)trophy_source, 671);
    format_text(score_text_buffer, deer_format, deer);
    draw_text(8, 122, score_text_buffer, 0);
    debug_line((unsigned)trophy_source, 673);
    format_text(score_text_buffer, boar_format, boar);
    draw_text(8, 136, score_text_buffer, 0);
    debug_line((unsigned)trophy_source, 675);
    format_text(score_text_buffer, turkey_format, turkeys);
    draw_text(8, 150, score_text_buffer, 0);
    debug_line((unsigned)trophy_source, 677);
    format_text(score_text_buffer, duck_format, ducks);
    draw_text(8, 164, score_text_buffer, 0);
    if (mode == 0) {
        unsigned count = count_in_esi(count_5635);
        count += count_4945;
        count += ducks;
        turkeys += count;
        if ((int)turkeys > 6) {
            draw_text(8, 182, praise_high, 0);
            goto done;
        }
        if ((int)turkeys > 4) {
            draw_text(8, 182, praise_mid, 0);
            return;
        }
        if ((int)turkeys >= 1) {
            draw_text(8, 182, praise_low, 0);
            return;
        }
        draw_text(8, 182, praise_none, 0);
        return;
    } else {
        debug_line((unsigned)trophy_source, 696);
        format_text(score_text_buffer, range_format, range);
        draw_text(8, 182, score_text_buffer, 0);
    }
done:;
}
