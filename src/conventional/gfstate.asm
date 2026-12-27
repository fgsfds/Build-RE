.386
.model flat

; The GF1 base relocation updates all thirteen words in place.
.data
public _lot7p_voice_ports, _lot7p_voice_status_port
public _lot7p_midi_status_port, _lot7p_midi_data_port
public _lot7p_voice_page_port, _lot7p_voice_select_port
public _lot7p_voice_address_port, _lot7p_voice_data_port, _lot7p_voice_value_port
public _lot7p_voice_state, _lot7p_voice_busy, _lot7p_dma_page_bytes, _lot7p_voice_init_data
_lot7p_voice_ports dw 544
_lot7p_voice_status_port dw 550
    dw 552, 553, 555, 559
_lot7p_midi_status_port dw 800
_lot7p_midi_data_port dw 801
_lot7p_voice_page_port dw 802
_lot7p_voice_select_port dw 803
_lot7p_voice_address_port dw 804
_lot7p_voice_data_port dw 805
_lot7p_voice_value_port dw 807
_lot7p_voice_state dw 0
_lot7p_voice_busy dd 1
_lot7p_dma_page_bytes label byte
include gfdmatab.inc
_lot7p_voice_init_data db 0
    db 3 dup (0)
public _lot7p_voice_interrupt_depth, _lot7p_voice_callback_words
_lot7p_voice_interrupt_depth dd 0
_lot7p_voice_callback_words dd 11 dup (0)

.data?
public _lot7p_voice_records, _lot7p_voice_count
public _lot7p_voice_pending_flags, _lot7p_voice_critical_depth
public _lot7p_voice_transfer, _lot7p_voice_dma_state
public _lot7p_voice_slots, _lot7p_active_voices, _lot7p_voice_dma
public _lot7p_voice_selector_first, _lot7p_voice_selector_second
public _lot7p_midi_irq, _lot7p_gf1_irq, _lot7p_voice_io_state
_lot7p_voice_records db 32 * 221 dup (?)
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
_lot7p_voice_io_state dd ?
end
