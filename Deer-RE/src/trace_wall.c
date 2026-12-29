/* Restored from the original Deer RDH.EXE instructions; see docs/RDH.md. */
struct wall {int x,y;short point2,nextwall,nextsector,cstat,picnum,overpicnum;char tail[12];};
extern const char wall_pointer_error[];
void print_notice(const char *);
#pragma aux print_notice modify exact [eax]
void game_exit(const char *);
#pragma aux game_exit modify exact [eax]
void trace_wall(struct wall *,const char *);
#pragma aux trace_wall modify exact [eax]
void trace_wall(struct wall * index,const char *text) {
    if(!index) {
        print_notice(text);
        game_exit(wall_pointer_error);
    }
}
