bits 32

; Typed initialized-data declarations; selected at assembly time.
runtime_voice_music_fpu_data:
%if EDITION == 0
.music_operation_name_and_state:
    dd STATE_1368_W2
    dd 0x00000000
.music_lookup_map:
    db 0x0, 0x0, 0x1, 0x3, 0x0, 0x2, 0x0, 0x4, 0x0, 0x0, 0x0, 0x5, 0x6, 0x0, 0x0, 0x7
.floating_format_callbacks:
    dd CODE_3498E_W4
    dd CODE_3498E_W4
.environment_vector_and_state:
    dd 0x00000000
    dd 0x00000000
.voice_runtime_flags:
    times 8 db 0
.voice_hardware_ports:
    dw 544
    dw 550
    dw 552
    dw 553
    dw 555
    dw 559
    dw 800
    dw 801
    dw 802
    dw 803
    dw 804
    dw 805
    dw 807
.voice_byte_index_map:
    db 0x0, 0x1, 0x0, 0x2, 0x0, 0x3, 0x4, 0x5, 0x0, 0x0
.voice_callback_slots:
    times 48 db 0
.voice_sample_rates:
    times 28 db 0
%assign voices 14
%rep 19
    dw 617400 / voices
%assign voices voices+1
%endrep
; Alignment after the 33-entry rate table
    times 2 db 0
.voice_runtime_counters:
    dd 0x00000001
    dd 0x00000001
.voice_enable_flags:
    times 4 db 0
.machine_control_state:
    times 64 db 0
.saved_fpu_vector_machine_flags_and_install_state:
    times 24 db 0
%include "gfdmatab.inc"
.music_pitch_limit_and_runtime_state:
    times 12 db 0
.fpu_control_word:
    dw 4735
    times 2 db 0
.emulation_exception_flags:
    times 4 db 0
.emulator_environment_and_scratch:
    times 124 db 0
.fpu_context_callbacks:
    dd CODE_3AC7A_W4
    dd CODE_3AC7A_W4
.math_operation_names:
    dd STATE_13A8_W2
    dd STATE_13AD_W2
    dd STATE_13B2_W2
    dd STATE_13B7_W2
    dd STATE_13BB_W2
    dd STATE_13C0_W2
    dd STATE_13C5_W2
    dd STATE_13C9_W2
    dd STATE_13CF_W2
    dd STATE_13D4_W2
    dd STATE_13D8_W2
    dd STATE_13DE_W2
    dd STATE_13E4_W2
    dd STATE_13EA_W2
    dd STATE_13EF_W2
    dd STATE_13F5_W2
    dd STATE_13F9_W2
    dd STATE_13FD_W2
    dd STATE_1401_W2
    dd STATE_1404_W2
    dd STATE_1407_W2
.runtime_flags_errno_and_math_callback:
    dd 0x00000000
    dd 0x00000011
    dd CODE_3B838_W4
%elif EDITION == 1
.music_operation_name_and_state:
    dd STATE_12D8_W2
    dd 0x00000000
.music_lookup_map:
    db 0x0, 0x0, 0x1, 0x3, 0x0, 0x2, 0x0, 0x4, 0x0, 0x0, 0x0, 0x5, 0x6, 0x0, 0x0, 0x7
.floating_format_callbacks:
    dd CODE_2CBCE_W4
    dd CODE_2CBCE_W4
.environment_vector_and_state:
    dd 0x00000000
    dd 0x00000000
.voice_runtime_flags:
    times 8 db 0
.voice_hardware_ports:
    dw 544
    dw 550
    dw 552
    dw 553
    dw 555
    dw 559
    dw 800
    dw 801
    dw 802
    dw 803
    dw 804
    dw 805
    dw 807
.voice_byte_index_map:
    db 0x0, 0x1, 0x0, 0x2, 0x0, 0x3, 0x4, 0x5, 0x0, 0x0
.voice_callback_slots:
    times 48 db 0
.voice_sample_rates:
    times 28 db 0
%assign voices 14
%rep 19
    dw 617400 / voices
%assign voices voices+1
%endrep
; Alignment after the 33-entry rate table
    times 2 db 0
.voice_runtime_counters:
    dd 0x00000001
    dd 0x00000001
.voice_enable_flags:
    times 4 db 0
.machine_control_state:
    times 52 db 0
.saved_fpu_vector_machine_flags_and_install_state:
    times 24 db 0
%include "gfdmatab.inc"
.music_pitch_limit_and_runtime_state:
    times 12 db 0
.fpu_control_word:
    dw 4735
    times 2 db 0
.emulation_exception_flags:
    times 4 db 0
.emulator_environment_and_scratch:
    times 124 db 0
.fpu_context_callbacks:
    dd CODE_32F5A_W4
    dd CODE_32F5A_W4
.math_operation_names:
    dd STATE_1318_W2
    dd STATE_131D_W2
    dd STATE_1322_W2
    dd STATE_1327_W2
    dd STATE_132B_W2
    dd STATE_1330_W2
    dd STATE_1335_W2
    dd STATE_1339_W2
    dd STATE_133F_W2
    dd STATE_1344_W2
    dd STATE_1348_W2
    dd STATE_134E_W2
    dd STATE_1354_W2
    dd STATE_135A_W2
    dd STATE_135F_W2
    dd STATE_1365_W2
    dd STATE_1369_W2
    dd STATE_136D_W2
    dd STATE_1371_W2
    dd STATE_1374_W2
    dd STATE_1377_W2
.runtime_flags_errno_and_math_callback:
    dd 0x00000000
    dd 0x00000011
    dd CODE_33B18_W4
