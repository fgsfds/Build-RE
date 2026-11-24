# Reconstructed ailssa.asm module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
# Two 128-entry dispatch tables indexed by sample-format flags.
sample_conversion_dispatch:
    .long _DC_0 # format 0
    .long _DC_1 # format 1
    .long 0 # format 2 (unsupported)
    .long 0 # format 3 (unsupported)
    .long 0 # format 4 (unsupported)
    .long 0 # format 5 (unsupported)
    .long 0 # format 6 (unsupported)
    .long 0 # format 7 (unsupported)
    .long 0 # format 8 (unsupported)
    .long 0 # format 9 (unsupported)
    .long 0 # format 10 (unsupported)
    .long 0 # format 11 (unsupported)
    .long 0 # format 12 (unsupported)
    .long 0 # format 13 (unsupported)
    .long 0 # format 14 (unsupported)
    .long 0 # format 15 (unsupported)
    .long _DC_16 # format 16
    .long _DC_17 # format 17
    .long _DC_18 # format 18
    .long _DC_19 # format 19
    .long 0 # format 20 (unsupported)
    .long 0 # format 21 (unsupported)
    .long 0 # format 22 (unsupported)
    .long 0 # format 23 (unsupported)
    .long _DC_24 # format 24
    .long _DC_25 # format 25
    .long _DC_26 # format 26
    .long _DC_27 # format 27
    .long 0 # format 28 (unsupported)
    .long 0 # format 29 (unsupported)
    .long 0 # format 30 (unsupported)
    .long 0 # format 31 (unsupported)
    .long _DC_32 # format 32
    .long _DC_33 # format 33
    .long 0 # format 34 (unsupported)
    .long 0 # format 35 (unsupported)
    .long _DC_36 # format 36
    .long _DC_37 # format 37
    .long 0 # format 38 (unsupported)
    .long 0 # format 39 (unsupported)
    .long 0 # format 40 (unsupported)
    .long 0 # format 41 (unsupported)
    .long 0 # format 42 (unsupported)
    .long 0 # format 43 (unsupported)
    .long 0 # format 44 (unsupported)
    .long 0 # format 45 (unsupported)
    .long 0 # format 46 (unsupported)
    .long 0 # format 47 (unsupported)
    .long _DC_48 # format 48
    .long _DC_49 # format 49
    .long _DC_50 # format 50
    .long _DC_51 # format 51
    .long _DC_52 # format 52
    .long _DC_53 # format 53
    .long _DC_54 # format 54
    .long _DC_55 # format 55
    .long _DC_56 # format 56
    .long _DC_57 # format 57
    .long _DC_58 # format 58
    .long _DC_59 # format 59
    .long _DC_60 # format 60
    .long _DC_61 # format 61
    .long _DC_62 # format 62
    .long _DC_63 # format 63
    .long _DC_64 # format 64
    .long _DC_65 # format 65
    .long 0 # format 66 (unsupported)
    .long 0 # format 67 (unsupported)
    .long 0 # format 68 (unsupported)
    .long 0 # format 69 (unsupported)
    .long 0 # format 70 (unsupported)
    .long 0 # format 71 (unsupported)
    .long 0 # format 72 (unsupported)
    .long 0 # format 73 (unsupported)
    .long 0 # format 74 (unsupported)
    .long 0 # format 75 (unsupported)
    .long 0 # format 76 (unsupported)
    .long 0 # format 77 (unsupported)
    .long 0 # format 78 (unsupported)
    .long 0 # format 79 (unsupported)
    .long _DC_80 # format 80
    .long _DC_81 # format 81
    .long _DC_82 # format 82
    .long _DC_83 # format 83
    .long 0 # format 84 (unsupported)
    .long 0 # format 85 (unsupported)
    .long 0 # format 86 (unsupported)
    .long 0 # format 87 (unsupported)
    .long _DC_88 # format 88
    .long _DC_89 # format 89
    .long _DC_90 # format 90
    .long _DC_91 # format 91
    .long 0 # format 92 (unsupported)
    .long 0 # format 93 (unsupported)
    .long 0 # format 94 (unsupported)
    .long 0 # format 95 (unsupported)
    .long _DC_96 # format 96
    .long _DC_97 # format 97
    .long 0 # format 98 (unsupported)
    .long 0 # format 99 (unsupported)
    .long _DC_100 # format 100
    .long _DC_101 # format 101
    .long 0 # format 102 (unsupported)
    .long 0 # format 103 (unsupported)
    .long 0 # format 104 (unsupported)
    .long 0 # format 105 (unsupported)
    .long 0 # format 106 (unsupported)
    .long 0 # format 107 (unsupported)
    .long 0 # format 108 (unsupported)
    .long 0 # format 109 (unsupported)
    .long 0 # format 110 (unsupported)
    .long 0 # format 111 (unsupported)
    .long _DC_112 # format 112
    .long _DC_113 # format 113
    .long _DC_114 # format 114
    .long _DC_115 # format 115
    .long _DC_116 # format 116
    .long _DC_117 # format 117
    .long _DC_118 # format 118
    .long _DC_119 # format 119
    .long _DC_120 # format 120
    .long _DC_121 # format 121
    .long _DC_122 # format 122
    .long _DC_123 # format 123
    .long _DC_124 # format 124
    .long _DC_125 # format 125
    .long _DC_126 # format 126
    .long _DC_127 # format 127
