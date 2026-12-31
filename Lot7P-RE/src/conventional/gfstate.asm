.386
.model flat

; The GF1 base relocation updates all thirteen words in place.
.data
public _lot7p_voice_ports, _lot7p_mixer_port, _lot7p_voice_status_port
public _lot7p_timer_control, _lot7p_timer_data, _lot7p_irq_dma_port, _lot7p_control_port
public _lot7p_midi_status_port, _lot7p_midi_data_port
public _lot7p_voice_page_port, _lot7p_voice_select_port
public _lot7p_voice_address_port, _lot7p_voice_data_port, _lot7p_voice_value_port
public _lot7p_voice_index_bytes, _lot7p_voice_interrupt_depth, _lot7p_voice_callback_words
_lot7p_voice_ports label word
_lot7p_mixer_port dw 544
_lot7p_voice_status_port dw 550
_lot7p_timer_control dw 552
_lot7p_timer_data dw 553
_lot7p_irq_dma_port dw 555
_lot7p_control_port dw 559
_lot7p_midi_status_port dw 800
_lot7p_midi_data_port dw 801
_lot7p_voice_page_port dw 802
_lot7p_voice_select_port dw 803
_lot7p_voice_address_port dw 804
_lot7p_voice_data_port dw 805
_lot7p_voice_value_port dw 807
; The DMA latch bytes immediately follow the DRAM port in both games.
_lot7p_voice_index_bytes db 0, 1, 0, 2, 0, 3, 4, 5
    dw 0
_lot7p_voice_interrupt_depth dd 0
_lot7p_voice_callback_words dd 11 dup (0)

; The chip clocks 14 to 32 voices. Index by the active voice count.
public _lot7p_gf1_rates, _lot7p_voice_state
_lot7p_gf1_rates dw 2 dup (0)
; The critical-section state word uses unused rate index 2.
_lot7p_voice_state dw 0
    dw 11 dup (0)
    dw 617400 / 14, 617400 / 15, 617400 / 16, 617400 / 17, 617400 / 18
    dw 617400 / 19, 617400 / 20, 617400 / 21, 617400 / 22, 617400 / 23
    dw 617400 / 24, 617400 / 25, 617400 / 26, 617400 / 27, 617400 / 28
    dw 617400 / 29, 617400 / 30, 617400 / 31, 617400 / 32
    dw 0

; Voice startup clears the same flag read by the DMA callback.
public _lot7p_voice_startup_state, _lot7p_voice_busy
_lot7p_voice_startup_state label dword
_lot7p_voice_busy dd 1
public _lot7p_irq_latch, _lot7p_dma_page_bytes
_lot7p_irq_latch db 0, 0, 1, 3, 0, 2, 0, 4, 0, 0, 0, 5, 6, 0, 0, 7
_lot7p_dma_page_bytes label byte
public _lot7p_gf1_volume_table
include gfdmatab.inc
public _lot7p_voice_startup_active, _lot7p_timer_init_data, _lot7p_voice_init_data
_lot7p_voice_startup_active db 0
_lot7p_timer_init_data db 0
_lot7p_voice_init_data db 0
public _lot7p_gf1_note_init_data
_lot7p_gf1_note_init_data db 0

; GF1 interpolation uses rounded Q10 semitones and truncated millihertz.
public _lot7p_gf1_log_table, _lot7p_gf1_linear_volumes, _lot7p_gf1_scale_table
_lot7p_gf1_log_table label dword
    dd 1024, 1085, 1149, 1218, 1290, 1367
    dd 1448, 1534, 1625, 1722, 1825, 1933
_lot7p_gf1_linear_volumes label dword
    dd 1
; Sixteen channels each for coarse and fine pitch range, parameter
; selection, volume, expression and pan. Preserve the 500-byte defaults
; starting at the Q10 table, including the linear volume flag.
public _lot7p_pbs_msb
_lot7p_pbs_msb label dword
    dd 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2
    dd 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
    dd 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
    dd 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
    dd 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100
    dd 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127, 127
    dd 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16
