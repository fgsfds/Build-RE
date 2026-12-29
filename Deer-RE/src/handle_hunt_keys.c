/* Restored from the original Deer RDH.EXE instructions; see docs/RDH.md. */
extern int hunt_pause;
extern int hunt_key_step;
extern volatile unsigned char KB_KeyDown[128];
void toggle_hunt_map(void);
#pragma aux toggle_hunt_map modify exact [eax]
void toggle_tics(void);
#pragma aux toggle_tics modify exact [eax]
unsigned char zero_bh(unsigned char);
#pragma aux zero_bh = parm nomemory [bh] value [bh] modify exact [];
unsigned char zero_ch(unsigned char);
#pragma aux zero_ch = parm nomemory [ch] value [ch] modify exact [];
int step_dx(int);
#pragma aux step_dx = parm nomemory [edx] value [edx] modify exact [];
int selector_ax(int);
#pragma aux selector_ax = parm nomemory [eax] value [eax] modify exact [];
/* The first five keys unlock the pause, map and frame-rate toggles.
 * These register constraints preserve byte stores and emit no instructions. */
void handle_hunt_keys(void)
{
    int step = hunt_key_step;
    switch (selector_ax(step)) {
        case 0:
            if (KB_KeyDown[31]) {
                KB_KeyDown[31] = zero_bh(0);
                step = step_dx(step) + 1;
                hunt_key_step = step;
                return;
            }
            break;
        case 1:
            if (KB_KeyDown[25]) {
                KB_KeyDown[25] = zero_ch(0);
                step = step_dx(step) + 1;
                hunt_key_step = step;
                return;
            }
            break;
        case 2:
            if (KB_KeyDown[24]) {
                KB_KeyDown[24] = zero_bh(0);
                step = step_dx(step) + 1;
                hunt_key_step = step;
                return;
            }
            break;
        case 3:
            if (KB_KeyDown[19]) {
                KB_KeyDown[19] = zero_ch(0);
                step = step_dx(step) + 1;
                hunt_key_step = step;
                return;
            }
            break;
        case 4:
            if (KB_KeyDown[37]) {
                KB_KeyDown[37] = zero_bh(0);
                step = step_dx(step) + 1;
                hunt_key_step = step;
                return;
            }
            break;
        case 5:
            if (KB_KeyDown[2]) {
                KB_KeyDown[2] = 0;
                *(unsigned char *)&hunt_pause ^= 1;
                step = 0;
            }
            if (KB_KeyDown[3]) {
                KB_KeyDown[3] = zero_bh(0);
                hunt_key_step = step;
                toggle_hunt_map();
                step = 0;
            }
            if (KB_KeyDown[4]) {
                KB_KeyDown[4] = zero_ch(0);
                hunt_key_step = step;
                toggle_tics();
                step = 0;
            }
            break;
    }
    hunt_key_step = step;
}
