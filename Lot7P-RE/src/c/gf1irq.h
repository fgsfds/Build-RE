#ifndef LOT7P_GF1_IRQ_H
#define LOT7P_GF1_IRQ_H

/* Keep Watcom's default call effects at PUSHF. The allocator computes
   its block address before disabling interrupts. */
extern void lot7p_irq_off(void);
#pragma aux lot7p_irq_off = "pushf" "cli" modify []
extern void lot7p_irq_restore(void);
#pragma aux lot7p_irq_restore = "popf" modify exact []

extern void lot7p_increment_voice_critical_depth(void);
extern void lot7p_leave_voice_critical(void);

#endif
