/* Watcom's _enable intrinsic emits STI followed by CLD. The original
 * service leaves the caller's direction flag unchanged. */
extern void enable_interrupts(void);
#pragma aux enable_interrupts = "sti" modify exact [];

void _enable(void)
{
    enable_interrupts();
}
