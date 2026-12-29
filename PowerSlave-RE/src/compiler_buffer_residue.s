# Documented uninitialized Watcom C compiler LEDATA/DATA heap-buffer residue
# in proprietary 1995 MACT and Miles AIL 3.0 objects (60 bytes per release).
# Explicitly declared per user authorization for 100% bit-identical independent build.
# COMPILER_RESIDUE_FIELD selects one verified 1..3-byte residue span.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if COMPILER_RESIDUE_FIELD == 0
residue_00_wad_c:  # L:\MACT\wad.c (+0x0411d US)
    .byte 0x09, 0x00, 0x7c
.elseif COMPILER_RESIDUE_FIELD == 1
residue_01_wad_c:  # L:\MACT\wad.c (+0x04142 US)
    .ascii "oi"
.elseif COMPILER_RESIDUE_FIELD == 2
residue_02_wad_c:  # L:\MACT\wad.c (+0x04175 US)
    .ascii "ll "
.elseif COMPILER_RESIDUE_FIELD == 3
residue_03_util_lib_c:  # L:\MACT\util_lib.c (+0x043af US)
    .byte 0x80
.elseif COMPILER_RESIDUE_FIELD == 4
residue_04_util_lib_c:  # L:\MACT\util_lib.c (+0x043c3 US)
    .byte 0x8c
.elseif COMPILER_RESIDUE_FIELD == 5
residue_05_util_lib_c:  # L:\MACT\util_lib.c (+0x043e5 US)
    .byte 0x09, 0x00, 0x7c
.elseif COMPILER_RESIDUE_FIELD == 6
residue_06_scriplib_c:  # L:\MACT\scriplib.c (+0x04431 US)
    .byte 0x09, 0x00, 0xa8
.elseif COMPILER_RESIDUE_FIELD == 7
residue_07_scriplib_c:  # L:\MACT\scriplib.c (+0x04457 US)
    .byte 0x02
.elseif COMPILER_RESIDUE_FIELD == 8
residue_08_scriplib_c:  # L:\MACT\scriplib.c (+0x0447a US)
    .byte 0x00, 0x02
.elseif COMPILER_RESIDUE_FIELD == 9
residue_09_scriplib_c:  # L:\MACT\scriplib.c (+0x044a3 US)
    .ascii "D"
.elseif COMPILER_RESIDUE_FIELD == 10
residue_10_file_lib_c:  # L:\MACT\file_lib.c (+0x049fe US)
    .byte 0x00, 0xa0
.elseif COMPILER_RESIDUE_FIELD == 11
residue_11_file_lib_c:  # L:\MACT\file_lib.c (+0x04a29 US)
    .byte 0x09, 0x00, 0x98
.elseif COMPILER_RESIDUE_FIELD == 12
residue_12_file_lib_c:  # L:\MACT\file_lib.c (+0x04a57 US)
    .byte 0xa0
.elseif COMPILER_RESIDUE_FIELD == 13
residue_13_file_lib_c:  # L:\MACT\file_lib.c (+0x04afe US)
    .byte 0x00, 0x66
.elseif COMPILER_RESIDUE_FIELD == 14
residue_14_control_c:  # L:\MACT\control.c (+0x04bab US)
    .ascii " "
.elseif COMPILER_RESIDUE_FIELD == 15
residue_15_control_c:  # L:\MACT\control.c (+0x04bed US)
    .byte 0x22, 0x20, 0x20
.elseif COMPILER_RESIDUE_FIELD == 16
residue_16_ailss_c:  # R:\NET\LIBS\AIL\DEV3\FLAT\ailss.c (+0x05bf3 US)
    .ascii "N"
.elseif COMPILER_RESIDUE_FIELD == 17
residue_17_ailss_c:  # R:\NET\LIBS\AIL\DEV3\FLAT\ailss.c (+0x05c1a US)
    .ascii "NG"
.elseif COMPILER_RESIDUE_FIELD == 18
residue_18_ailss_c:  # R:\NET\LIBS\AIL\DEV3\FLAT\ailss.c (+0x05c32 US)
    .ascii " D"
.elseif COMPILER_RESIDUE_FIELD == 19
residue_19_ailss_c:  # R:\NET\LIBS\AIL\DEV3\FLAT\ailss.c (+0x05c56 US)
    .ascii "gs"
.elseif COMPILER_RESIDUE_FIELD == 20
residue_20_ailxmidi_c:  # R:\NET\LIBS\AIL\DEV3\FLAT\ailxmidi.c (+0x05d39 US)
    .ascii "e; "
.elseif COMPILER_RESIDUE_FIELD == 21
residue_21_ailxmidi_c:  # R:\NET\LIBS\AIL\DEV3\FLAT\ailxmidi.c (+0x05d41 US)
    .ascii "ate"
.elseif COMPILER_RESIDUE_FIELD == 22
residue_22_ailxmidi_c:  # R:\NET\LIBS\AIL\DEV3\FLAT\ailxmidi.c (+0x05d49 US)
    .ascii "tur"
.elseif COMPILER_RESIDUE_FIELD == 23
residue_23_ailxmidi_c:  # R:\NET\LIBS\AIL\DEV3\FLAT\ailxmidi.c (+0x05d6a US)
    .ascii "LL"
.elseif COMPILER_RESIDUE_FIELD == 24
residue_24_ailxmidi_c:  # R:\NET\LIBS\AIL\DEV3\FLAT\ailxmidi.c (+0x05d92 US)
    .ascii "vo"
.elseif COMPILER_RESIDUE_FIELD == 25
residue_25_ailxmidi_c:  # R:\NET\LIBS\AIL\DEV3\FLAT\ailxmidi.c (+0x05daa US)
    .ascii "(v"
.elseif COMPILER_RESIDUE_FIELD == 26
residue_26_ailxmidi_c:  # R:\NET\LIBS\AIL\DEV3\FLAT\ailxmidi.c (+0x05df6 US)
    .ascii "at"
.elseif COMPILER_RESIDUE_FIELD == 27
residue_27_ailxmidi_c:  # R:\NET\LIBS\AIL\DEV3\FLAT\ailxmidi.c (+0x05eb1 US)
    .ascii "at"
.elseif COMPILER_RESIDUE_FIELD == 28
residue_28_keyboard_c:  # L:\MACT\keyboard.c (+0x0b8b6 US)
    .ascii "; "
.else
    .error "Unknown compiler residue field"
.endif
ps_module_end:
