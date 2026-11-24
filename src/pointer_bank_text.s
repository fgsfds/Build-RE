# Reconstructed 2026-11-24 from the named config and sequence pointer banks.
# Select the contiguous ASCIIZ group with POINTER_TEXT_GROUP.
.code32
.text

.globl ps_module_start, ps_module_end

ps_module_start:
.if POINTER_TEXT_GROUP == 0
sequence_name_sword:
    .asciz "sword"
.endif

.if POINTER_TEXT_GROUP == 1
sequence_name_m_60:
    .asciz "m_60"
.endif

.if POINTER_TEXT_GROUP == 2
sequence_name_cobra:
    .asciz "cobra"
.endif

.if POINTER_TEXT_GROUP == 3
sequence_name_glove:
    .asciz "glove"
sequence_name_mummy:
    .asciz "mummy"
sequence_name_skull:
    .asciz "skull"
sequence_name_poof:
    .asciz "poof"
sequence_name_kapow:
    .asciz "kapow"
.endif

.if POINTER_TEXT_GROUP == 4
sequence_name_fish:
    .asciz "fish"
.endif

.if POINTER_TEXT_GROUP == 5
sequence_name_wasp:
    .asciz "wasp"
.endif

.if POINTER_TEXT_GROUP == 6
sequence_name_scorp:
    .asciz "scorp"
sequence_name_joe:
    .asciz "joe"
.endif

.if POINTER_TEXT_GROUP == 7
sequence_name_dead:
    .asciz "dead"
.endif

.if POINTER_TEXT_GROUP == 8
sequence_name_lion:
    .asciz "lion"
sequence_name_items:
    .asciz "items"
sequence_name_lavag:
    .asciz "lavag"
.endif

.if POINTER_TEXT_GROUP == 9
sequence_name_rex:
    .asciz "rex"
sequence_name_set:
    .asciz "set"
sequence_name_queen:
    .asciz "queen"
sequence_name_roach:
    .asciz "roach"
sequence_name_hawk:
    .asciz "hawk"
.endif

.if POINTER_TEXT_GROUP == 10
sequence_name_arrow:
    .asciz "arrow"
sequence_name_fonts:
    .asciz "fonts"
sequence_name_drips:
    .asciz "drips"
.endif

.if POINTER_TEXT_GROUP == 11
sequence_name_font2:
    .asciz "font2"
.endif

.if POINTER_TEXT_GROUP == 12
sequence_name_blood:
    .asciz "blood"
sequence_name_drum:
    .asciz "drum"
sequence_name_poof2:
    .asciz "poof2"
.endif

.if POINTER_TEXT_GROUP == 13
sequence_name_rat:
    .asciz "rat"
.endif

.if POINTER_TEXT_GROUP == 14
config_function_run:
    .asciz "Run"
config_function_jump:
    .asciz "Jump"
.endif

.if POINTER_TEXT_GROUP == 15
config_function_fire:
    .asciz "Fire"
config_function_open:
    .asciz "Open"
.endif

.if POINTER_TEXT_GROUP == 16
config_function_pause:
    .asciz "Pause"
config_function_map:
    .asciz "Map"
.endif

.if POINTER_TEXT_GROUP == 17
config_key_up:
    .asciz "Up"
config_key_kpad8:
    .asciz "Kpad8"
config_key_down:
    .asciz "Down"
config_key_kpad2:
    .asciz "Kpad2"
config_key_left:
    .asciz "Left"
config_key_kpad4:
    .asciz "Kpad4"
config_key_right:
    .asciz "Right"
config_key_kpad6:
    .asciz "Kpad6"
config_key_lalt:
    .asciz "LAlt"
config_key_ralt:
    .asciz "RAlt"
config_key_comma:
    .asciz ","
config_unbound:
    .asciz ""
config_key_period:
    .asciz "."
.endif

.if POINTER_TEXT_GROUP == 18
config_key_a:
    .asciz "A"
config_key_z:
    .asciz "Z"
config_key_lctrl:
    .asciz "LCtrl"
config_key_rctrl:
    .asciz "RCtrl"
config_key_space:
    .asciz "Space"
config_key_pgup:
    .asciz "PgUp"
config_key_pgdn:
    .asciz "PgDn"
config_key_home:
    .asciz "Home"
.endif

.if POINTER_TEXT_GROUP == 19
config_key_t:
    .asciz "T"
config_key_1:
    .asciz "1"
config_key_2:
    .asciz "2"
config_key_3:
    .asciz "3"
config_key_4:
    .asciz "4"
config_key_5:
    .asciz "5"
config_key_6:
    .asciz "6"
config_key_7:
    .asciz "7"
config_key_slash:
    .asciz "/"
config_key_tab:
    .asciz "Tab"
config_key_equals:
    .asciz "="
config_key_minus:
    .asciz "-"
config_key_f11:
    .asciz "F11"
config_key_kpad_minus:
    .asciz "Kpad-"
config_key_kpad_plus:
    .asciz "Kpad+"
config_key_enter:
    .asciz "Enter"
config_key_left_bracket:
    .asciz "["
config_key_right_bracket:
    .asciz "]"
config_key_f7:
    .asciz "F7"
config_key_f8:
    .asciz "F8"
.endif

.if POINTER_TEXT_GROUP == 20
config_function_weapon_8:
    .asciz "Weapon_8"
config_function_weapon_9:
    .asciz "Weapon_9"
config_function_weapon_10:
    .asciz "Weapon_10"
config_function_pause:
    .asciz "Pause"
config_function_map:
    .asciz "Map"
.endif

.if POINTER_TEXT_GROUP == 21
config_key_t:
    .asciz "T"
config_key_1:
    .asciz "1"
config_key_2:
    .asciz "2"
config_key_3:
    .asciz "3"
config_key_4:
    .asciz "4"
config_key_5:
    .asciz "5"
config_key_6:
    .asciz "6"
config_key_7:
    .asciz "7"
config_key_8:
    .asciz "8"
config_key_9:
    .asciz "9"
config_key_0:
    .asciz "0"
config_key_tab:
    .asciz "Tab"
config_key_equals:
    .asciz "="
config_key_minus:
    .asciz "-"
config_key_f11:
    .asciz "F11"
config_key_kpad_minus:
    .asciz "Kpad-"
config_key_kpad_plus:
    .asciz "Kpad+"
config_key_enter:
    .asciz "Enter"
config_key_left_bracket:
    .asciz "["
config_key_right_bracket:
    .asciz "]"
.endif

ps_module_end:
