/* Restored from the original Deer RDH.EXE instructions; see docs/RDH.md. */
extern const char sprite_index_error[];
void print_notice(const char *);
#pragma aux print_notice modify exact [eax]
void game_exit(const char *);
#pragma aux game_exit modify exact [eax]
void trace_sprite_index(short,const char *);
#pragma aux trace_sprite_index modify exact [eax]
void trace_sprite_index(short index,const char *text) {
    if(index<0 || index>=4096) {
        print_notice(text);
        game_exit(sprite_index_error);
    }
}