sample_mixing_dispatch:
    .long _M_0 # format 0
    .long _M_1 # format 1
    .long _M_2 # format 2
    .long _M_3 # format 3
    .long 0 # format 4 (unsupported)
    .long 0 # format 5 (unsupported)
    .long _M_6 # format 6
    .long _M_7 # format 7
    .long _M_8 # format 8
    .long _M_9 # format 9
    .long _M_10 # format 10
    .long _M_11 # format 11
    .long 0 # format 12 (unsupported)
    .long 0 # format 13 (unsupported)
    .long _M_14 # format 14
    .long _M_15 # format 15
    .long _M_16 # format 16
    .long _M_17 # format 17
    .long _M_18 # format 18
    .long _M_19 # format 19
    .long 0 # format 20 (unsupported)
    .long 0 # format 21 (unsupported)
    .long _M_22 # format 22
    .long _M_23 # format 23
    .long _M_24 # format 24
    .long _M_25 # format 25
    .long _M_26 # format 26
    .long _M_27 # format 27
    .long 0 # format 28 (unsupported)
    .long 0 # format 29 (unsupported)
    .long _M_30 # format 30
    .long _M_31 # format 31
    .long _M_32 # format 32
    .long _M_33 # format 33
    .long _M_34 # format 34
    .long _M_35 # format 35
    .long 0 # format 36 (unsupported)
    .long 0 # format 37 (unsupported)
    .long _M_38 # format 38
    .long _M_39 # format 39
    .long _M_40 # format 40
    .long _M_41 # format 41
    .long _M_42 # format 42
    .long _M_43 # format 43
    .long 0 # format 44 (unsupported)
    .long 0 # format 45 (unsupported)
    .long _M_46 # format 46
    .long _M_47 # format 47
    .long _M_48 # format 48
    .long _M_49 # format 49
    .long _M_50 # format 50
    .long _M_51 # format 51
    .long 0 # format 52 (unsupported)
    .long 0 # format 53 (unsupported)
    .long _M_54 # format 54
    .long _M_55 # format 55
    .long _M_56 # format 56
    .long _M_57 # format 57
    .long _M_58 # format 58
    .long _M_59 # format 59
    .long 0 # format 60 (unsupported)
    .long 0 # format 61 (unsupported)
    .long _M_62 # format 62
    .long _M_63 # format 63
    .long _M_64 # format 64
    .long _M_65 # format 65
    .long _M_66 # format 66
    .long _M_67 # format 67
    .long 0 # format 68 (unsupported)
    .long 0 # format 69 (unsupported)
    .long _M_70 # format 70
    .long _M_71 # format 71
    .long _M_72 # format 72
    .long _M_73 # format 73
    .long _M_74 # format 74
    .long _M_75 # format 75
    .long 0 # format 76 (unsupported)
    .long 0 # format 77 (unsupported)
    .long _M_78 # format 78
    .long _M_79 # format 79
    .long 0 # format 80 (unsupported)
    .long 0 # format 81 (unsupported)
    .long 0 # format 82 (unsupported)
    .long 0 # format 83 (unsupported)
    .long 0 # format 84 (unsupported)
    .long 0 # format 85 (unsupported)
    .long 0 # format 86 (unsupported)
    .long 0 # format 87 (unsupported)
    .long 0 # format 88 (unsupported)
    .long 0 # format 89 (unsupported)
    .long 0 # format 90 (unsupported)
    .long 0 # format 91 (unsupported)
    .long 0 # format 92 (unsupported)
    .long 0 # format 93 (unsupported)
    .long 0 # format 94 (unsupported)
    .long 0 # format 95 (unsupported)
    .long _M_96 # format 96
    .long _M_97 # format 97
    .long _M_98 # format 98
    .long _M_99 # format 99
    .long 0 # format 100 (unsupported)
    .long 0 # format 101 (unsupported)
    .long _M_102 # format 102
    .long _M_103 # format 103
    .long _M_104 # format 104
    .long _M_105 # format 105
    .long _M_106 # format 106
    .long _M_107 # format 107
    .long 0 # format 108 (unsupported)
    .long 0 # format 109 (unsupported)
    .long _M_110 # format 110
    .long _M_111 # format 111
    .long 0 # format 112 (unsupported)
    .long 0 # format 113 (unsupported)
    .long 0 # format 114 (unsupported)
    .long 0 # format 115 (unsupported)
    .long 0 # format 116 (unsupported)
    .long 0 # format 117 (unsupported)
    .long 0 # format 118 (unsupported)
    .long 0 # format 119 (unsupported)
    .long 0 # format 120 (unsupported)
    .long 0 # format 121 (unsupported)
    .long 0 # format 122 (unsupported)
    .long 0 # format 123 (unsupported)
    .long 0 # format 124 (unsupported)
    .long 0 # format 125 (unsupported)
    .long 0 # format 126 (unsupported)
    .long 0 # format 127 (unsupported)
_DC_0:
    mov eax, dword ptr [esi]
    add esi, 4
    {noimm8s} xor eax, 0x8000
    mov byte ptr [edi], ah
    inc edi
    dec ecx
    jne _DC_0
    ret
_DC_1:
    mov eax, dword ptr [esi]
    add esi, 4
    mov byte ptr [edi], ah
    inc edi
    dec ecx
    jne _DC_1
    ret
_DC_16:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    {load} mov dl, ah
    mov word ptr [edi], dx
    add edi, 2
    dec ecx
    jne _DC_16
    ret
_DC_17:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {load} mov dl, ah
    mov word ptr [edi], dx
    add edi, 2
    dec ecx
    jne _DC_17
    ret
_DC_18:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    {load} mov al, dh
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne _DC_18
    ret
_DC_19:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {load} mov al, dh
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne _DC_19
    ret
_DC_24:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    mov byte ptr [edi], ah
    mov byte ptr [ebx], dh
    inc edi
    inc ebx
    dec ecx
    jne _DC_24
    ret
_DC_25:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    mov byte ptr [edi], ah
    mov byte ptr [ebx], dh
    inc edi
    inc ebx
    dec ecx
    jne _DC_25
    ret
_DC_26:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    mov byte ptr [edi], dh
    mov byte ptr [ebx], ah
    inc edi
    inc ebx
    dec ecx
    jne _DC_26
    ret
_DC_27:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    mov byte ptr [edi], dh
    mov byte ptr [ebx], ah
    inc edi
    inc ebx
    dec ecx
    jne _DC_27
    ret
_DC_32:
    mov eax, dword ptr [esi]
    add esi, 4
    {noimm8s} xor eax, 0x8000
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne _DC_32
    ret
_DC_33:
    mov eax, dword ptr [esi]
    add esi, 4
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne _DC_33
    ret
_DC_36:
    mov eax, dword ptr [esi]
    add esi, 4
    {noimm8s} xor eax, 0x8000
    xchg ah, al
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne _DC_36
    ret
_DC_37:
    mov eax, dword ptr [esi]
    add esi, 4
    xchg ah, al
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne _DC_37
    ret
_DC_48:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    mov word ptr [edi], ax
    mov word ptr [edi + 2], dx
    add edi, 4
    dec ecx
    jne _DC_48
    ret
_DC_49:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    mov word ptr [edi], ax
    mov word ptr [edi + 2], dx
    add edi, 4
    dec ecx
    jne _DC_49
    ret
_DC_50:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    mov word ptr [edi], dx
    mov word ptr [edi + 2], ax
    add edi, 4
    dec ecx
    jne _DC_50
    ret
_DC_51:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    mov word ptr [edi], dx
    mov word ptr [edi + 2], ax
    add edi, 4
    dec ecx
    jne _DC_51
    ret
_DC_52:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    xchg ah, al
    xchg dh, dl
    mov word ptr [edi], ax
    mov word ptr [edi + 2], dx
    add edi, 4
    dec ecx
    jne _DC_52
    ret
_DC_53:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    xchg ah, al
    xchg dh, dl
    mov word ptr [edi], ax
    mov word ptr [edi + 2], dx
    add edi, 4
    dec ecx
    jne _DC_53
    ret
