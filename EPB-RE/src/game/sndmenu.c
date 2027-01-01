#if !defined(__WATCOMC__) || !defined(__386__) || !defined(__DOS__)
#error The menu sound stack read requires the original 32-bit Watcom DOS ABI.
#endif

/* DOS menu sound preview. SS and DS share the flat address space.
 * The original copies sixteen words but wraps the cursor modulo 17.
 * At byte offset 32 the DOS address names the saved EBP low word.
 * Use an integer byte address and a volatile native memory read. */
struct Sequence {
    short id[16];
};

typedef char CheckSoundFrame[sizeof(struct Sequence) == 32 && sizeof(unsigned long) == 4 &&
                            sizeof(void *) == 4 ? 1 : -1];

extern struct Sequence menu_samples;
extern unsigned char next_sample;
extern void sound(short);

void intomenusounds(void)
{
    struct Sequence samples = menu_samples;
    sound(*(volatile short *)((unsigned long)(void *)&samples.id[0] +
                              ((unsigned)next_sample++ << 1)));
    next_sample %= 17;
}
