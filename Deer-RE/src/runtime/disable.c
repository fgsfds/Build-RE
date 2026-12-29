/* The Build stereo driver disables interrupts during clock changes. */
extern void _disable(void);
#pragma intrinsic(_disable);

void runtime_disable(void);
#pragma aux runtime_disable "_disable_";

void runtime_disable(void)
{
    _disable();
}
