/* Uninitialized storage. The arrays have separate positions in Deer's data object. */
#include "INPUT.H"
#include "INTERPOL.H"
#include "ANIMATE.H"
#include "SOUNDTBL.H"
#include "LEXER.H"

struct player_record players[16];
char actor_type[9216];
short frags[16][16];
long crctable[256];
int *g_t;
int multimode, player_skill, level_number, gravity;
struct water_record water_sprites[4096];
short view_player, numplayers, myconnectindex;

struct hit_state hittype[4096];
/* Each moving sector indexes parallel offsets relative to its pivot. */
int msx[2048], msy[2048];
short connecthead, connectpoint2[16];
long *interpolation_targets[MAX_INTERPOLATIONS];
long interpolation_previous[MAX_INTERPOLATIONS], interpolation_saved[MAX_INTERPOLATIONS];

long animatecnt, *animateptr[MAXANIMATES];
long animategoal[MAXANIMATES], animatevel[MAXANIMATES];
short animatesect[MAXANIMATES];
int mouse_yaw;
short buttonstat;

struct sound_state sounds[SOUND_COUNT];
struct sound_owner owners[SOUND_COUNT][SOUND_VOICES];
unsigned char sound_flags[SOUND_COUNT];

/* Level entry and the ring of sprites waiting to be hidden. */
short spriteq[1024], spriteqloc;
short numanimwalls, numcyclers, camsprite, camerasprite, pause_on;
char end_of_game, earthquaketime;
int tempwallptr, const_visibility, coop, m_player_skill, max_armour_amount;
short ufospawn, ufocnt, hulkspawn;
long brightness;

/* Local input, one synchronized frame and the 256-frame input history. */
struct input loc, sync[16], input_fifo[256][16];
long vel, svel, angvel, horiz;
int avgfvel, avgsvel, avgavel, avghorz;
unsigned avgbits;
int movefifoplc, movefifosendplc, fakemovefifoplc, movefifoend[16];
int syncvaltail, syncvaltottail, syncvalhead[16];
int myminlag[16], mymaxlag, otherminlag;
int ototalclock, lockclock;
char syncstat, ready2send;
long lastsendtime[16];

/* The scanner copies the current word here. Label storage is allocated separately. */
char *text_cursor, *labels, token_buffer[2048];
int label_count;
short line_number;
