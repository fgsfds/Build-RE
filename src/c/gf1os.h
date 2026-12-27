#ifndef LOT7P_GF1_OS_H
#define LOT7P_GF1_OS_H

/* Watcom preserves return values across the driver's POPF exits. */
extern void lot7p_irq_off(void);
#pragma aux lot7p_irq_off = "pushf" "cli" modify []
extern void lot7p_irq_restore(void);
#pragma aux lot7p_irq_restore = "popf" modify []

#endif
