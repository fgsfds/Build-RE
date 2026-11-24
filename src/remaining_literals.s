# Reconstructed 2026-11-24 from the complete historical string operands.
# LITERAL_FIELD selects one proved ASCIIZ field.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if LITERAL_FIELD == 0
command_word_delimiter:
    .asciz " "
.endif

.if LITERAL_FIELD == 1
goto_command:
    .asciz "GOTO"
.endif

.if LITERAL_FIELD == 2
goto_argument_delimiter:
    .asciz ","
.endif

.if LITERAL_FIELD == 3
level_command:
    .asciz "LEVEL"
.endif

.if LITERAL_FIELD == 4
doors_command:
    .asciz "DOORS"
.endif

.if LITERAL_FIELD == 5
exit_command:
    .asciz "EXIT"
.endif

.if LITERAL_FIELD == 6
credits_end_marker:
    .asciz "END"
.endif

.if LITERAL_FIELD == 7
playback_write_mode:
    .asciz "wb+"
.endif

.if LITERAL_FIELD == 8
playback_read_mode:
    .asciz "rb"
.endif

.if LITERAL_FIELD == 9
modem_argument:
    .asciz "modem"
.endif

.if LITERAL_FIELD == 10
startup_string_end_marker:
    .asciz "EOF"
.endif

.if LITERAL_FIELD == 11
startup_items_key:
    .asciz "ITEMS"
.endif

.if LITERAL_FIELD == 12
startup_query_response_hint:
    .asciz "Y/N"
.endif

.if LITERAL_FIELD == 13
level_basename_format:
    .asciz "lev%d"
.endif

.if LITERAL_FIELD == 14
load_config_read_mode:
    .asciz "rb"
.endif

.if LITERAL_FIELD == 15
save_config_write_mode:
    .asciz "wb"
.endif

.if LITERAL_FIELD == 16
default_player_name_format:
    .asciz "JOE%d"
.endif

.if LITERAL_FIELD == 17
record_read_mode:
    .asciz "rb"
.endif

.if LITERAL_FIELD == 18
record_write_mode:
    .asciz "wb"
.endif

.if LITERAL_FIELD == 19
sequence_extension:
    .asciz ".seq"
.endif

.if LITERAL_FIELD == 20
song_read_mode:
    .asciz "rb"
.endif

.if LITERAL_FIELD == 21
config_list_separator:
    .asciz "========================================\n\n"
.endif

.if LITERAL_FIELD == 22
config_list_entry_format:
    .asciz "%c. %s\n"
.endif

.if LITERAL_FIELD == 23
rex_assert_source_file:
    .asciz "rex.c"
.endif

.if LITERAL_FIELD == 24
set_assert_source_file:
    .asciz "set.c"
.endif

.if LITERAL_FIELD == 25
saved_game_read_mode:
    .asciz "rb"
.endif

.if LITERAL_FIELD == 26
new_game_write_mode:
    .asciz "wb+"
.endif

.if LITERAL_FIELD == 27
new_game_query_response_hint:
    .asciz "Y/N"
.endif

.if LITERAL_FIELD == 28
saved_game_update_mode:
    .asciz "rb+"
.endif

.if LITERAL_FIELD == 29
cinema_text_end_marker:
    .asciz "END"
.endif

.if LITERAL_FIELD == 30
string_search_end_marker:
    .asciz "EOF"
.endif

.if LITERAL_FIELD == 31
cd_check_read_mode:
    .asciz "rb"
.endif

.if LITERAL_FIELD == 32
rat_assert_source_file:
    .asciz "rat.c"
.endif

.if LITERAL_FIELD == 33
modem_reset_command:
    .asciz "ATZ"
.endif

.if LITERAL_FIELD == 34
modem_success_response:
    .asciz "OK"
.endif

.if LITERAL_FIELD == 35
movie_default_path_format:
    .asciz "C:\\PS\\%s"
.endif

.if LITERAL_FIELD == 36
movie_read_mode:
    .asciz "rb"
.endif

.if LITERAL_FIELD == 37
status_integer_format:
    .asciz "%d"
.endif

.if LITERAL_FIELD == 38
status_decimal_format:
    .asciz "%d.%02d"
.endif

.if LITERAL_FIELD == 39
status_x_coordinate_format:
    .asciz "X %d"
.endif

.if LITERAL_FIELD == 40
status_y_coordinate_format:
    .asciz "Y %d"
.endif

.if LITERAL_FIELD == 41
error_newline:
    .asciz "\n"
.endif

.if LITERAL_FIELD == 42
invalid_hex_format:
    .asciz "Bad hex number: %s"
.endif

.if LITERAL_FIELD == 43
allocation_failure_format:
    .asciz "SafeMalloc failure for %lu bytes"
.endif

.if LITERAL_FIELD == 44
invalid_read_filetype:
    .asciz "SafeOpenRead: Illegal filetype specified"
.endif

.if LITERAL_FIELD == 45
invalid_append_filetype:
    .asciz "SafeOpenAppend: Illegal filetype specified"
.endif

.if LITERAL_FIELD == 46
file_close_error_format:
    .asciz "Unable to close file %s\n"
.endif

.if LITERAL_FIELD == 47
ail_debug_timestamp_format:
    .asciz "[%.02u:%.02u:%.02u.%.02u] "
.endif

.if LITERAL_FIELD == 48
ail_debug_space:
    .asciz " "
.endif

.if LITERAL_FIELD == 49
ail_debug_open_mode:
    .asciz "w+t"
.endif

.if LITERAL_FIELD == 50
ail_debug_header_separator:
    .asciz "-------------------------------------------------------------------------------\n"
.endif

.if LITERAL_FIELD == 51
ail_debug_header_end_separator:
    .asciz "-------------------------------------------------------------------------------\n\n"
.endif

.if LITERAL_FIELD == 52
ail_debug_io_port_format:
    .asciz "IO     = %X\n"
.endif

.if LITERAL_FIELD == 53
ail_ini_read_mode:
    .asciz "rt"
.endif

.if LITERAL_FIELD == 54
lx_module_signature_string:
    .asciz "LX"
.endif

.if LITERAL_FIELD == 55
monochrome_decimal_blank:
    .asciz "                "
.endif

.if LITERAL_FIELD == 56
voice_quiet_key:
    .asciz "Quiet"
.endif

.if LITERAL_FIELD == 57
voice_async_key:
    .asciz "Async"
.endif

.if LITERAL_FIELD == 58
voice_node_count_key:
    .asciz "Nodes"
.endif

.if LITERAL_FIELD == 59
ini_true_comparison:
    .asciz "YES"
.endif

.if LITERAL_FIELD == 60
ini_true_output:
    .asciz "Yes"
.endif

.if LITERAL_FIELD == 61
ini_false_output:
    .asciz "No"
.endif

.if LITERAL_FIELD == 62
netbios_name_padding:
    .asciz " "
.endif

.if LITERAL_FIELD == 63
network_node_search_progress:
    .asciz "."
.endif

.if LITERAL_FIELD == 64
timezone_environment_key:
    .asciz "TZ"
.endif

.if LITERAL_FIELD == 65
stack_overflow_message:
    .asciz "Stack Overflow!\r\n"
.endif

ps_module_end:
