/* One allocation holds the command-line text followed by the vector.
   As in Fate-RE's initialize_arguments, the game keeps the original count
   even if allocation fails. Watcom 9.01 generates the copy including ES. */
extern char *lot7p_raw_command_line, *lot7p_program_name;
extern char **lot7p_argument_vector, **lot7p_game_argument_vector;
extern int lot7p_argument_count, lot7p_game_argument_count;
unsigned lot7p_parse_command_arguments(char *, char **, char **);
void *lot7p_allocate_memory(unsigned long);
void *_inline_memcpy(void *, const void *, unsigned);

void lot7p_build_command_arguments(void)
{
    unsigned count, length;
    char *end, *copy;

    count = lot7p_parse_command_arguments(lot7p_raw_command_line, 0, &end) + 1;
    length = (unsigned)(end - lot7p_raw_command_line) + 1;
    copy = lot7p_allocate_memory(count * sizeof(char *) + sizeof(char *) + length);
    if (copy) {
        lot7p_argument_vector = (char **)(copy + length);
        _inline_memcpy(copy, lot7p_raw_command_line, length);
        lot7p_argument_vector[0] = lot7p_program_name;
        lot7p_parse_command_arguments(copy, lot7p_argument_vector + 1, &end);
        lot7p_argument_vector[count] = 0;
        lot7p_argument_count = count;
    } else {
        lot7p_argument_vector = 0;
        lot7p_argument_count = 0;
    }
    lot7p_game_argument_count = count;
    lot7p_game_argument_vector = lot7p_argument_vector;
}
