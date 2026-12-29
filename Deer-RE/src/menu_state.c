/* The exit key latch, saved slot and ten animation fields are persistent
 * menu state. A menu reset leaves the last two clocks and the event alone. */
#include "MENU.H"

int escape_latch = 0;
short lastsavedpos = -1;
int quittimer = 0;
struct menu_actor menu_actor = {0};
int previous_menu = 0;
int wupass = 0;
short bike_turn = 0;