_DC_54:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    xchg ah, al
    xchg dh, dl
    mov word ptr [edi], dx
    mov word ptr [edi + 2], ax
    add edi, 4
    dec ecx
    jne _DC_54
    ret
_DC_55:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    xchg ah, al
    xchg dh, dl
    mov word ptr [edi], dx
    mov word ptr [edi + 2], ax
    add edi, 4
    dec ecx
    jne _DC_55
    ret
_DC_56:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    mov word ptr [edi], ax
    mov word ptr [ebx], dx
    add edi, 2
    add ebx, 2
    dec ecx
    jne _DC_56
    ret
_DC_57:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    mov word ptr [edi], ax
    mov word ptr [ebx], dx
    add edi, 2
    add ebx, 2
    dec ecx
    jne _DC_57
    ret
_DC_58:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    mov word ptr [edi], dx
    mov word ptr [ebx], ax
    add edi, 2
    add ebx, 2
    dec ecx
    jne _DC_58
    ret
_DC_59:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    mov word ptr [edi], dx
    mov word ptr [ebx], ax
    add edi, 2
    add ebx, 2
    dec ecx
    jne _DC_59
    ret
_DC_60:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    xchg ah, al
    xchg dh, dl
    mov word ptr [edi], ax
    mov word ptr [ebx], dx
    add edi, 2
    add ebx, 2
    dec ecx
    jne _DC_60
    ret
_DC_61:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    xchg ah, al
    xchg dh, dl
    mov word ptr [edi], ax
    mov word ptr [ebx], dx
    add edi, 2
    add ebx, 2
    dec ecx
    jne _DC_61
    ret
_DC_62:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    xchg ah, al
    xchg dh, dl
    mov word ptr [edi], dx
    mov word ptr [ebx], ax
    add edi, 2
    add ebx, 2
    dec ecx
    jne _DC_62
    ret
_DC_63:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    xchg ah, al
    xchg dh, dl
    mov word ptr [edi], dx
    mov word ptr [ebx], ax
    add edi, 2
    add ebx, 2
    dec ecx
    jne _DC_63
    ret
_DC_64:
    mov eax, dword ptr [esi]
    add esi, 4
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_0332
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_0339
ailssa_at_0326:
    {noimm8s} xor eax, 0x8000
    mov byte ptr [edi], ah
    inc edi
    dec ecx
    jne _DC_64
    ret
ailssa_at_0332:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_0326
ailssa_at_0339:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_0326
_DC_65:
    mov eax, dword ptr [esi]
    add esi, 4
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_035a
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_0361
ailssa_at_0353:
    mov byte ptr [edi], ah
    inc edi
    dec ecx
    jne _DC_65
    ret
ailssa_at_035a:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_0353
ailssa_at_0361:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_0353
_DC_80:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_03a5
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_03ac
ailssa_at_037e:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_03b3
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_03ba
ailssa_at_038e:
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    {load} mov dl, ah
    mov word ptr [edi], dx
    add edi, 2
    dec ecx
    jne _DC_80
    ret
ailssa_at_03a5:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_037e
ailssa_at_03ac:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_037e
ailssa_at_03b3:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_038e
ailssa_at_03ba:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_038e
_DC_81:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_03f3
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_03fa
ailssa_at_03d7:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_0401
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_0408
ailssa_at_03e7:
    {load} mov dl, ah
    mov word ptr [edi], dx
    add edi, 2
    dec ecx
    jne _DC_81
    ret
ailssa_at_03f3:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_03d7
ailssa_at_03fa:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_03d7
ailssa_at_0401:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_03e7
ailssa_at_0408:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_03e7
_DC_82:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_044c
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_0453
ailssa_at_0425:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_045a
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_0461
ailssa_at_0435:
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    {load} mov al, dh
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne _DC_82
    ret
ailssa_at_044c:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_0425
ailssa_at_0453:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_0425
ailssa_at_045a:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_0435
ailssa_at_0461:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_0435
_DC_83:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_049a
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_04a1
ailssa_at_047e:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_04a8
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_04af
ailssa_at_048e:
    {load} mov al, dh
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne _DC_83
    ret
ailssa_at_049a:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_047e
ailssa_at_04a1:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_047e
ailssa_at_04a8:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_048e
ailssa_at_04af:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_048e
_DC_88:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_04f1
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_04f8
ailssa_at_04cc:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_04ff
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_0506
ailssa_at_04dc:
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    mov byte ptr [edi], ah
    mov byte ptr [ebx], dh
    inc edi
    inc ebx
    dec ecx
    jne _DC_88
    ret
ailssa_at_04f1:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_04cc
ailssa_at_04f8:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_04cc
ailssa_at_04ff:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_04dc
ailssa_at_0506:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_04dc
_DC_89:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_053d
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_0544
ailssa_at_0523:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_054b
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_0552
ailssa_at_0533:
    mov byte ptr [edi], ah
    mov byte ptr [ebx], dh
    inc edi
    inc ebx
    dec ecx
    jne _DC_89
    ret
ailssa_at_053d:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_0523
ailssa_at_0544:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_0523
ailssa_at_054b:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_0533
ailssa_at_0552:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_0533
_DC_90:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_0594
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_059b
ailssa_at_056f:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_05a2
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_05a9
ailssa_at_057f:
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    mov byte ptr [edi], dh
    mov byte ptr [ebx], ah
    inc edi
    inc ebx
    dec ecx
    jne _DC_90
    ret
ailssa_at_0594:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_056f
ailssa_at_059b:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_056f
ailssa_at_05a2:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_057f
ailssa_at_05a9:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_057f
_DC_91:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_05e0
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_05e7
ailssa_at_05c6:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_05ee
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_05f5
ailssa_at_05d6:
    mov byte ptr [edi], dh
    mov byte ptr [ebx], ah
    inc edi
    inc ebx
    dec ecx
    jne _DC_91
    ret
ailssa_at_05e0:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_05c6
ailssa_at_05e7:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_05c6
ailssa_at_05ee:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_05d6
ailssa_at_05f5:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_05d6
_DC_96:
    mov eax, dword ptr [esi]
    add esi, 4
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_061e
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_0625
ailssa_at_060f:
    {noimm8s} xor eax, 0x8000
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne _DC_96
    ret
ailssa_at_061e:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_060f
ailssa_at_0625:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_060f
_DC_97:
    mov eax, dword ptr [esi]
    add esi, 4
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_0649
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_0650
ailssa_at_063f:
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne _DC_97
    ret
ailssa_at_0649:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_063f
ailssa_at_0650:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_063f
_DC_100:
    mov eax, dword ptr [esi]
    add esi, 4
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_067b
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_0682
ailssa_at_066a:
    {noimm8s} xor eax, 0x8000
    xchg ah, al
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne _DC_100
    ret
