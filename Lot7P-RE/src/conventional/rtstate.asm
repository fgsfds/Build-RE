.386
.model flat

; The four readers use the same EOF slot, 128 ASCII entries and 128
; unclassified high bytes as the game. Keep the data free of addresses.
class_run macro amount, bits_
    db amount dup (bits_)
endm
.data
public _lot7p_character_class, _lot7p_console_lookahead
public _lot7p_default_stream_translation
_lot7p_character_class label byte
include ctype.inc
    db 3 dup (0)
_lot7p_console_lookahead dd 0
_lot7p_default_stream_translation dd 100h

; Loader arguments, runtime argument pair and original far environment.
public _lot7p_raw_command_line, _lot7p_program_name
public _lot7p_argument_count, _lot7p_argument_vector
public _lot7p_environment_source, _lot7p_dos_major_version
public _lot7p_environment_vector, _lot7p_environment_mask, _lot7p_temp_seed_value
_lot7p_raw_command_line dd 0
_lot7p_program_name dd 0
_lot7p_argument_count dd 0
_lot7p_argument_vector dd 0
_lot7p_environment_source dd 0
    dw 0
_lot7p_dos_major_version db 0
    db 0
_lot7p_environment_vector dd 0
_lot7p_environment_mask dd 0
_lot7p_temp_seed_value dd 0

; MPU-401 defaults and the option passed to the argument scanner.
public _lot7p_mpu_port, _lot7p_mpu_delay, _lot7p_mpu_delay_option
_lot7p_mpu_port dd 330h
_lot7p_mpu_delay dd 500
_lot7p_mpu_delay_option db 'MPUDELAY', 4 dup (0)

public _lot7p_random_state
_lot7p_random_state dd 1

; AudioLib DMA error and the four descriptions referenced by its dispatcher.
public _lot7p_dma_error, _lot7p_dma_ok_message
public _lot7p_dma_invalid_channel_message, _lot7p_dma_reserved_channel_message
public _lot7p_dma_unknown_error_message
_lot7p_dma_error dd 0
_lot7p_dma_ok_message db 'DMA channel ok.',0
_lot7p_dma_invalid_channel_message db 'DMA channel out of valid range.',0
_lot7p_dma_reserved_channel_message db 'Unsupported DMA channel.',4 dup (0)
_lot7p_dma_unknown_error_message db 'Unknown DMA error code.',0

.data?
public _lot7p_stream_list, _lot7p_game_argument_vector, _lot7p_game_argument_count
_lot7p_stream_list dd ?
_lot7p_game_argument_vector dd ?
_lot7p_game_argument_count dd ?
public _lot7p_delay_iterations
_lot7p_delay_iterations dd ?
end
