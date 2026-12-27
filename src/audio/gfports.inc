; Hardware and driver imports shared by the original GF1 assembly members.
        extrn   _gf1_semaphore:word
        extrn   _gf1_mix_control:word, _gf1_irqdma_control:word
        extrn   _gf1_page_register:word, _gf1_register_select:word
        extrn   _gf1_data_low:word, _gf1_data_high:word
        extrn   _gf1_status_register:word, _gf1_dram_io:word
        extrn   _gf1_timer_control:word, _gf1_timer_data:word
        extrn   _gf1_midi_data:word, _gf1_midi_control:word
        extrn   _gf1_reg_control:word, _gf1_freq_divisor:word
        extrn   _gf1_irq:byte, _midi_irq:byte
        extrn   _gf1_channel_in:word, _gf1_channel_out:word
        extrn   _gf1_status:word, _gf1_flags:byte, _mixer_mask:byte
        extrn   _gf1_voices:word, _gf1_pstatus:word