_lot7p_gf1_scale_table label dword
    dd 8175, 8661, 9177, 9722, 10300, 10913
    dd 11562, 12249, 12978, 13750, 14567, 15433
    dd 16351, 17323, 18354, 19445, 20601, 21826
    dd 23124, 24499, 25956, 27500, 29135, 30867
    dd 32703, 34647, 36708, 38890, 41203, 43653
    dd 46249, 48999, 51913, 55000, 58270, 61735
    dd 65406, 69295, 73416, 77781, 82406, 87307
    dd 92498, 97998, 103826, 110000, 116540, 123470
    dd 130812, 138591, 146832, 155563, 164813, 174614
    dd 184997, 195997, 207652, 220000, 233081, 246941
    dd 261625, 277182, 293664, 311126, 329627, 349228
    dd 369994, 391995, 415304, 440000, 466163, 493883
    dd 523251, 554365, 587329, 622253, 659255, 698456
    dd 739988, 783990, 830609, 880000, 932327, 987766
    dd 1046502, 1108730, 1174659, 1244507, 1318510, 1396912
    dd 1479977, 1567981, 1661218, 1760000, 1864655, 1975533
    dd 2093004, 2217461, 2349318, 2489015, 2637020, 2793825
    dd 2959955, 3135963, 3322437, 3520000, 3729310, 3951066
    dd 4186009, 4434922, 4698636, 4978031, 5274040, 5587651
    dd 5919910, 6271926, 6644875, 7040000, 7458620, 7902132
    dd 8372018, 8869844, 9397272, 9956063, 10548081, 11175303
    dd 11839821
    dd 0        ; note 127
; Interpolation at note 127 also reads the adjacent MIDI service counter.
public _lot7p_midi_service_depth
_lot7p_midi_service_depth label dword
    dd 0

; The first of the original four voice enable flags marks DRAM setup.
public _lot7p_voice_memory_initialized
_lot7p_voice_memory_initialized db 0
    db 3 dup (0)

.data?
public _lot7p_voice_records, _lot7p_dma_voice
public _lot7p_voice_runtime_flag_0, _lot7p_voice_runtime_flag_1
public _lot7p_voice_count, _lot7p_voice_pending_flags, _lot7p_voice_critical_depth
public _lot7p_voice_transfer, _lot7p_voice_dma_state
public _lot7p_voice_slots, _lot7p_active_voices, _lot7p_voice_dma
public _lot7p_mixer_mask, _lot7p_voice_selector_first, _lot7p_voice_selector_second
public _lot7p_midi_irq, _lot7p_gf1_irq, _lot7p_voice_io_state, _lot7p_adlib_control, _lot7p_timer_mask
_lot7p_voice_records db 32 * 221 dup (?)
_lot7p_dma_voice dw ?
_lot7p_voice_runtime_flag_0 db ?
_lot7p_voice_runtime_flag_1 db ?
; Hardware voice count and pending interrupts are separate from the two flags.
_lot7p_voice_count dw ?
_lot7p_voice_pending_flags dw ?
_lot7p_voice_critical_depth dw ?
public _lot7p_voice_banks
_lot7p_voice_banks dw ?
; Two words and three dwords precede the command byte and direction.
_lot7p_voice_transfer db 16 dup (?)
_lot7p_voice_dma_state db 3 dup (?)
    db ?
_lot7p_voice_slots db 32 * 12 dup (?)
_lot7p_active_voices dd ?
_lot7p_voice_dma db 2 * 17 dup (?)
_lot7p_mixer_mask db ?
_lot7p_voice_selector_first db ?
_lot7p_voice_selector_second db ?
_lot7p_midi_irq db ?
_lot7p_gf1_irq db ?
    db ?
_lot7p_adlib_control label byte
_lot7p_voice_io_state dd ?
_lot7p_timer_mask dd ?

; Packed GF1NOTE records (gf1note.h). Layers hold signed voice indices.
public _lot7p_note_voices, _lot7p_layer_voices, _lot7p_note_status
public _lot7p_note_channels, _lot7p_gf1_synth_volume, _lot7p_vibrato_voice_count
_lot7p_note_voices db 32 * 33 dup (?)
_lot7p_layer_voices dw 32 * 4 dup (?)
_lot7p_note_status db 32 * 4 dup (?)
_lot7p_note_channels db 32 * 18 dup (?)
_lot7p_gf1_synth_volume dw 2 dup (?)
_lot7p_vibrato_voice_count dw ?
    dw ?
end
