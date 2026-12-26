/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
typedef unsigned uint32;
extern unsigned char mc_stack_state;
void __pascal mc_raise(uint32);

uint32 mc_mark_stack_failure(void);
#pragma aux mc_mark_stack_failure modify exact [eax ebx ecx edx]

uint32 mc_mark_stack_failure(void)
{
    uint32 old = (mc_stack_state & 2) != 0;
    mc_stack_state |= 2;
    mc_raise(15);
    return old;
}
