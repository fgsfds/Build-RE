/* Watcom startup calls this wrapper once, after running initializers. */
extern unsigned long lot7p_scratch_size;
extern unsigned char *lot7p_scratch_end;
extern int lot7p_game_argument_count;
extern char **lot7p_game_argument_vector;
extern unsigned lot7p_available_stack_bytes(void);
#pragma aux lot7p_available_stack_bytes modify exact [eax]
extern void lot7p_initialize_heap_growth(void);
#pragma aux lot7p_initialize_heap_growth modify exact [eax]
extern int lot7p_game_main(int, char **);
#pragma aux lot7p_game_main modify exact [eax edx]
extern void lot7p_exit(int);
#pragma aux lot7p_exit aborts parm [eax] modify exact [eax edx]
extern void *reserve_workspace(unsigned);
#pragma aux reserve_workspace = "sub esp,eax" parm nomemory [eax] value [esp] modify exact nomemory [esp]

#pragma aux lot7p_main_wrapper modify exact [eax]
void lot7p_main_wrapper(void)
{
    unsigned long size;
    unsigned char *space;
    size = (lot7p_scratch_size + 3) & ~3UL;
    if (size < lot7p_available_stack_bytes())
        space = reserve_workspace(size);
    else
        space = 0;
    /* Only the allocation is rounded. Save the end of the requested span. */
    size = lot7p_scratch_size;
    lot7p_scratch_end = (unsigned char *)((unsigned long)space + size);
    lot7p_initialize_heap_growth();
    lot7p_exit(lot7p_game_main(lot7p_game_argument_count, lot7p_game_argument_vector));
}
