/* Uninitialized storage. The arrays have separate positions in Deer's data object. */
#include "INPUT.H"
#include "INTERPOL.H"
#include "ANIMATE.H"
#include "SOUNDTBL.H"
#include "LEXER.H"
#include "PREDICT.H"
#include "CDROM.H"
#include "DBGVAR.H"
#include "CFGVARS.H"
#include "FOG.H"

struct player_record players[16];
char quote_text[192][64];
char *user_quote;
short user_quote_time;
char actor_type[9216];
short frags[16][16];
long crctable[256];
/* Actor and player selected by the script interpreter. */
int *g_t;
struct sprite_record *g_sp;
short g_i, g_p;
struct user_defs ud;
int gravity;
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
short numanimwalls, numcyclers, camsprite;
char earthquaketime;
int tempwallptr, max_armour_amount;
short ufospawn, ufocnt, hulkspawn;
unsigned char redraw_page, redraw_status;

/* Local input, one synchronized frame and the 256-frame input history. */
struct input loc, sync[16], input_fifo[256][16];
long vel, svel, angvel, horiz;
int avgfvel, avgsvel, avgavel, avghorz;
unsigned avgbits;
int move_fifo_plc, move_fifo_send_plc, fake_move_fifo_plc, move_fifo_end[16];
int syncvaltail, syncvaltottail, syncvalhead[16];
int myminlag[16], mymaxlag, other_min_lag;
int ototalclock, lockclock;
char syncstat, ready2send;
long lastsendtime[16];

/* Local prediction and the last 256 moves. */
int myx, omyx, myxvel, myy, omyy, myyvel, myz, omyz, myzvel;
short myang, omyang, mycursectnum, myhoriz, omyhoriz, myhorizoff, omyhorizoff;
short myjumpingcounter;
char myjumpingtoggle, myonground, myhardlanding, myreturntocenter;

/* Backups are indexed by the low eight bits of the prediction cursor. */
int myxbak[256], myybak[256], myzbak[256], myhorizbak[256];
short myangbak[256];

/* The scanner copies the current word here. Label storage is allocated separately. */
char *text_cursor, *labels, token_buffer[2048];
int label_count;
short line_number;

/* Hunt mirror lookup, floor sector list and speech state. */
unsigned char mirror_palette[256];
short mirror_sectors[68], mirror_count;
unsigned feedback_flags;
int feedback_mode;

/* MSCDEX drive list and the DPMI real-mode call frame. */
unsigned char cd_drives[26];
struct real_request cd_request;
unsigned short cd_dos_offset, cd_dos_selector, cd_dos_segment;

union debug_storage debug;
struct setup_state setup;

/* Saved cursor positions and palette pointers survive menu changes. */
int current_menu;
short last_zero, last_fifty;
char *saved_0, *saved_30, *saved_33, *saved_23, *saved_8;
char load_from_group_only;