ailssa_at_067b:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_066a
ailssa_at_0682:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_066a
_DC_101:
    mov eax, dword ptr [esi]
    add esi, 4
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_06a8
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_06af
ailssa_at_069c:
    xchg ah, al
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne _DC_101
    ret
ailssa_at_06a8:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_069c
ailssa_at_06af:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_069c
_DC_112:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_06f5
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_06fc
ailssa_at_06cc:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_0703
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_070a
ailssa_at_06dc:
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    mov word ptr [edi], ax
    mov word ptr [edi + 2], dx
    add edi, 4
    dec ecx
    jne _DC_112
    ret
ailssa_at_06f5:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_06cc
ailssa_at_06fc:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_06cc
ailssa_at_0703:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_06dc
ailssa_at_070a:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_06dc
_DC_113:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_0745
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_074c
ailssa_at_0727:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_0753
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_075a
ailssa_at_0737:
    mov word ptr [edi], ax
    mov word ptr [edi + 2], dx
    add edi, 4
    dec ecx
    jne _DC_113
    ret
ailssa_at_0745:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_0727
ailssa_at_074c:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_0727
ailssa_at_0753:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_0737
ailssa_at_075a:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_0737
_DC_114:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_07a0
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_07a7
ailssa_at_0777:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_07ae
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_07b5
ailssa_at_0787:
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    mov word ptr [edi], dx
    mov word ptr [edi + 2], ax
    add edi, 4
    dec ecx
    jne _DC_114
    ret
ailssa_at_07a0:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_0777
ailssa_at_07a7:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_0777
ailssa_at_07ae:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_0787
ailssa_at_07b5:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_0787
_DC_115:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_07f0
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_07f7
ailssa_at_07d2:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_07fe
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_0805
ailssa_at_07e2:
    mov word ptr [edi], dx
    mov word ptr [edi + 2], ax
    add edi, 4
    dec ecx
    jne _DC_115
    ret
ailssa_at_07f0:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_07d2
ailssa_at_07f7:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_07d2
ailssa_at_07fe:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_07e2
ailssa_at_0805:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_07e2
_DC_116:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_084f
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_0856
ailssa_at_0822:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_085d
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_0864
ailssa_at_0832:
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    xchg ah, al
    xchg dh, dl
    mov word ptr [edi], ax
    mov word ptr [edi + 2], dx
    add edi, 4
    dec ecx
    jne _DC_116
    ret
ailssa_at_084f:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_0822
ailssa_at_0856:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_0822
ailssa_at_085d:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_0832
ailssa_at_0864:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_0832
_DC_117:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_08a3
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_08aa
ailssa_at_0881:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_08b1
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_08b8
ailssa_at_0891:
    xchg ah, al
    xchg dh, dl
    mov word ptr [edi], ax
    mov word ptr [edi + 2], dx
    add edi, 4
    dec ecx
    jne _DC_117
    ret
ailssa_at_08a3:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_0881
ailssa_at_08aa:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_0881
ailssa_at_08b1:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_0891
ailssa_at_08b8:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_0891
_DC_118:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_0902
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_0909
ailssa_at_08d5:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_0910
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_0917
ailssa_at_08e5:
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    xchg ah, al
    xchg dh, dl
    mov word ptr [edi], dx
    mov word ptr [edi + 2], ax
    add edi, 4
    dec ecx
    jne _DC_118
    ret
ailssa_at_0902:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_08d5
ailssa_at_0909:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_08d5
ailssa_at_0910:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_08e5
ailssa_at_0917:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_08e5
_DC_119:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_0956
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_095d
ailssa_at_0934:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_0964
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_096b
ailssa_at_0944:
    xchg ah, al
    xchg dh, dl
    mov word ptr [edi], dx
    mov word ptr [edi + 2], ax
    add edi, 4
    dec ecx
    jne _DC_119
    ret
ailssa_at_0956:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_0934
ailssa_at_095d:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_0934
ailssa_at_0964:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_0944
ailssa_at_096b:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_0944
_DC_120:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_09b3
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_09ba
ailssa_at_0988:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_09c1
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_09c8
ailssa_at_0998:
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    mov word ptr [edi], ax
    mov word ptr [ebx], dx
    add edi, 2
    add ebx, 2
    dec ecx
    jne _DC_120
    ret
ailssa_at_09b3:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_0988
ailssa_at_09ba:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_0988
ailssa_at_09c1:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_0998
ailssa_at_09c8:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_0998
_DC_121:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_0a05
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_0a0c
ailssa_at_09e5:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_0a13
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_0a1a
ailssa_at_09f5:
    mov word ptr [edi], ax
    mov word ptr [ebx], dx
    add edi, 2
    add ebx, 2
    dec ecx
    jne _DC_121
    ret
ailssa_at_0a05:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_09e5
ailssa_at_0a0c:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_09e5
ailssa_at_0a13:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_09f5
ailssa_at_0a1a:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_09f5
_DC_122:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_0a62
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_0a69
ailssa_at_0a37:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_0a70
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_0a77
ailssa_at_0a47:
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    mov word ptr [edi], dx
    mov word ptr [ebx], ax
    add edi, 2
    add ebx, 2
    dec ecx
    jne _DC_122
    ret
ailssa_at_0a62:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_0a37
ailssa_at_0a69:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_0a37
ailssa_at_0a70:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_0a47
ailssa_at_0a77:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_0a47
_DC_123:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_0ab4
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_0abb
ailssa_at_0a94:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_0ac2
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_0ac9
ailssa_at_0aa4:
    mov word ptr [edi], dx
    mov word ptr [ebx], ax
    add edi, 2
    add ebx, 2
    dec ecx
    jne _DC_123
    ret
ailssa_at_0ab4:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_0a94
ailssa_at_0abb:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_0a94
ailssa_at_0ac2:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_0aa4
ailssa_at_0ac9:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_0aa4
_DC_124:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_0b15
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_0b1c
ailssa_at_0ae6:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_0b23
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_0b2a
ailssa_at_0af6:
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    xchg ah, al
    xchg dh, dl
    mov word ptr [edi], ax
    mov word ptr [ebx], dx
    add edi, 2
    add ebx, 2
    dec ecx
    jne _DC_124
    ret
ailssa_at_0b15:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_0ae6
ailssa_at_0b1c:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_0ae6
ailssa_at_0b23:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_0af6
ailssa_at_0b2a:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_0af6
_DC_125:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_0b6b
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_0b72
ailssa_at_0b47:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_0b79
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_0b80
ailssa_at_0b57:
    xchg ah, al
    xchg dh, dl
    mov word ptr [edi], ax
    mov word ptr [ebx], dx
    add edi, 2
    add ebx, 2
    dec ecx
    jne _DC_125
    ret
