/* Wait for the seconds field to change, then count DOS time reads
   until the next change. The final read is part of the count. */
extern unsigned lot7p_delay_iterations;

/* Retain the widened sample in EAX. Discard the volatile DH alias so
   the measuring loop takes its byte from the saved sample. */
extern unsigned keep_esi(unsigned);
#pragma aux keep_esi = parm [esi] value [esi] modify exact []
extern unsigned keep_ebx(unsigned);
#pragma aux keep_ebx = parm [ebx] value [ebx] modify exact []
extern unsigned snapshot(unsigned);
#pragma aux snapshot = parm [eax] value [eax] modify exact [dh]

extern unsigned char dos_second(unsigned char);
#pragma aux dos_second = "int 21h" parm [ah] value [dh] modify exact [eax ecx edx]
/* In the measured loop the service number and interrupt stay together. */
extern unsigned char poll_second(void);
#pragma aux poll_second = "mov ah,2ch" "int 21h" value [dh] modify exact [eax ecx edx]

void lot7p_calibrate_delay(void)
{
    unsigned first, now, count;
    unsigned char mark, sample;

    first = keep_ebx(snapshot(dos_second(0x2c)));
    do {
        now = snapshot(dos_second(0x2c));
    } while (first == now);
    count = keep_esi(0);
    mark = now;
    do {
        sample = poll_second();
        ++count;
    } while (mark == sample);
    lot7p_delay_iterations = count;
}
