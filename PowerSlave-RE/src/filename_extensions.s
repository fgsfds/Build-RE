# Filename suffixes from the original inline NUL-terminated append loops.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
.if FILENAME_EXTENSION_FIELD == 0
map_filename_extension:
    .asciz ".map"
.elseif FILENAME_EXTENSION_FIELD == 1
music_filename_extension:
    .asciz ".xmi"
.elseif FILENAME_EXTENSION_FIELD == 2
sound_filename_extension:
    .asciz ".voc"
.else
    .error "Unknown filename extension"
.endif
ps_module_end:
