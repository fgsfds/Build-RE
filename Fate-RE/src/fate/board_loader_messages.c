/* Both board entry points use two distinct copies of the missing-board text. */
#pragma data_seg("_DATA", "DATA")
const char destination_map_extension[] = ".map";
const char modified_map_extension[] = ".mod";
const char numbered_board_extension[] = ".G%.2i";
const char custom_start_missing_board[] = "\n PREPNEW(): Board Not Found \n";
const char default_start_missing_board[] = "\n PREPNEW(): Board Not Found \n";
const char door_limit_message[37] = "PREPAREB: TOO MANY DOORS ON MAP# %d";

const char numbered_extension[] = ".G%.2i";
const char custom_start_missing_numbered_board[] = "\n PREPNEW(): Board Not Found \n";
const char default_start_missing_numbered_board[34] = "\n PREPNEW(): Board Not Found \n";

const char board_not_found_message[] = "Board not found\n";
const char board_door_limit_message[39] = "PREPAREB: TOO MANY DOORS ON MAP# %d";
const char door_sound[16] = "updowndr.wav";
char status_depletion_sound[] = "death.wav";
#pragma data_seg()
