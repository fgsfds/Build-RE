/* Restored from the original Deer RDH.EXE instructions. See docs/RDH.md. */
#include "DBGTEXT.H"
#include "PLAYER.H"

extern short myconnectindex, view_player;
extern int debug_vars[5], debug_x, debug_y;
extern char debug_buffer[];
extern const char source_name[];
extern const char debug_format0[], debug_format1[], debug_format2[], debug_format3[], debug_format4[];

void verify_buffer(char *, int, int, const char *, int, int);
#pragma aux verify_buffer modify exact [eax ebx ecx edx]

/* Watcom loads the angle row's color in EBX before the shade in ECX.
 * The last horizon store precedes the debug call's argument setup.
 * Both constraints emit zero instructions. */
void debug_barrier(void);
#pragma aux debug_barrier = modify exact [];
int angle_color(int);
#pragma aux angle_color = parm nomemory [ebx] value [ebx] modify exact nomemory [];

void draw_player_debug(void)
{
    int color;

    debug_vars[0] = players[myconnectindex].posx;
    debug_location((unsigned)source_name, 53);
    sprintf(debug_buffer, debug_format0, debug_vars[0]);
    print_text(debug_x, debug_y + 8, 31, -21, debug_buffer, 1);
    verify_buffer(debug_buffer, 0, 32, source_name, 55, 32);

    debug_vars[1] = players[myconnectindex].posy;
    debug_location((unsigned)source_name, 58);
    sprintf(debug_buffer, debug_format1, debug_vars[1]);
    print_text(debug_x, debug_y + 16, 31, -21, debug_buffer, 1);
    verify_buffer(debug_buffer, 0, 32, source_name, 60, 32);

    debug_vars[2] = players[myconnectindex].ang;
    debug_location((unsigned)source_name, 63);
    sprintf(debug_buffer, debug_format2, debug_vars[2]);
    color = angle_color(31);
    print_text(debug_x, debug_y + 24, color, -21, debug_buffer, 1);
    verify_buffer(debug_buffer, 0, 32, source_name, 65, 32);

    debug_location((unsigned)source_name, 67);
    sprintf(debug_buffer, debug_format3, debug_vars[3]);
    print_text(debug_x, debug_y + 32, 31, -21, debug_buffer, 1);
    verify_buffer(debug_buffer, 0, 32, source_name, 69, 32);

    debug_vars[4] = players[view_player].horiz;
    debug_barrier();
    debug_location((unsigned)source_name, 72);
    sprintf(debug_buffer, debug_format4, debug_vars[4]);
    print_text(debug_x, debug_y + 40, 31, -21, debug_buffer, 1);
    verify_buffer(debug_buffer, 0, 32, source_name, 74, 32);
}
