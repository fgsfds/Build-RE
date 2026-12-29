/* The native critical sections save 16-bit FLAGS and mask interrupts.
 * A fixed EBP frame keeps locals valid with ESP biased by two bytes.
 * Keep the caller's FLAGS across balanced calls, including gf1_leave's
 * deferred interrupt dispatch. Restore once on each returning path. */
#ifndef EPB_GF1_LOCK_H
#define EPB_GF1_LOCK_H

extern void save_flags(void);
#pragma aux save_flags = "pushf" "cli" modify [];
extern void restore_flags(void);
#pragma aux restore_flags = "popf" modify [];

#endif
