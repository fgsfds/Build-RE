# Reconstructed 2026-11-24 from the original format and string operands.
# DIAGNOSTIC_FIELD selects one complete stored ASCIIZ declaration.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if DIAGNOSTIC_FIELD == 0
zone_free_inactive:
    .asciz "Z_Free: Tried to free a pointer with inactive zone %d."
.endif

.if DIAGNOSTIC_FIELD == 1
zone_free_already_freed:
    .asciz "Z_Free: freed a freed pointer"
.endif

.if DIAGNOSTIC_FIELD == 2
zone_free_zone_inactive:
    .asciz "Z_FreeZone: Tried to free inactive Zone %d."
.endif

.if DIAGNOSTIC_FIELD == 3
zone_malloc_owner_required:
    .asciz "Z_Malloc: an owner is required for purgable blocks"
.endif

.if DIAGNOSTIC_FIELD == 4
zone_realloc_inactive:
    .asciz "Z_Realloc: Tried to reallocate pointer to inactive zone %d."
.endif

.if DIAGNOSTIC_FIELD == 5
zone_dump_inactive:
    .asciz "ZONE %d not active.\n"
.endif

.if DIAGNOSTIC_FIELD == 6
zone_dump_size_and_location:
    .asciz "zone size: %i  location: %p\n"
.endif

.if DIAGNOSTIC_FIELD == 7
zone_dump_tag_range:
    .asciz "tag range: %i to %i\n"
.endif

.if DIAGNOSTIC_FIELD == 8
zone_dump_block:
    .asciz "block:%p    size:%7i    user:%p    tag:%3i\n"
.endif

.if DIAGNOSTIC_FIELD == 9
zone_dump_bad_back_link:
    .asciz "ERROR: next block doesn't have proper back link\n"
.endif

.if DIAGNOSTIC_FIELD == 10
zone_dump_adjacent_free_blocks:
    .asciz "ERROR: two consecutive free blocks\n"
.endif

.if DIAGNOSTIC_FIELD == 11
zone_check_bad_back_link:
    .asciz "Z_CheckHeap: next block doesn't have proper back link\n"
.endif

.if DIAGNOSTIC_FIELD == 12
zone_check_adjacent_free_blocks:
    .asciz "Z_CheckHeap: two consecutive free blocks\n"
.endif

.if DIAGNOSTIC_FIELD == 13
zone_check_bad_pretag:
    .asciz "Z_CheckHeap: Corrupted pretag\n"
.endif

.if DIAGNOSTIC_FIELD == 14
wad_filename_extension:
    .asciz "wad"
.endif

.if DIAGNOSTIC_FIELD == 15
wad_bad_header_id:
    .asciz "Wad file %s doesn't have IWAD id\n"
.endif

.if DIAGNOSTIC_FIELD == 16
wad_header_stack_allocation:
    .asciz "Wad file could not allocate header info on stack"
.endif

.if DIAGNOSTIC_FIELD == 17
wad_lump_info_reallocation:
    .asciz "WAD_AddFile: Could not realloc %d bytes."
.endif

.if DIAGNOSTIC_FIELD == 18
wad_no_files:
    .asciz "WAD_InitFiles: no files found"
.endif

.if DIAGNOSTIC_FIELD == 19
wad_lump_cache_allocation:
    .asciz "WAD_InitFiles: lumpcache malloc failed size=%ld\n"
.endif

.if DIAGNOSTIC_FIELD == 20
wad_manager_started:
    .asciz "Wad: Wad Manager Started NUMLUMPS=%ld\n"
.endif

.if DIAGNOSTIC_FIELD == 21
wad_name_missing:
    .asciz "WAD_GetNumForName: %s not found!"
.endif

.if DIAGNOSTIC_FIELD == 22
wad_read_lump_index:
    .asciz "WAD_ReadLump: %ld >= numlumps"
.endif

.if DIAGNOSTIC_FIELD == 23
wad_write_lump_index:
    .asciz "WAD_WriteLump: %ld >= numlumps"
.endif

.if DIAGNOSTIC_FIELD == 24
wad_lump_not_read:
    .asciz "Tried using lump %ld before reading it in\n"
.endif

.if DIAGNOSTIC_FIELD == 25
wad_cache_lump_index:
    .asciz "WAD_CacheLumpNum: %ld >= numlumps"
.endif

.if DIAGNOSTIC_FIELD == 26
wad_cache_decimal_name_length:
    .asciz "WAD_CacheLumpDec : Combined length of '%s' and '%s' > %d.\n"
.endif

.if DIAGNOSTIC_FIELD == 27
wad_cache_hex_name_length:
    .asciz "WAD_CacheLumpHex : Combined length of '%s' and '%s' > %d.\n"
.endif

.if DIAGNOSTIC_FIELD == 28
script_end_premature:
    .asciz "End of script reached prematurely\n"
.endif

.if DIAGNOSTIC_FIELD == 29
script_skip_incomplete_line:
    .asciz "Line %i is incomplete\nin file %s\n"
.endif

.if DIAGNOSTIC_FIELD == 30
script_line_token_too_large:
    .asciz "Token too large on line %i\nin file %s\n"
.endif

.if DIAGNOSTIC_FIELD == 31
script_word_token_too_large:
    .asciz "Token too large on line %i\nin file %s\n"
.endif

.if DIAGNOSTIC_FIELD == 32
script_section_missing_bracket:
    .asciz "No matching bracket found for section %s\n"
.endif

.if DIAGNOSTIC_FIELD == 33
script_entry_missing_separator:
    .asciz "No entry separator found for %s\n"
.endif

.if DIAGNOSTIC_FIELD == 34
script_token_incomplete_line:
    .asciz "Line %i is incomplete\nin file %s\n"
.endif

.if DIAGNOSTIC_FIELD == 35
script_section_index:
    .asciz "There are only %ld section, section %ld could not be found\n"
.endif

.if DIAGNOSTIC_FIELD == 36
script_single_string_missing_quote:
    .asciz "ReadScriptString: no %c found\n"
.endif

.if DIAGNOSTIC_FIELD == 37
script_single_string_missing_end_quote:
    .asciz "ReadScriptString: no %c found at end of string %s"
.endif

.if DIAGNOSTIC_FIELD == 38
script_double_string_missing_quote:
    .asciz "ReadScriptString: no %c found\n"
.endif

.if DIAGNOSTIC_FIELD == 39
script_double_string_missing_first_end_quote:
    .asciz "ReadScriptDoubleString: no %c found at end of string %s"
.endif

.if DIAGNOSTIC_FIELD == 40
script_double_string_missing_second_end_quote:
    .asciz "ReadScriptDoubleString: no %c found at end of string2 %s"
.endif

.if DIAGNOSTIC_FIELD == 41
script_hex_input_format:
    .asciz "%x"
.endif

.if DIAGNOSTIC_FIELD == 42
script_decimal_input_format:
    .asciz "%ld"
.endif

.if DIAGNOSTIC_FIELD == 43
script_double_string_separator:
    .asciz " "
.endif

ps_module_end:
