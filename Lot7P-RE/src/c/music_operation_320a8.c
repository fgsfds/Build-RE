extern void lot7p_gf1_disable_timer2(void);
#pragma aux lot7p_gf1_disable_timer2 modify exact [eax]
void lot7p_music_operation_320a8(void)
{
    lot7p_gf1_disable_timer2();
}
