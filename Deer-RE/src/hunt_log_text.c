/* Hunt log formats and sprite, player, wall and sector diagnostics.
 * Keep the original dword spacing, including separate copies of identical messages. */
#pragma data_seg("_DATA", "DATA")

const char hunt_log_source[8] = "rrgh.c";
const char debug_format0[24] = " 0] PLR X       : %05d";
const char debug_format1[24] = " 1] PLR Y       : %05d";
const char debug_format2[24] = " 2] PLR ANG     : %05d";
const char debug_format3[24] = " 3] UPDTE STSBR : %05d";
const char debug_format4[24] = " 4] PLR HORIZ   : %05d";

const char open_mode[4] = "w+t";
const char log_name[12] = "rrgh.log";
const char notice_format[8] = "%s \n";
const char pair_format[8] = "%s %d\n";

const char stat_change_trace[28] = "rrgh_changespritestat 01";
const char sprite_index_error[28] = "rrgh_verifysprindex failed";
const char sprite_pointer_error[28] = "rrgh_verifysprptr failed";
const char player_index_error[28] = "rrgh_verifyplrindex failed";
const char player_pointer_error[28] = "rrgh_verifyplrptr failed";
const char wall_index_error[28] = "rrgh_verifywallindex failed";
const char wall_pointer_error[28] = "rrgh_verifywallptr failed";
const char sector_index_error[28] = "rrgh_verifysectindex failed";
const char sector_pointer_error[28] = "rrgh_verifysectptr failed";
const char tree_trace[16] = "rrgh_isatree 01";
const char wall_normal_trace[20] = "rrgh_wallnormal 01";

const char escape_wall_trace1[32] = "ghcons_isanimalescapewall 01";
const char escape_wall_trace2[32] = "ghcons_isanimalescapewall 02";
const char escape_sector_trace1[32] = "ghcons_isanimalescapesect 01";
const char escape_sector_trace2[32] = "ghcons_isanimalescapesect 02";
const char new_spot_trace1[24] = "ghcons_findnewspot 01";
const char new_spot_trace2[24] = "ghcons_findnewspot 02";
const char new_spot_trace3[24] = "ghcons_findnewspot 03";
const char new_spot_trace4[24] = "ghcons_findnewspot 04";
