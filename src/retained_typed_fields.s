# Typed initializers from older declarations and proven serial configuration inputs.
# Modified 2026-11-25: COM2/COM4; see docs/SERIAL-SETUP-FIELDS.md.
.code32
.text
.globl ps_module_start, ps_module_end
.if RETAINED_TYPED_FIELD < 0 || RETAINED_TYPED_FIELD >= 38
    .error "Invalid retained typed field selector"
.endif
ps_module_start:
.if RETAINED_TYPED_FIELD == 0
_bTintPal:
    .short 1
.endif
.if RETAINED_TYPED_FIELD == 1
_active_song:
    .short -1
.endif
.if RETAINED_TYPED_FIELD == 2
_nModemPlayer:
    .long -1
.endif
.if RETAINED_TYPED_FIELD == 3
_lifepages:
    .short 4
.endif
.if RETAINED_TYPED_FIELD == 4
_lifeframe:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 5
_weaponnum:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 6
_hurtpages:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 7
_hurtstate:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 8
_hurtframe:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 9
_droppages:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 10
_dropstate:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 11
_dropframe:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 12
_dropanim:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 13
_gunnew:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 14
_gunnum:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 15
_gundelay:
    .short 6
.endif
.if RETAINED_TYPED_FIELD == 16
_guntimer:
    .short 90
.endif
.if RETAINED_TYPED_FIELD == 17
_gun0pages:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 18
_gun0state:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 19
_gun0frame:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 20
_gun1frame:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 21
_gun1state:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 22
_shotindex:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 23
_shotframe:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 24
_itemindex:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 25
_itemframe:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 26
_itemstate:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 27
_itemlast:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 28
_itemmode:
    .short 0
.endif
.if RETAINED_TYPED_FIELD == 29
_ItemLookup:
    .short 91, 72, 68, 76, 87, 79, 83, 67
.endif
.if RETAINED_TYPED_FIELD == 30
_ItemPopin:
    .short 93, 75, 71, 78, 90, 82, 86, 67
.endif
.if RETAINED_TYPED_FIELD == 31
_ItemPopout:
    .short 92, 74, 70, 77, 89, 81, 85, 67
.endif
.if RETAINED_TYPED_FIELD == 32
_DropLookup:
    .short 99, 103, 107, 111, 115, 119, 123, 67
.endif
.if RETAINED_TYPED_FIELD == 33
_Select:
    .short 93, 91, 92 # item 0
    .short 75, 72, 74 # item 1
    .short 71, 68, 70 # item 2
    .short 78, 76, 77 # item 3
    .short 90, 87, 89 # item 4
    .short 82, 79, 81 # item 5
    .short 86, 83, 85 # item 6
.endif
.if RETAINED_TYPED_FIELD == 34
serial_com_port_1_io_base:
    .short 0x3f8 # Explicit configuration port 1 I/O base
.endif
.if RETAINED_TYPED_FIELD == 35
serial_com_port_3_io_base:
    .short 0x3e8 # Explicit configuration port 3 I/O base
.endif
.if RETAINED_TYPED_FIELD == 36
serial_com_port_2_io_base:
    .short 0x2f8 # Original setup supports configuration port 2
.endif
.if RETAINED_TYPED_FIELD == 37
serial_com_port_4_io_base:
    .short 0x2e8 # Original setup supports configuration port 4
.endif
ps_module_end:
