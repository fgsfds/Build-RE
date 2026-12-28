/* Original Deer action names in configuration order. */
#include "ACTIONS.H"

#define ACTION_TEXT(name) #name,
const char *action_names[ACTION_COUNT] = {
    GAME_ACTIONS(ACTION_TEXT)
};
#undef ACTION_TEXT
