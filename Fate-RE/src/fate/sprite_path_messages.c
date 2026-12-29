/* Keep the original spellings and the dword boundaries of the two groups. */
#pragma data_seg("_DATA", "DATA")
const char destination_scan_limit_message[] = " LANCE: PATH_MOV CANT FIND TERM!";
const char destination_search_limit_message[] = " LANCE: PATH_MOV CANT FIND DEST NAV POINT! ";
const char sprite_scan_limit_message[] = " LANCE: PATH_MOV CANT FINE TERM! ";
const char sprite_search_limit_message[49] = " LANCE: PATH_MOV CANT FIND SPRITES NAV POINT! ";

char route_bad_waypoint[] = "ITO_AI:BAD PT SECT! Zone#%d   Pt#%d  X=%ld, Y=%ld";
char route_missing_terminator[54] = " LANCE: ITO_AI CAN'T FIND TERM FOR DPOS[]! ZONE = %d";
#pragma data_seg()
