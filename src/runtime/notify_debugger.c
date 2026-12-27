/* The far-pointer ABI matches Deer-RE e82f4c0 and the fatal-error caller. */
volatile unsigned char __WD_Present = 0;

/* WVIDEO recognizes the six bytes skipped after INT 3. Watcom passes
   the far pointer on the stack and the caller removes both slots. */
extern void signal_wvideo(const char __far *);
#pragma aux signal_wvideo = "int 3" "jmp short done" "db 'WVIDEO'" "done:" \
    parm caller [];

int __EnterWVIDEO(const char __far *);
#pragma aux __EnterWVIDEO parm [dx eax] modify exact [eax edx];
int __EnterWVIDEO(const char __far *message)
{
    if (__WD_Present) {
        signal_wvideo(message);
        return 1;
    }
    return 0;
}
