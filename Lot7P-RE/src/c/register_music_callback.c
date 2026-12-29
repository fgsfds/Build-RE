/* Timer 2 receives the procedure address after the four phase offsets. */
typedef char code_address_model[sizeof(int (*)(void)) == 4 && sizeof(unsigned) == 4 ? 1 : -1];
extern int lot7p_do_note_vibrato(void);
extern int lot7p_gf1_enable_timer2(unsigned, int);
#pragma aux lot7p_gf1_enable_timer2 parm [eax] [edx] value [eax] modify exact [eax edx]

int timer_ticks(int);
#pragma aux timer_ticks = parm [edx] value [edx] modify exact [eax]

int lot7p_register_music_callback(void)
{
    int ticks = timer_ticks(187);
    return lot7p_gf1_enable_timer2((unsigned)lot7p_do_note_vibrato, ticks);
}

/* Supply the alignment before the next procedure. */
int lot7p_music_register_end(void) { return 0; }
