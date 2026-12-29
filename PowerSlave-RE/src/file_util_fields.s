# Restored 2026-11-24 from original file_lib.c and util_lib.c consumers.
# One named field per Object 3 assembly instance.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if FILE_UTIL_FIELD == 0
file_close_error:
    .asciz "Unable to close file\n"
.elseif FILE_UTIL_FIELD == 1
file_read_error:
    .asciz "File read failure read only %ld bytes out of %ld from file %s"
.elseif FILE_UTIL_FIELD == 2
file_write_error:
    .asciz "File write failure writing %ld bytes to file %s"
.elseif FILE_UTIL_FIELD == 3
environment_path_separator:
    .asciz "\\"
.elseif FILE_UTIL_FIELD == 4
filename_base_limit_error:
    .asciz "Filename base of %s > 8 chars"
.elseif FILE_UTIL_FIELD == 5
directory_name_limit_error:
    .asciz "ERROR : Directory name can only be %d characters long.\n"
.elseif FILE_UTIL_FIELD == 6
free_null_pointer_error:
    .asciz "SafeFree : Tried to free a freed pointer\n"
.elseif FILE_UTIL_FIELD == 7
error_shutdown_active:
    .long 0
.else
    .error "invalid file or utility field"
.endif
ps_module_end:
