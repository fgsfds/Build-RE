extern void lot7p_remove_voice_irq(int);
#pragma aux lot7p_remove_voice_irq parm [eax] modify exact [eax]
void lot7p_music_operation_34000(int first,int second)
{
    if (first!=second) lot7p_remove_voice_irq(second);
    lot7p_remove_voice_irq(first);
}
int lot7p_voice_pair_code_end(void) { return 0; }
