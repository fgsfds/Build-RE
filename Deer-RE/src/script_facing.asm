; Paired Watcom and retail register choices for script opcodes 2, 42 and 51.
; Watcom supplies the calls and branches between these sequences.
segment _TEXT public align=16 use32 class=CODE
segment CONST public align=4 use32 class=DATA
segment CONST2 public align=4 use32 class=DATA
segment _DATA public align=4 use32 class=DATA
segment _BSS public align=4 use32 class=BSS
group DGROUP CONST CONST2 _DATA _BSS
group FLAT
segment _TEXT
extern _g_p, _otherp, _players

; Opcode 2 holds the script pointer in EDX or EAX after checking
; gotweapon. The second argument to addweapon is a signed short in EDX.
compiled_weapon:
    movsx edx, word [edx]
original_weapon:
    movsx edx, word [eax]

player_size equ 0x623
posx        equ 0x214
posy        equ 0x218
angle       equ -0x38

; Load the signed 16-bit index in the upper half of a dword.
%macro player_offset 2
    mov %1, [%2 - 2 wrt FLAT]
    sar %1, 16
    imul %1, %1, player_size
%endmacro

; Opcode 42 passes the sector address in EBX and the signed Y coordinate
; in EDX. Using EAX for g_p after LEA saves one byte on the absolute load.
cursectnum equ 0x29a
compiled_sector:
    player_offset edx, _g_p
    lea ebx, [eax + cursectnum]
    mov edx, [_players + edx + posy wrt FLAT]
original_sector:
    lea ebx, [eax + cursectnum]
    player_offset eax, _g_p
    mov edx, [_players + eax + posy wrt FLAT]

; Opcode 51 computes the signed angle facing the player.
; The two player offsets stay live across the common Y subtraction.
%macro multiplayer_y 2
    player_offset %1, _g_p
    player_offset %2, _otherp
    mov eax, [_players + %1 + posy wrt FLAT]
    mov edx, [_players + %2 + posy wrt FLAT]
%endmacro
compiled_players:
    multiplayer_y ecx, ebx
original_players:
    multiplayer_y ebx, ecx

%macro multiplayer_x 2
    mov eax, [_players + %1 + posx wrt FLAT]
    sub eax, [_players + %2 + posx wrt FLAT]
%endmacro
compiled_delta:
    multiplayer_x ecx, ebx
original_delta:
    multiplayer_x ebx, ecx

; In single-player mode ECX receives the actor address in the common
; code. Pass Y in EDX and leave EAX and EDI for the final X subtraction.
compiled_player:
    player_offset edx, _g_p
original_player:
    player_offset ebx, _g_p
compiled_actor:
    mov ebx, [ecx + 4]
    sub ebx, [_players + edx + posy wrt FLAT]
    mov eax, [ecx]
    mov edi, [_players + edx + posx wrt FLAT]
    mov edx, ebx
original_actor:
    mov edx, [ecx + 4]
    mov eax, [ecx]
    mov esi, [_players + ebx + posy wrt FLAT]
    mov edi, [_players + ebx + posx wrt FLAT]
    sub edx, esi

; The compiler keeps both signed branches and the final condition test.
compiled_lower:
    mov esi, [ebp + angle]
    cmp esi, -128
original_lower:
    mov ecx, [ebp + angle]
    cmp ecx, -128
compiled_upper:
    cmp esi, 128
original_upper:
    cmp ecx, 128
compiled_false:
    xor eax, eax
    mov [ebp + angle], eax
original_false:
    xor edi, edi
    mov [ebp + angle], edi
