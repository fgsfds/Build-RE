#ifndef LOT7P_GF1_DRIVER_H
#define LOT7P_GF1_DRIVER_H

extern unsigned lot7p_voice_users;
extern volatile unsigned short lot7p_voice_pending_flags;
extern volatile unsigned char lot7p_gf1_irq, lot7p_midi_irq, lot7p_mixer_mask;
extern unsigned char lot7p_voice_selector_first, lot7p_voice_selector_second;
/* Both selectors are byte-wide. Preserve the full indexed DATA views. */
extern volatile unsigned char lot7p_voice_index_bytes[256], lot7p_irq_latch[256];

extern void lot7p_install_voice_vectors(int, int);
extern void lot7p_set_voice_interface(void);
extern int lot7p_initialize_voice_card(int, unsigned char, unsigned char,
                                       unsigned char, unsigned, int);

#endif
