/* Restored from the original Deer RDH.EXE instructions; see docs/RDH.md. */
extern const char stat_change_trace[];
int engine_change_stat(short,short);
#pragma aux engine_change_stat modify exact [eax edx]
void trace_sprite_index(short,const char *);
#pragma aux trace_sprite_index modify exact [eax]
int change_sprite_stat(short i,short stat) {
    trace_sprite_index(i,stat_change_trace);
    return engine_change_stat(i,stat);
}
