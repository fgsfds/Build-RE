/* Adapted from Fate-RE 58b153fb, src/runtime/notify_debugger.c. */
unsigned char __WD_Present = 0;

/* WVIDEO recognizes the six bytes skipped by the jump after the trap. */
extern void notify_debugger(const char *, unsigned);
#pragma aux notify_debugger = "push edx" "push eax" "int 3" "jmp short done" "db 'WVIDEO'" \
    "done:" parm [eax] [edx] modify exact [];
/* Drop the far pointer after loading the success result in EAX. */
extern void release_arguments(int);
#pragma aux release_arguments = "add esp,8" parm [eax] modify exact [];

int __EnterWVIDEO(const char __far *);
#pragma aux __EnterWVIDEO parm [dx eax] modify exact [eax edx];
int __EnterWVIDEO(const char __far *message)
{
    if (__WD_Present) {
        notify_debugger((const char *)message, (__segment)message);
        release_arguments(1);
        return 1;
    }
    return 0;
}
