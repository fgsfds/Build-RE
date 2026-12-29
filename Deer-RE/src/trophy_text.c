/* Scores, initials, the trip summary and the scope warning.
 * Keep the original dword spacing, including separate copies of identical messages. */
#include "TROPHY.H"

#pragma data_seg("_DATA", "DATA")

/* Both score screens format into this writable run of 42 spaces. */
char score_scratch[44] = "                                          ";

const char score_file[8] = "scores";
const char save_open_error[44] = "ghtrophy_savebestscores cant open scores";
const char save_write_error[44] = "ghtrophy_savebestscores err write scores";
const char load_open_error[44] = "ghtrophy_loadbestscores cant open scores";
const char load_read_error[40] = "ghtrophy_loadbestscores err read scores";
const char hit_index_label[20] = "ghtrophy_isakill 01";
const char hit_pointer_label[20] = "ghtrophy_isakill 02";
const char trophy_index_label[20] = "ghtrophy_addkill 03";
const char trophy_pointer_label[20] = "ghtrophy_addkill 04";
const char copy_error[32] = "ghtrophy_rscopysrcdest null ptr";

const char top_five[12] = "TOP FIVE";
const char trophy_source[12] = "ghtrophy.c";
const char character_format[4] = "%c";
const char score_format[4] = "%5d";
static const char blank_before_exit_hint[4] = "";
const char exit_hint[20] = "PRESS ESC WHEN DONE";

const char trip_heading[32] = "SO FAR IN THIS HUNTIN' TRIP...";
const char best_heading[28] = "YOUR BEST TOTALS TO DATE...";
static const char blank_before_deer_format[4] = "";
const char deer_format[24] = "BEST DEER:    %2d PTS";
const char boar_format[24] = "BEST BOAR:    %3d  LB";
const char turkey_format[24] = "MOST TURKEYS: %2d    ";
const char duck_format[24] = "MOST DUCKS:   %2d    ";
const char praise_high[12] = "YEAH BABY !";
static const char blank_before_praise_mid[4] = "";
const char praise_mid[12] = "NICE WORK !";
static const char blank_before_praise_low[4] = "";
const char praise_low[12] = "GOOD JOB !";
const char praise_none[16] = "KEEP TRYIN' !";
const char range_format[24] = "BEST RANGE SCORE: %5d";

const char scope_error[36] = "ghrender_preparescope: delta < 0";
