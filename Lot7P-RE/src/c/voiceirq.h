#ifndef LOT7P_VOICE_IRQ_H
#define LOT7P_VOICE_IRQ_H

typedef char voice_word_sizes[(sizeof(unsigned) == 4 && sizeof(void *) == 4 &&
                               sizeof(unsigned short) == 2 &&
                               (unsigned char)-1 == 255) ? 1 : -1];

/* Keep transfer arguments and cursors in registers between PUSHF and POPF.
   Nested calls return with the caller's stack unchanged. */
void lot7p_irq_off(void);
#pragma aux lot7p_irq_off = "pushf" "cli" modify exact []
void lot7p_irq_restore(void);
#pragma aux lot7p_irq_restore = "popf" modify exact []

/* Allow EAX to be reused on entry and when draining pending events. */
void lot7p_increment_voice_critical_depth(void);
#pragma aux lot7p_increment_voice_critical_depth modify exact [eax]
void lot7p_leave_voice_critical(void);
#pragma aux lot7p_leave_voice_critical modify exact [eax]

unsigned char lot7p_voice_read(unsigned);
#pragma aux lot7p_voice_read parm [eax] value [al] modify exact [eax]

void lot7p_voice_write(unsigned, unsigned);
#pragma aux lot7p_voice_write parm [eax] [edx] modify exact [eax edx]

#endif