ailssa_at_0b6b:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_0b47
ailssa_at_0b72:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_0b47
ailssa_at_0b79:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_0b57
ailssa_at_0b80:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_0b57
_DC_126:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_0bcc
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_0bd3
ailssa_at_0b9d:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_0bda
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_0be1
ailssa_at_0bad:
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor edx, 0x8000
    xchg ah, al
    xchg dh, dl
    mov word ptr [edi], dx
    mov word ptr [ebx], ax
    add edi, 2
    add ebx, 2
    dec ecx
    jne _DC_126
    ret
ailssa_at_0bcc:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_0b9d
ailssa_at_0bd3:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_0b9d
ailssa_at_0bda:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_0bad
ailssa_at_0be1:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_0bad
_DC_127:
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    add esi, 8
    {noimm8s} cmp eax, 0x7fff
    jg ailssa_at_0c22
    {noimm8s} cmp eax, 0xffff8000
    jl ailssa_at_0c29
ailssa_at_0bfe:
    {noimm8s} cmp edx, 0x7fff
    jg ailssa_at_0c30
    {noimm8s} cmp edx, 0xffff8000
    jl ailssa_at_0c37
ailssa_at_0c0e:
    xchg ah, al
    xchg dh, dl
    mov word ptr [edi], dx
    mov word ptr [ebx], ax
    add edi, 2
    add ebx, 2
    dec ecx
    jne _DC_127
    ret
ailssa_at_0c22:
    {noimm8s} mov eax, 0x7fff
    jmp ailssa_at_0bfe
ailssa_at_0c29:
    {noimm8s} mov eax, 0xffff8000
    jmp ailssa_at_0bfe
ailssa_at_0c30:
    {noimm8s} mov edx, 0x7fff
    jmp ailssa_at_0c0e
ailssa_at_0c37:
    {noimm8s} mov edx, 0xffff8000
    jmp ailssa_at_0c0e
_M_0:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0c5e
    mov ah, byte ptr [esi]
    {noimm8s} xor eax, 0x8000
    inc esi
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_0
ailssa_at_0c5e:
    ret
_M_1:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0c82
    mov ah, byte ptr [esi]
    {noimm8s} xor eax, 0x8000
    inc esi
    movsx ebp, ax
    add dword ptr [edi], ebp
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_1
ailssa_at_0c82:
    ret
_M_2:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0cae
    mov ah, byte ptr [esi]
    mov bh, byte ptr [esi + 1]
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor ebx, 0x8000
    add esi, 2
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_2
ailssa_at_0cae:
    ret
_M_3:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0ce0
    mov ah, byte ptr [esi]
    mov bh, byte ptr [esi + 1]
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor ebx, 0x8000
    add esi, 2
    movsx ebp, ax
    add dword ptr [edi], ebp
    movsx ebp, bx
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_3
ailssa_at_0ce0:
    ret
_M_6:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0d0c
    mov bh, byte ptr [esi]
    mov ah, byte ptr [esi + 1]
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor ebx, 0x8000
    add esi, 2
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_6
ailssa_at_0d0c:
    ret
_M_7:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0d3e
    mov bh, byte ptr [esi]
    mov ah, byte ptr [esi + 1]
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor ebx, 0x8000
    add esi, 2
    movsx ebp, ax
    add dword ptr [edi], ebp
    movsx ebp, bx
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_7
ailssa_at_0d3e:
    ret
_M_8:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0d62
    mov ax, word ptr [esi]
    {noimm8s} xor eax, 0x8000
    add esi, 2
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_8
ailssa_at_0d62:
    ret
_M_9:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0d89
    mov ax, word ptr [esi]
    {noimm8s} xor eax, 0x8000
    add esi, 2
    movsx ebp, ax
    add dword ptr [edi], ebp
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_9
ailssa_at_0d89:
    ret
_M_10:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0db7
    mov ax, word ptr [esi]
    mov bx, word ptr [esi + 2]
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor ebx, 0x8000
    add esi, 4
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_10
ailssa_at_0db7:
    ret
_M_11:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0deb
    mov ax, word ptr [esi]
    mov bx, word ptr [esi + 2]
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor ebx, 0x8000
    add esi, 4
    movsx ebp, ax
    add dword ptr [edi], ebp
    movsx ebp, bx
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_11
ailssa_at_0deb:
    ret
_M_14:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0e19
    mov bx, word ptr [esi]
    mov ax, word ptr [esi + 2]
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor ebx, 0x8000
    add esi, 4
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_14
ailssa_at_0e19:
    ret
_M_15:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0e4d
    mov bx, word ptr [esi]
    mov ax, word ptr [esi + 2]
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor ebx, 0x8000
    add esi, 4
    movsx ebp, ax
    add dword ptr [edi], ebp
    movsx ebp, bx
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_15
ailssa_at_0e4d:
    ret
_M_16:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0e69
    mov ah, byte ptr [esi]
    inc esi
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_16
ailssa_at_0e69:
    ret
_M_17:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0e88
    mov ah, byte ptr [esi]
    inc esi
    movsx ebp, ax
    add dword ptr [edi], ebp
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_17
ailssa_at_0e88:
    ret
_M_18:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0ea9
    mov ah, byte ptr [esi]
    mov bh, byte ptr [esi + 1]
    add esi, 2
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_18
ailssa_at_0ea9:
    ret
_M_19:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0ed0
    mov ah, byte ptr [esi]
    mov bh, byte ptr [esi + 1]
    add esi, 2
    movsx ebp, ax
    add dword ptr [edi], ebp
    movsx ebp, bx
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_19
ailssa_at_0ed0:
    ret
_M_22:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0ef1
    mov bh, byte ptr [esi]
    mov ah, byte ptr [esi + 1]
    add esi, 2
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_22
ailssa_at_0ef1:
    ret
_M_23:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0f18
    mov bh, byte ptr [esi]
    mov ah, byte ptr [esi + 1]
    add esi, 2
    movsx ebp, ax
    add dword ptr [edi], ebp
    movsx ebp, bx
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_23
ailssa_at_0f18:
    ret
_M_24:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0f37
    mov ax, word ptr [esi]
    add esi, 2
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_24
ailssa_at_0f37:
    ret
_M_25:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0f59
    mov ax, word ptr [esi]
    add esi, 2
    movsx ebp, ax
    add dword ptr [edi], ebp
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_25
ailssa_at_0f59:
    ret
_M_26:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0f7c
    mov ax, word ptr [esi]
    mov bx, word ptr [esi + 2]
    add esi, 4
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_26
ailssa_at_0f7c:
    ret
_M_27:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0fa5
    mov ax, word ptr [esi]
    mov bx, word ptr [esi + 2]
    add esi, 4
    movsx ebp, ax
    add dword ptr [edi], ebp
    movsx ebp, bx
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_27
ailssa_at_0fa5:
    ret