%elif EDITION == 2
.music_operation_name_and_state:
    dd STATE_1128_W2
    dd 0x00000000
.music_lookup_map:
    db 0x0, 0x0, 0x1, 0x3, 0x0, 0x2, 0x0, 0x4, 0x0, 0x0, 0x0, 0x5, 0x6, 0x0, 0x0, 0x7
.floating_format_callbacks:
    dd CODE_3485E_W4
    dd CODE_3485E_W4
.environment_vector_and_state:
    dd 0x00000000
    dd 0x00000000
.voice_runtime_flags:
    times 8 db 0
.voice_hardware_ports:
    dw 544
    dw 550
    dw 552
    dw 553
    dw 555
    dw 559
    dw 800
    dw 801
    dw 802
    dw 803
    dw 804
    dw 805
    dw 807
.voice_byte_index_map:
    db 0x0, 0x1, 0x0, 0x2, 0x0, 0x3, 0x4, 0x5, 0x0, 0x0
.voice_callback_slots:
    times 48 db 0
.voice_sample_rates:
    times 28 db 0
%assign voices 14
%rep 19
    dw 617400 / voices
%assign voices voices+1
%endrep
; Alignment after the 33-entry rate table
    times 2 db 0
.voice_runtime_counters:
    dd 0x00000001
    dd 0x00000001
.voice_enable_flags:
    times 4 db 0
.machine_control_state:
    times 64 db 0
.saved_fpu_vector_machine_flags_and_install_state:
    times 24 db 0
%include "gfdmatab.inc"
.music_pitch_limit_and_runtime_state:
    times 12 db 0
.fpu_control_word:
    dw 4735
    times 2 db 0
.emulation_exception_flags:
    times 4 db 0
.emulator_environment_and_scratch:
    times 124 db 0
.fpu_context_callbacks:
    dd CODE_3AB4A_W4
    dd CODE_3AB4A_W4
.math_operation_names:
    dd STATE_1168_W2
    dd STATE_116D_W2
    dd STATE_1172_W2
    dd STATE_1177_W2
    dd STATE_117B_W2
    dd STATE_1180_W2
    dd STATE_1185_W2
    dd STATE_1189_W2
    dd STATE_118F_W2
    dd STATE_1194_W2
    dd STATE_1198_W2
    dd STATE_119E_W2
    dd STATE_11A4_W2
    dd STATE_11AA_W2
    dd STATE_11AF_W2
    dd STATE_11B5_W2
    dd STATE_11B9_W2
    dd STATE_11BD_W2
    dd STATE_11C1_W2
    dd STATE_11C4_W2
    dd STATE_11C7_W2
.runtime_flags_errno_and_math_callback:
    dd 0x00000000
    dd 0x00000011
    dd CODE_3B708_W4
%elif EDITION == 3
.music_operation_name_and_state:
    dd STATE_11E4_W2
    dd 0x00000000
.music_lookup_map:
    db 0x0, 0x0, 0x1, 0x3, 0x0, 0x2, 0x0, 0x4, 0x0, 0x0, 0x0, 0x5, 0x6, 0x0, 0x0, 0x7
.floating_format_callbacks:
    dd CODE_2CBAE_W4
    dd CODE_2CBAE_W4
.environment_vector_and_state:
    dd 0x00000000
    dd 0x00000000
.voice_runtime_flags:
    times 8 db 0
.voice_hardware_ports:
    dw 544
    dw 550
    dw 552
    dw 553
    dw 555
    dw 559
    dw 800
    dw 801
    dw 802
    dw 803
    dw 804
    dw 805
    dw 807
.voice_byte_index_map:
    db 0x0, 0x1, 0x0, 0x2, 0x0, 0x3, 0x4, 0x5, 0x0, 0x0
.voice_callback_slots:
    times 48 db 0
.voice_sample_rates:
    times 28 db 0
%assign voices 14
%rep 19
    dw 617400 / voices
%assign voices voices+1
%endrep
; Alignment after the 33-entry rate table
    times 2 db 0
.voice_runtime_counters:
    dd 0x00000001
    dd 0x00000001
.voice_enable_flags:
    times 4 db 0
.machine_control_state:
    times 52 db 0
.saved_fpu_vector_machine_flags_and_install_state:
    times 24 db 0
%include "gfdmatab.inc"
.music_pitch_limit_and_runtime_state:
    times 12 db 0
.fpu_control_word:
    dw 4735
    times 2 db 0
.emulation_exception_flags:
    times 4 db 0
.emulator_environment_and_scratch:
    times 124 db 0
.fpu_context_callbacks:
    dd CODE_32F3A_W4
    dd CODE_32F3A_W4
.math_operation_names:
    dd STATE_1224_W2
    dd STATE_1229_W2
    dd STATE_122E_W2
    dd STATE_1233_W2
    dd STATE_1237_W2
    dd STATE_123C_W2
    dd STATE_1241_W2
    dd STATE_1245_W2
    dd STATE_124B_W2
    dd STATE_1250_W2
    dd STATE_1254_W2
    dd STATE_125A_W2
    dd STATE_1260_W2
    dd STATE_1266_W2
    dd STATE_126B_W2
    dd STATE_1271_W2
    dd STATE_1275_W2
    dd STATE_1279_W2
    dd STATE_127D_W2
    dd STATE_1280_W2
    dd STATE_1283_W2
.runtime_flags_errno_and_math_callback:
    dd 0x00000000
    dd 0x00000011
    dd CODE_33AF8_W4
%endif
