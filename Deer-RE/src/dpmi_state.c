/* The conventional-memory transfer buffer and real-mode interrupt stack
 * are allocated independently. Both selectors start clear. */
#include "DPMIMEM.H"

unsigned dos_stack = 0;
unsigned dos_stack_top = 0;
unsigned short stack_selector = 0;
long total_bytes = 0;
unsigned dpmi_buffer = 0;
unsigned short dpmi_selector = 0;
unsigned virtual_memory = 0;
unsigned available_memory = 0;
unsigned physical_memory = 0;
unsigned dos_memory = 0;
int cdromtime = 0;