_M_30:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0fc8
    mov bx, word ptr [esi]
    mov ax, word ptr [esi + 2]
    add esi, 4
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_30
ailssa_at_0fc8:
    ret
_M_31:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_0ff1
    mov bx, word ptr [esi]
    mov ax, word ptr [esi + 2]
    add esi, 4
    movsx ebp, ax
    add dword ptr [edi], ebp
    movsx ebp, bx
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_31
ailssa_at_0ff1:
    ret
_M_32:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_101d
    mov ah, byte ptr [esi]
    {noimm8s} xor eax, 0x8000
    add ecx, dword ptr [_locked + 24]
    adc esi, dword ptr [_locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_32
ailssa_at_101d:
    ret
_M_33:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_104c
    mov ah, byte ptr [esi]
    {noimm8s} xor eax, 0x8000
    add ecx, dword ptr [_locked + 24]
    adc esi, dword ptr [_locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_33
ailssa_at_104c:
    ret
_M_34:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1086
    mov ah, byte ptr [esi]
    mov bh, byte ptr [esi + 1]
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor ebx, 0x8000
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_34
ailssa_at_1086:
    ret
_M_35:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_10c6
    mov ah, byte ptr [esi]
    mov bh, byte ptr [esi + 1]
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor ebx, 0x8000
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    movsx ebp, bx
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_35
ailssa_at_10c6:
    ret
_M_38:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1100
    mov bh, byte ptr [esi]
    mov ah, byte ptr [esi + 1]
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor ebx, 0x8000
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_38
ailssa_at_1100:
    ret
_M_39:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1140
    mov bh, byte ptr [esi]
    mov ah, byte ptr [esi + 1]
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor ebx, 0x8000
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    movsx ebp, bx
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_39
ailssa_at_1140:
    ret
_M_40:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1172
    mov ax, word ptr [esi]
    {noimm8s} xor eax, 0x8000
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_40
ailssa_at_1172:
    ret
_M_41:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_11a7
    mov ax, word ptr [esi]
    {noimm8s} xor eax, 0x8000
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_41
ailssa_at_11a7:
    ret
_M_42:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_11e3
    mov ax, word ptr [esi]
    mov bx, word ptr [esi + 2]
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor ebx, 0x8000
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_42
ailssa_at_11e3:
    ret
_M_43:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1225
    mov ax, word ptr [esi]
    mov bx, word ptr [esi + 2]
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor ebx, 0x8000
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    movsx ebp, bx
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_43
ailssa_at_1225:
    ret
_M_46:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1261
    mov bx, word ptr [esi]
    mov ax, word ptr [esi + 2]
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor ebx, 0x8000
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_46
ailssa_at_1261:
    ret
_M_47:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_12a3
    mov bx, word ptr [esi]
    mov ax, word ptr [esi + 2]
    {noimm8s} xor eax, 0x8000
    {noimm8s} xor ebx, 0x8000
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    movsx ebp, bx
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_47
ailssa_at_12a3:
    ret
_M_48:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_12ca
    mov ah, byte ptr [esi]
    add ecx, dword ptr [_locked + 24]
    adc esi, dword ptr [_locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_48
ailssa_at_12ca:
    ret
_M_49:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_12f4
    mov ah, byte ptr [esi]
    add ecx, dword ptr [_locked + 24]
    adc esi, dword ptr [_locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_49
ailssa_at_12f4:
    ret
_M_50:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1323
    mov ah, byte ptr [esi]
    mov bh, byte ptr [esi + 1]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_50
ailssa_at_1323:
    ret
_M_51:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1358
    mov ah, byte ptr [esi]
    mov bh, byte ptr [esi + 1]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    movsx ebp, bx
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_51
ailssa_at_1358:
    ret
_M_54:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1387
    mov bh, byte ptr [esi]
    mov ah, byte ptr [esi + 1]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_54
ailssa_at_1387:
    ret
_M_55:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_13bc
    mov bh, byte ptr [esi]
    mov ah, byte ptr [esi + 1]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    movsx ebp, bx
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_55
ailssa_at_13bc:
    ret
_M_56:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_13e9
    mov ax, word ptr [esi]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_56
ailssa_at_13e9:
    ret
_M_57:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1419
    mov ax, word ptr [esi]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_57
ailssa_at_1419:
    ret
_M_58:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_144a
    mov ax, word ptr [esi]
    mov bx, word ptr [esi + 2]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_58
ailssa_at_144a:
    ret
_M_59:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1481
    mov ax, word ptr [esi]
    mov bx, word ptr [esi + 2]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    movsx ebp, bx
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_59
ailssa_at_1481:
    ret
_M_62:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_14b2
    mov bx, word ptr [esi]
    mov ax, word ptr [esi + 2]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_62
ailssa_at_14b2:
    ret
_M_63:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_14e9
    mov bx, word ptr [esi]
    mov ax, word ptr [esi + 2]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    movsx ebp, ax
    add dword ptr [edi], ebp
    movsx ebp, bx
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_63
ailssa_at_14e9:
    ret
_M_64:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1505
    mov al, byte ptr [esi]
    inc esi
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_64
ailssa_at_1505:
    ret
_M_65:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_152b
    mov al, byte ptr [esi]
    inc esi
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    mov ebp, dword ptr [edx + eax*4 + 0x400]
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_65
ailssa_at_152b:
    ret
_M_66:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_154c
    mov al, byte ptr [esi]
    mov bl, byte ptr [esi + 1]
    add esi, 2
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_66
ailssa_at_154c:
    ret
_M_67:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1577
    mov al, byte ptr [esi]
    mov bl, byte ptr [esi + 1]
    add esi, 2
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    mov ebp, dword ptr [edx + ebx*4 + 0x400]
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_67
ailssa_at_1577:
    ret
_M_70:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1598
    mov bl, byte ptr [esi]
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_70
ailssa_at_1598:
    ret
_M_71:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_15c3
    mov bl, byte ptr [esi]
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    mov ebp, dword ptr [edx + ebx*4 + 0x400]
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_71
ailssa_at_15c3:
    ret
_M_72:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_15e2
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_72
ailssa_at_15e2:
    ret
_M_73:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_160b
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    mov ebp, dword ptr [edx + eax*4 + 0x400]
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_73
ailssa_at_160b:
    ret
_M_74:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_162d
    mov al, byte ptr [esi + 1]
    mov bl, byte ptr [esi + 3]
    add esi, 4
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_74
ailssa_at_162d:
    ret
_M_75:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1659
    mov al, byte ptr [esi + 1]
    mov bl, byte ptr [esi + 3]
    add esi, 4
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    mov ebp, dword ptr [edx + ebx*4 + 0x400]
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_75
ailssa_at_1659:
    ret
_M_78:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_167b
    mov bl, byte ptr [esi + 1]
    mov al, byte ptr [esi + 3]
    add esi, 4
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_78
ailssa_at_167b:
    ret
_M_79:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_16a7
    mov bl, byte ptr [esi + 1]
    mov al, byte ptr [esi + 3]
    add esi, 4
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    mov ebp, dword ptr [edx + ebx*4 + 0x400]
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_79
ailssa_at_16a7:
    ret
_M_96:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_16ce
    mov al, byte ptr [esi]
    add ecx, dword ptr [_locked + 24]
    adc esi, dword ptr [_locked + 28]
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_96
ailssa_at_16ce:
    ret
_M_97:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_16ff
    mov al, byte ptr [esi]
    add ecx, dword ptr [_locked + 24]
    adc esi, dword ptr [_locked + 28]
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    mov ebp, dword ptr [edx + eax*4 + 0x400]
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_97
ailssa_at_16ff:
    ret
_M_98:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_172e
    mov al, byte ptr [esi]
    mov bl, byte ptr [esi + 1]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_98
ailssa_at_172e:
    ret
_M_99:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1767
    mov al, byte ptr [esi]
    mov bl, byte ptr [esi + 1]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    mov ebp, dword ptr [edx + ebx*4 + 0x400]
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_99
ailssa_at_1767:
    ret
_M_102:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1796
    mov bl, byte ptr [esi]
    mov al, byte ptr [esi + 1]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_102
ailssa_at_1796:
    ret
_M_103:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_17cf
    mov bl, byte ptr [esi]
    mov al, byte ptr [esi + 1]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    mov ebp, dword ptr [edx + ebx*4 + 0x400]
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_103
ailssa_at_17cf:
    ret
_M_104:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_17fc
    mov al, byte ptr [esi + 1]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_104
ailssa_at_17fc:
    ret
_M_105:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1833
    mov al, byte ptr [esi + 1]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    mov ebp, dword ptr [edx + eax*4 + 0x400]
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_105
ailssa_at_1833:
    ret
_M_106:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1863
    mov al, byte ptr [esi + 1]
    mov bl, byte ptr [esi + 3]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_106
ailssa_at_1863:
    ret
_M_107:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_189d
    mov al, byte ptr [esi + 1]
    mov bl, byte ptr [esi + 3]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    mov ebp, dword ptr [edx + ebx*4 + 0x400]
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_107
ailssa_at_189d:
    ret
_M_110:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_18cd
    mov bl, byte ptr [esi + 1]
    mov al, byte ptr [esi + 3]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    add edi, 4
    cmp edi, dword ptr [_locked + 20]
    jb _M_110
ailssa_at_18cd:
    ret
_M_111:
    cmp esi, dword ptr [_locked + 12]
    jae ailssa_at_1907
    mov bl, byte ptr [esi + 1]
    mov al, byte ptr [esi + 3]
    {load} xor ebp, ebp
    add ecx, dword ptr [_locked + 24]
    {load} adc ebp, ebp
    add esi, dword ptr [ebp*4 + _locked + 28]
    mov ebp, dword ptr [edx + eax*4]
    add dword ptr [edi], ebp
    mov ebp, dword ptr [edx + ebx*4 + 0x400]
    add dword ptr [edi + 4], ebp
    add edi, 8
    cmp edi, dword ptr [_locked + 20]
    jb _M_111
ailssa_at_1907:
    ret
_AILSSA_merge:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push edi
    push ds
    push es
    mov ecx, dword ptr [ebp + 8]
    mov edi, dword ptr [ecx]
    {noimm8s} mov eax, 0
    cmp dword ptr [edi + 0x18], 2
    je ailssa_at_1926
    cmp dword ptr [edi + 0x18], 3
    jne ailssa_at_1929
ailssa_at_1926:
    or eax, 1
ailssa_at_1929:
    cmp dword ptr [ecx + 0x34], 2
    je ailssa_at_1935
    cmp dword ptr [ecx + 0x34], 3
    jne ailssa_at_1944
ailssa_at_1935:
    or eax, 2
    {noimm8s} test dword ptr [ecx + 0x38], 2
    je ailssa_at_1944
    or eax, 4
ailssa_at_1944:
    cmp dword ptr [ecx + 0x34], 1
    je ailssa_at_1950
    cmp dword ptr [ecx + 0x34], 3
    jne ailssa_at_1953
ailssa_at_1950:
    or eax, 8
ailssa_at_1953:
    cmp dword ptr [ecx + 0x40], 0x7f
    jne ailssa_at_195f
    cmp dword ptr [ecx + 0x44], 0x40
    je ailssa_at_1964
ailssa_at_195f:
    or eax, 0x40
    jmp ailssa_at_1970
ailssa_at_1964:
    {noimm8s} test dword ptr [ecx + 0x38], 1
    je ailssa_at_1970
    or eax, 0x10
ailssa_at_1970:
    mov dword ptr [_locked + 4], eax
    {noimm8s} mov eax, 0
    mov edx, dword ptr [ecx + 0x3c]
    cmp edx, 0
    jg ailssa_at_1987
    {noimm8s} mov edx, 1
ailssa_at_1987:
    mov ebx, dword ptr [edi + 0x14]
    shl ebx, 0x10
    div ebx
    {load} mov edx, eax
    {noimm8s} sub edx, 0x10000
    jg ailssa_at_199b
    neg edx
ailssa_at_199b:
    cmp edx, dword ptr [_AIL_preference + 24]
    jbe ailssa_at_19e5
    {load} mov ebx, eax
    shr ebx, 0x10
    shl eax, 0x10
    mov dword ptr [_locked + 24], eax
    {load} mov eax, ebx
    inc ebx
    {noimm8s} test dword ptr [_locked + 4], 2
    je ailssa_at_19c3
    shl eax, 1
    shl ebx, 1
ailssa_at_19c3:
    {noimm8s} test dword ptr [_locked + 4], 8
    je ailssa_at_19d3
    shl eax, 1
    shl ebx, 1
ailssa_at_19d3:
    mov dword ptr [_locked + 28], eax
    mov dword ptr [_locked + 32], ebx
    or dword ptr [_locked + 4], 0x20
ailssa_at_19e5:
    mov eax, dword ptr [edi + 0x50]
    mov dword ptr [_locked + 16], eax
    add eax, dword ptr [edi + 0x4c]
    mov dword ptr [_locked + 20], eax
    mov edi, dword ptr [_locked + 16]
ailssa_at_19fb:
    mov ebx, dword ptr [ecx + 0x28]
    mov eax, dword ptr [ecx + ebx*4 + 8]
    add eax, dword ptr [ecx + ebx*4 + 0x18]
    mov dword ptr [_locked + 8], eax
    mov eax, dword ptr [ecx + ebx*4 + 8]
    add eax, dword ptr [ecx + ebx*4 + 0x10]
    mov dword ptr [_locked + 12], eax
    cmp dword ptr [ecx + 0x848], 0
    {disp32} jne ailssa_at_1ae1
ailssa_at_1a25:
    mov esi, dword ptr [_locked + 8]
    lea edx, [ecx + 0x48]
    {noimm8s} mov eax, 0
    {noimm8s} mov ebx, 0
    {noimm8s} mov ecx, 0x80000000
    push ebp
    mov ebp, dword ptr [_locked + 4]
    call dword ptr [ebp*4 + sample_mixing_dispatch]
    pop ebp
    mov ecx, dword ptr [ebp + 8]
    mov ebx, dword ptr [ecx + 0x28]
    {load} mov eax, esi
    sub eax, dword ptr [ecx + ebx*4 + 8]
    mov dword ptr [ecx + ebx*4 + 0x18], eax
    cmp esi, dword ptr [_locked + 12]
    jb ailssa_at_1ac9
    cmp dword ptr [ecx + 0x84c], 0
    {disp32} jne ailssa_at_1af5
ailssa_at_1a71:
    cmp dword ptr [ecx + 0x30], 0
    je ailssa_at_1a80
    cmp dword ptr [ecx + 0x30], 1
    je ailssa_at_1a99
    dec dword ptr [ecx + 0x30]
ailssa_at_1a80:
    mov ebx, dword ptr [ecx + 0x28]
    {noimm8s} mov dword ptr [ecx + ebx*4 + 0x18], 0
    cmp edi, dword ptr [_locked + 20]
    {disp32} jb ailssa_at_19fb
    jmp ailssa_at_1ac9
ailssa_at_1a99:
    mov ebx, dword ptr [ecx + 0x28]
    xor ebx, 1
    cmp dword ptr [ecx + ebx*4 + 0x20], 0
    jne ailssa_at_1ab9
    cmp dword ptr [ecx + ebx*4 + 0x10], 0
    je ailssa_at_1ac9
    cmp dword ptr [ecx + ebx*4 + 0x18], 0
    jne ailssa_at_1ac9
    mov dword ptr [ecx + 0x28], ebx
    jmp ailssa_at_1a80
ailssa_at_1ab9:
    {noimm8s} mov dword ptr [ecx + 4], 2
    cmp dword ptr [ecx + 0x850], 0
    jne ailssa_at_1ad0
ailssa_at_1ac9:
    pop es
    pop ds
    pop edi
    pop esi
    pop ebx
    leave
    ret
ailssa_at_1ad0:
    push ecx
    {load} mov esi, esp
    {load} mov eax, ecx
    push eax
    call dword ptr [ecx + 0x850]
    {load} mov esp, esi
    pop ecx
    jmp ailssa_at_1ac9
ailssa_at_1ae1:
    push ecx
    {load} mov esi, esp
    {load} mov eax, ecx
    push eax
    call dword ptr [ecx + 0x848]
    {load} mov esp, esi
    pop ecx
    {disp32} jmp ailssa_at_1a25
ailssa_at_1af5:
    push ecx
    {load} mov esi, esp
    {load} mov eax, ecx
    push eax
    call dword ptr [ecx + 0x84c]
    {load} mov esp, esi
    pop ecx
    {disp32} jmp ailssa_at_1a71
_AILSSA_DMA_copy:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push edi
    push ds
    push es
    mov ebx, dword ptr [ebp + 8]
    mov eax, dword ptr [ebx + 0x1c]
    and eax, 0xf
    cmp dword ptr [ebx + 0x18], 2
    je ailssa_at_1b26
    cmp dword ptr [ebx + 0x18], 3
    jne ailssa_at_1b29
ailssa_at_1b26:
    or eax, 0x10
ailssa_at_1b29:
    cmp dword ptr [ebx + 0x18], 1
    je ailssa_at_1b35
    cmp dword ptr [ebx + 0x18], 3
    jne ailssa_at_1b38
ailssa_at_1b35:
    or eax, 0x20
ailssa_at_1b38:
    cmp dword ptr [ebx + 0x64], 0
    je ailssa_at_1b41
    or eax, 0x40
ailssa_at_1b41:
    mov dword ptr [_locked + 4], eax
    mov esi, dword ptr [ebx + 0x50]
    mov ecx, dword ptr [ebx + 0x48]
    {noimm8s} test dword ptr [ebx + 0x1c], 0x20
    jne ailssa_at_1b6f
    mov eax, dword ptr [ebp + 0xc]
    mov edi, dword ptr [ebx + eax*4 + 0x2c]
    {noimm8s} test dword ptr [ebx + 0x1c], 8
    je ailssa_at_1b88
    mov eax, dword ptr [ebx + 0x10]
    shr eax, 1
    lea ebx, [eax + edi]
    jmp ailssa_at_1b88
ailssa_at_1b6f:
    or dword ptr [_locked + 4], 8
    mov eax, dword ptr [ebx + 0x10]
    mov edi, dword ptr [ebx + 0x2c]
    lea ebx, [eax + edi]
    shr eax, 1
    mul dword ptr [ebp + 0xc]
    {load} add edi, eax
    {load} add ebx, eax
ailssa_at_1b88:
    mov eax, dword ptr [_locked + 4]
    call dword ptr [eax*4 + sample_conversion_dispatch]
    pop es
    pop ds
    pop edi
    pop esi
    pop ebx
    leave
    ret
_AILSSA_flush_buffer:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push edi
    push ds
    push es
    cld
    push ds
    pop es
    mov ebx, dword ptr [ebp + 8]
    mov edi, dword ptr [ebx + 0x50]
    mov ecx, dword ptr [ebx + 0x4c]
    {noimm8s} mov eax, 0
    push ecx
    and ecx, 3
    rep stosb byte ptr es:[edi], al
    pop ecx
    shr ecx, 2
    rep stosd dword ptr es:[edi], eax
    pop es
    pop ds
    pop edi
    pop esi
    pop ebx
    leave
    ret
_AILSSA_VMM_lock:
    push ebx
    push esi
    push edi
    push ds
    push es
    {noimm8s} push OFFSET FLAT:_locked + 36
    {noimm8s} push OFFSET FLAT:_locked + 4
    call _VMM_lock_range
    add esp, 8
    {noimm8s} push OFFSET FLAT:_AILSSA_VMM_lock
    {noimm8s} push OFFSET FLAT:sample_conversion_dispatch
    call _VMM_lock_range
    add esp, 8
    pop es
    pop ds
    pop edi
    pop esi
    pop ebx
    ret
    # Regenerate zero-filled link alignment to the next 4-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 3
ps_module_end:
