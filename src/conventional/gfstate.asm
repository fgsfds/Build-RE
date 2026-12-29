.386
.model flat

; The GF1 base relocation updates all thirteen words in place.
.data
public _lot7p_voice_ports, _lot7p_voice_status_port, _lot7p_timer_control, _lot7p_timer_data
public _lot7p_midi_status_port, _lot7p_midi_data_port
public _lot7p_voice_page_port, _lot7p_voice_select_port
public _lot7p_voice_address_port, _lot7p_voice_data_port, _lot7p_voice_value_port
public _lot7p_voice_busy, _lot7p_dma_page_bytes, _lot7p_voice_init_data, _lot7p_timer_init_data
_lot7p_voice_ports dw 544
_lot7p_voice_status_port dw 550
_lot7p_timer_control dw 552
_lot7p_timer_data dw 553
    dw 555, 559
_lot7p_midi_status_port dw 800
_lot7p_midi_data_port dw 801
_lot7p_voice_page_port dw 802
_lot7p_voice_select_port dw 803
_lot7p_voice_address_port dw 804
_lot7p_voice_data_port dw 805
_lot7p_voice_value_port dw 807
    dw 0
_lot7p_voice_busy dd 1
_lot7p_dma_page_bytes label byte
include gfdmatab.inc
_lot7p_voice_init_data db 0
_lot7p_timer_init_data db 0
    db 2 dup (0)
public _lot7p_voice_interrupt_depth, _lot7p_voice_callback_words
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

.data?
public _lot7p_voice_records, _lot7p_voice_runtime_flag_0, _lot7p_voice_runtime_flag_1
public _lot7p_voice_count, _lot7p_voice_pending_flags, _lot7p_voice_critical_depth
public _lot7p_voice_transfer, _lot7p_voice_dma_state
public _lot7p_voice_slots, _lot7p_active_voices, _lot7p_voice_dma
public _lot7p_voice_selector_first, _lot7p_voice_selector_second
public _lot7p_midi_irq, _lot7p_gf1_irq, _lot7p_voice_io_state, _lot7p_adlib_control, _lot7p_timer_mask
_lot7p_voice_records db 32 * 221 dup (?)
    dw ?    ; number of initialized voice records
_lot7p_voice_runtime_flag_0 db ?
_lot7p_voice_runtime_flag_1 db ?
; Hardware voice count and pending interrupts are separate from the two flags.
_lot7p_voice_count dw ?
_lot7p_voice_pending_flags dw ?
_lot7p_voice_critical_depth dw ?
    dw ?
; Two words and three dwords precede the command byte and direction.
_lot7p_voice_transfer db 16 dup (?)
_lot7p_voice_dma_state db 3 dup (?)
    db ?
_lot7p_voice_slots db 32 * 12 dup (?)
_lot7p_active_voices dd ?
_lot7p_voice_dma db 2 * 17 dup (?)
_lot7p_voice_selector_first db ?
_lot7p_voice_selector_second db ?
_lot7p_midi_irq db ?
_lot7p_gf1_irq db ?
    dw ?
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
