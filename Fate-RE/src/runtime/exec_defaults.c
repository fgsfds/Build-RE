/* Environment ownership precedes the EXEC block used by spawn_backend.asm.
 * Each DOS far address consists of a 32-bit offset and a 16-bit selector. */
char **_environ = 0;
unsigned char *__env_mask = 0;

unsigned long exec_environment = 0;
unsigned short exec_environment_selector = 0;
unsigned long exec_command_tail = 0;
unsigned short exec_command_selector = 0;
unsigned long exec_fcb1_offset = 0;
unsigned short exec_fcb1_selector = 0;
unsigned long exec_fcb2_offset = 0;
unsigned short exec_fcb2_selector = 0;
unsigned long exec_reserved_1 = 0;
unsigned long exec_reserved_2 = 0;

unsigned long exec_saved_stack_pointer = 0;
unsigned short exec_saved_stack_selector = 0;
unsigned short exec_saved_data_selector = 0;
