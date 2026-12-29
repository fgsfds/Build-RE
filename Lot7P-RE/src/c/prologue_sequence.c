/* Screen resources 121 through 133 wait for Esc, Space or either
   Enter key. The keyboard interrupt can update the flags at any time. */
extern volatile unsigned char lot7p_input_state[256];
extern void lot7p_show_resource(int);
#pragma aux lot7p_show_resource parm [eax] modify exact [eax]
extern void lot7p_play_sound(int, int, int);
#pragma aux lot7p_play_sound parm [eax] [edx] [ebx] modify exact [eax ebx edx]
extern void lot7p_setup_display(void);
#pragma aux lot7p_setup_display modify exact [eax]
extern void video_mode(unsigned);
#pragma aux video_mode = "int 10h" parm [eax] modify exact [eax]

void lot7p_show_prologue_screens(void)
{
    int screen;
    screen = 121;
    video_mode(0x13);
    goto show;
    for (;;) {
        lot7p_input_state[1] = 0;
        lot7p_input_state[57] = 0;
        lot7p_input_state[28] = 0;
        lot7p_input_state[156] = 0;
        if (++screen >= 134)
            break;
show:
        lot7p_show_resource(screen);
        lot7p_play_sound(55, 0, 10);
        while (!lot7p_input_state[1] && !lot7p_input_state[57] &&
               !lot7p_input_state[28] && !lot7p_input_state[156])
            ;
    }
    lot7p_setup_display();
}
