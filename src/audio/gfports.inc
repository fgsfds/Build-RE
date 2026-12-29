; Keep the original GF1 port imports in declaration order. The driver
; includes the whole set even in modules using only the semaphore.
required _gf1_semaphore:wrt FLAT
required _gf1_mix_control:wrt FLAT
required _gf1_irqdma_control:wrt FLAT
required _gf1_page_register:wrt FLAT
required _gf1_register_select:wrt FLAT
required _gf1_data_low:wrt FLAT
required _gf1_data_high:wrt FLAT
required _gf1_status_register:wrt FLAT
required _gf1_dram_io:wrt FLAT
required _gf1_timer_control:wrt FLAT
required _gf1_timer_data:wrt FLAT
required _gf1_midi_data:wrt FLAT
required _gf1_midi_control:wrt FLAT
required _gf1_reg_control:wrt FLAT
required _gf1_freq_divisor:wrt FLAT
required _gf1_irq:wrt FLAT
required _midi_irq:wrt FLAT
required _gf1_channel_in:wrt FLAT
required _gf1_channel_out:wrt FLAT
required _gf1_status:wrt FLAT
required _gf1_flags:wrt FLAT
required _mixer_mask:wrt FLAT
required _gf1_voices:wrt FLAT
required _gf1_pstatus:wrt FLAT
