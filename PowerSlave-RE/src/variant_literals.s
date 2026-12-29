# Reconstructed 2026-11-24 from release-specific DOS string consumers.
# VARIANT_LITERAL_FIELD selects one verified ASCIIZ initializer.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if VARIANT_LITERAL_FIELD == 0
shutdown_newline:
    .asciz "\n"
.endif

.if VARIANT_LITERAL_FIELD == 1
movie_drive_path_format_retail:
    .asciz "%c:%s"
.endif

.if VARIANT_LITERAL_FIELD == 2
math_error_separator:
    .asciz " in "
.endif

.if VARIANT_LITERAL_FIELD == 3
debug_log_filename_format:
    .asciz "debug.%d"
.endif

.if VARIANT_LITERAL_FIELD == 4
debug_log_open_mode:
    .asciz "w+"
.endif

.if VARIANT_LITERAL_FIELD == 5
runlist_dispatch_assertion:
    .asciz "func>=0 && func<FUNC_MAX"
.endif

.if VARIANT_LITERAL_FIELD == 6
runlist_nested_run_error:
    .asciz "run within a run\n"
.endif

.if VARIANT_LITERAL_FIELD == 7
runlist_damage_reentry_error:
    .asciz "RadialDamageEnemy called recursively!\n"
.endif

.if VARIANT_LITERAL_FIELD == 8
sequence_tile_animation_warning:
    .asciz "sequence '%s' tile %d has Ken animation attached!\n"
.endif

.if VARIANT_LITERAL_FIELD == 9
network_hex_dump_newline:
    .asciz "\n"
.endif

.if VARIANT_LITERAL_FIELD == 10
network_hex_dump_byte_format:
    .asciz "%02x"
.endif

.if VARIANT_LITERAL_FIELD == 11
network_send_block_format:
    .asciz "SendToNode(): sending block data type %d of size %d\n"
.endif

.if VARIANT_LITERAL_FIELD == 12
serial_register_dump_newline:
    .asciz "\n"
.endif

.if VARIANT_LITERAL_FIELD == 13
serial_opening_port:
    .asciz "Opening serial port...\n"
.endif

.if VARIANT_LITERAL_FIELD == 14
serial_escape_abort:
    .asciz "InitSerial(): ESC pressed, bailing\n"
.endif

.if VARIANT_LITERAL_FIELD == 15
serial_contact_format:
    .asciz "InitSerial(): Contact made, I'm player %d\n"
.endif

.if VARIANT_LITERAL_FIELD == 16
serial_send_begin:
    .asciz "SendSerialMove() start...\n"
.endif

.if VARIANT_LITERAL_FIELD == 17
serial_send_level_time_format:
    .asciz "sending levelnew %d and nNetTime %d\n"
.endif

.if VARIANT_LITERAL_FIELD == 18
serial_sent_move_format:
    .asciz "#%d (tclk=%d) Sent:"
.endif

.if VARIANT_LITERAL_FIELD == 19
serial_receive_begin:
    .asciz "GetSerMove() start\n"
.endif

.if VARIANT_LITERAL_FIELD == 20
serial_gotcha_second_fatal:
    .asciz "gotcha 2\n"
.endif

.if VARIANT_LITERAL_FIELD == 21
serial_receive_abort:
    .asciz "GetSerMove(): Aborting...\n"
.endif

.if VARIANT_LITERAL_FIELD == 22
serial_receive_timeout:
    .asciz "GetSerMove(): TIMEOUT!\n"
.endif

.if VARIANT_LITERAL_FIELD == 23
serial_gotcha_fatal:
    .asciz "gotcha\n"
.endif

.if VARIANT_LITERAL_FIELD == 24
serial_received_move_format:
    .asciz "#%d (tclk=%d) Rcvd:"
.endif

.if VARIANT_LITERAL_FIELD == 25
serial_received_bye:
    .asciz "Bye received\n"
.endif

.if VARIANT_LITERAL_FIELD == 26
serial_bad_checksum:
    .asciz "Messed up checksum... \n"
.endif

.if VARIANT_LITERAL_FIELD == 27
serial_checksum_nak_format:
    .asciz "Invalid checksum %d  (should be %d)... sending NAK\n"
.endif

.if VARIANT_LITERAL_FIELD == 28
serial_invalid_move_format:
    .asciz "Invalid movenum (mine=%d  their=%d)\n"
.endif

.if VARIANT_LITERAL_FIELD == 29
serial_random_sync_error:
    .asciz "GetSerialMove(): Random vals out of sync (mine=%02x, his=%02x)\n"
.endif

.if VARIANT_LITERAL_FIELD == 30
serial_receive_ok:
    .asciz "OK...\n"
.endif

.if VARIANT_LITERAL_FIELD == 31
serial_update_level_time_format:
    .asciz "levelnew set to %d, nNetTime set to %d\n"
.endif

.if VARIANT_LITERAL_FIELD == 32
serial_update_begin_format:
    .asciz "Starting UpdateSerialInputs()...(randval = %d)\n"
.endif

.if VARIANT_LITERAL_FIELD == 33
serial_resend_packet:
    .asciz "GetSerialMove(): Master wants last packet...\n"
.endif

.if VARIANT_LITERAL_FIELD == 34
serial_receive_end:
    .asciz "Out of GetSerialMove()\n"
.endif

.if VARIANT_LITERAL_FIELD == 35
movie_drive_path_format_september:
    .asciz "%c:\\%s"
.endif

.if VARIANT_LITERAL_FIELD == 36
movie_open_failure_format:
    .asciz "Can't open movie file '%s'\n"
.endif

ps_module_end:
