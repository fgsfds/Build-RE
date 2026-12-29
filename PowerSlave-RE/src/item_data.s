# SPDX-License-Identifier: GPL-2.0-only
# Copyright (C) 2010-2019 EDuke32 developers and contributors
# Copyright (C) 2019 sirlemonhead, Nuke.YKT
# Derived from PCExhumed items.cpp at 497385d64b97f4fd13b6efb3929df0f2ab3adc87.
# Modified 2026-11-24 to express the DOS fields in GNU assembly.
# See licenses/GPL-2.0.txt and docs/ITEM-DATA-NOTICE.txt.
.code32
.text
.globl ps_module_start, ps_module_end

.equ no_item_animation, -1
.macro item_animation sequence, repeat
    .word \sequence
    .word \repeat
.endm

ps_module_start:
_nItemAnimInfo:
    item_animation no_item_animation, 32  # Sprite status 906
    item_animation no_item_animation, 32  # Sprite status 907
    item_animation no_item_animation, 32  # Sprite status 908
    item_animation no_item_animation, 32  # Sprite status 909
    item_animation no_item_animation, 32  # Sprite status 910
    item_animation 6, 64  # Sprite status 911
    item_animation no_item_animation, 48  # Sprite status 912
    item_animation 0, 64  # Sprite status 913
    item_animation 1, 64  # Sprite status 914
    item_animation no_item_animation, 32  # Sprite status 915
    item_animation 4, 64  # Sprite status 916
    item_animation 5, 64  # Sprite status 917
    item_animation 16, 64  # Sprite status 918
    item_animation 10, 64  # Sprite status 919
    item_animation no_item_animation, 32  # Sprite status 920
    item_animation 8, 64  # Sprite status 921
    item_animation 9, 64  # Sprite status 922
    item_animation no_item_animation, 40  # Sprite status 923
    item_animation no_item_animation, 32  # Sprite status 924
    item_animation 7, 64  # Sprite status 925
    item_animation no_item_animation, 32  # Sprite status 926
    item_animation no_item_animation, 32  # Sprite status 927
    item_animation no_item_animation, 32  # Sprite status 928
    item_animation no_item_animation, 32  # Sprite status 929
    item_animation no_item_animation, 32  # Sprite status 930
    item_animation no_item_animation, 32  # Sprite status 931
    item_animation no_item_animation, 32  # Sprite status 932
    item_animation no_item_animation, 32  # Sprite status 933
    item_animation no_item_animation, 32  # Sprite status 934
    item_animation no_item_animation, 32  # Sprite status 935
    item_animation no_item_animation, 32  # Sprite status 936
    item_animation 14, 64  # Sprite status 937
    item_animation 15, 32  # Sprite status 938
    item_animation no_item_animation, 32  # Sprite status 939
    item_animation no_item_animation, 32  # Sprite status 940
    item_animation no_item_animation, 32  # Sprite status 941
    item_animation no_item_animation, 32  # Sprite status 942
    item_animation no_item_animation, 32  # Sprite status 943
    item_animation no_item_animation, 32  # Sprite status 944
    item_animation 17, 48  # Sprite status 945
    item_animation 18, 48  # Sprite status 946
    item_animation 19, 48  # Sprite status 947
    item_animation 20, 48  # Sprite status 948
    item_animation 24, 64  # Sprite status 949
    item_animation 21, 64  # Sprite status 950
    item_animation 23, 32  # Sprite status 951
    item_animation no_item_animation, 32  # Sprite status 952
    item_animation no_item_animation, 32  # Sprite status 953
    item_animation no_item_animation, 32  # Sprite status 954
    item_animation no_item_animation, 32  # Sprite status 955
    item_animation no_item_animation, 32  # Sprite status 956
    item_animation no_item_animation, 32  # Sprite status 957
    item_animation no_item_animation, 32  # Sprite status 958
    item_animation 11, 30  # Sprite status 959
    item_animation no_item_animation, 32  # Sprite status 960
    item_animation no_item_animation, 32  # Sprite status 961
    item_animation no_item_animation, 32  # Sprite status 962
    item_animation no_item_animation, 32  # Sprite status 963
    item_animation no_item_animation, 32  # Sprite status 964
    item_animation no_item_animation, 32  # Sprite status 965

_nItemMagic:
heart_magic_cost:
    .word 500
scarab_magic_cost:
    .word 1000
torch_magic_cost:
    .word 100
hand_magic_cost:
    .word 500
eye_magic_cost:
    .word 400
mask_magic_cost:
    .word 200
item_magic_cost_6:
    .word 700
item_magic_cost_7:
    .word 0
ps_module_end:
