#include "TROPHY.H"

extern const char top_five[], character_format[], score_format[], exit_hint[];
extern volatile unsigned char keys[256];
void menu_text(int, int, int, int, const char *);
#pragma aux menu_text modify exact [eax ebx ecx edx]
unsigned char read_initial_key(void);
#pragma aux read_initial_key modify exact [eax]

void edit_score_initials(void)
{
    int changed = 0, blink, spacing, x, y;
    unsigned char ch = read_initial_key();
    if (ch != ' ') {
        changed = 1;
        switch (rank_cursor) {
            case 0:
                initials[0] = ch;
                break;
            case 1:
                initials[1] = ch;
                break;
            case 2:
                initials[2] = ch;
                break;
        }
    }
    blink = 0;
    if ((int)totalclock - rank_clock > 30) {
        blink = 1;
        rank_clock = totalclock;
    }
    spacing = 18;
    x = 100;
    menu_text(160, 22, 0, 0, top_five);
    y = 44;
    if (new_rank) {
        if (!blink || rank_cursor != 0) {
            debug_line((unsigned)trophy_source, 482);
            format_text(score_text_buffer, character_format, initials[0]);
            draw_text(x + 0, y + (new_rank - 1) * spacing, score_text_buffer, 0);
        }
        if (!blink || rank_cursor != 1) {
            debug_line((unsigned)trophy_source, 486);
            format_text(score_text_buffer, character_format, initials[1]);
            draw_text(x + 14, y + (new_rank - 1) * spacing, score_text_buffer, 0);
        }
        if (!blink || rank_cursor != 2) {
            debug_line((unsigned)trophy_source, 490);
            format_text(score_text_buffer, character_format, initials[2]);
            draw_text(x + 28, y + (new_rank - 1) * spacing, score_text_buffer, 0);
        }
        switch (new_rank) {
            case 1:
                high_scores.rank_one.initials[0] = initials[0];
                high_scores.rank_one.initials[1] = initials[1];
                high_scores.rank_one.initials[2] = initials[2];
                break;
            case 2:
                high_scores.rank_two.initials[0] = initials[0];
                high_scores.rank_two.initials[1] = initials[1];
                high_scores.rank_two.initials[2] = initials[2];
                break;
            case 3:
                high_scores.rank_three.initials[0] = initials[0];
                high_scores.rank_three.initials[1] = initials[1];
                high_scores.rank_three.initials[2] = initials[2];
                break;
            case 4:
                high_scores.rank_four.initials[0] = initials[0];
                high_scores.rank_four.initials[1] = initials[1];
                high_scores.rank_four.initials[2] = initials[2];
                break;
            case 5:
                high_scores.rank_five.initials[0] = initials[0];
                high_scores.rank_five.initials[1] = initials[1];
                high_scores.rank_five.initials[2] = initials[2];
                break;
        }
    }
    if (new_rank != 1) {
        debug_line((unsigned)trophy_source, 526);
        format_text(score_text_buffer, character_format, high_scores.rank_one.initials[0]);
        draw_text(x + 0, y + 0 * spacing, score_text_buffer, 0);
        debug_line((unsigned)trophy_source, 528);
        format_text(score_text_buffer, character_format, high_scores.rank_one.initials[1]);
        draw_text(x + 14, y + 0 * spacing, score_text_buffer, 0);
        debug_line((unsigned)trophy_source, 530);
        format_text(score_text_buffer, character_format, high_scores.rank_one.initials[2]);
        draw_text(x + 28, y + 0 * spacing, score_text_buffer, 0);
    }
    debug_line((unsigned)trophy_source, 533);
    format_text(score_text_buffer, score_format, high_scores.rank_one.score);
    draw_text(x + 74, y + 0 * spacing, score_text_buffer, 0);
    if (new_rank != 2) {
        debug_line((unsigned)trophy_source, 540);
        format_text(score_text_buffer, character_format, high_scores.rank_two.initials[0]);
        draw_text(x + 0, y + 1 * spacing, score_text_buffer, 0);
        debug_line((unsigned)trophy_source, 542);
        format_text(score_text_buffer, character_format, high_scores.rank_two.initials[1]);
        draw_text(x + 14, y + 1 * spacing, score_text_buffer, 0);
        debug_line((unsigned)trophy_source, 544);
        format_text(score_text_buffer, character_format, high_scores.rank_two.initials[2]);
        draw_text(x + 28, y + 1 * spacing, score_text_buffer, 0);
    }
    debug_line((unsigned)trophy_source, 547);
    format_text(score_text_buffer, score_format, high_scores.rank_two.score);
    draw_text(x + 74, y + 1 * spacing, score_text_buffer, 0);
    if (new_rank != 3) {
        debug_line((unsigned)trophy_source, 554);
        format_text(score_text_buffer, character_format, high_scores.rank_three.initials[0]);
        draw_text(x + 0, y + 2 * spacing, score_text_buffer, 0);
        debug_line((unsigned)trophy_source, 556);
        format_text(score_text_buffer, character_format, high_scores.rank_three.initials[1]);
        draw_text(x + 14, y + 2 * spacing, score_text_buffer, 0);
        debug_line((unsigned)trophy_source, 558);
        format_text(score_text_buffer, character_format, high_scores.rank_three.initials[2]);
        draw_text(x + 28, y + 2 * spacing, score_text_buffer, 0);
    }
    debug_line((unsigned)trophy_source, 561);
    format_text(score_text_buffer, score_format, high_scores.rank_three.score);
    draw_text(x + 74, y + 2 * spacing, score_text_buffer, 0);
    if (new_rank != 4) {
        debug_line((unsigned)trophy_source, 568);
        format_text(score_text_buffer, character_format, high_scores.rank_four.initials[0]);
        draw_text(x + 0, y + 3 * spacing, score_text_buffer, 0);
        debug_line((unsigned)trophy_source, 570);
        format_text(score_text_buffer, character_format, high_scores.rank_four.initials[1]);
        draw_text(x + 14, y + 3 * spacing, score_text_buffer, 0);
        debug_line((unsigned)trophy_source, 572);
        format_text(score_text_buffer, character_format, high_scores.rank_four.initials[2]);
        draw_text(x + 28, y + 3 * spacing, score_text_buffer, 0);
    }
    debug_line((unsigned)trophy_source, 575);
    format_text(score_text_buffer, score_format, high_scores.rank_four.score);
    draw_text(x + 74, y + 3 * spacing, score_text_buffer, 0);
    if (new_rank != 5) {
        debug_line((unsigned)trophy_source, 582);
        format_text(score_text_buffer, character_format, high_scores.rank_five.initials[0]);
        draw_text(x + 0, y + 4 * spacing, score_text_buffer, 0);
        debug_line((unsigned)trophy_source, 584);
        format_text(score_text_buffer, character_format, high_scores.rank_five.initials[1]);
        draw_text(x + 14, y + 4 * spacing, score_text_buffer, 0);
        debug_line((unsigned)trophy_source, 586);
        format_text(score_text_buffer, character_format, high_scores.rank_five.initials[2]);
        draw_text(x + 28, y + 4 * spacing, score_text_buffer, 0);
    }
    debug_line((unsigned)trophy_source, 589);
    format_text(score_text_buffer, score_format, high_scores.rank_five.score);
    draw_text(x + 74, y + 4 * spacing, score_text_buffer, 0);
    if (keys[33] || keys[1]) {
        keys[33] = 0;
        keys[1] = 0;
        --rank_cursor;
    } else if (changed || keys[34] || keys[3]) {
        keys[34] = 0;
        keys[3] = 0;
        ++rank_cursor;
    }
    if (rank_cursor < 0)
        rank_cursor = 2;
    if (rank_cursor > 2)
        rank_cursor = 0;
    if (new_rank)
        draw_text(86, 146, exit_hint, 0);
}
