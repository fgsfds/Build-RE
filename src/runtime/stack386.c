extern volatile unsigned _STACKLOW;

/* Volatile keeps the subtraction in memory. Saving a register would
 * lower ESP before the query. */
extern unsigned current_stack_pointer(void);
#pragma aux current_stack_pointer = value [esp] modify exact [];

unsigned stackavail(void);
#pragma aux stackavail modify exact [eax];
unsigned stackavail(void)
{
    return current_stack_pointer() - _STACKLOW;
}
