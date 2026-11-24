# "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
# Ken Silverman's official web site is https://www.advsys.net/ken.
# See licenses/BUILDLIC.TXT and docs/PCX-DATA-NOTICE.txt for the source license/notice.
# Reconstructed 2026-11-24 using typed PCX fields and palette generation.
.code32
.text
.globl ps_module_start, ps_module_end

.equ capture_width, 320
.equ capture_height, 200
.equ palette_colors, 16
.equ grayscale_step, 8
.equ dac_low, 21
.equ dac_high, 42

ps_module_start:
_pcxheader:
    .byte 10, 5, 1, 8  # Manufacturer, version, encoding, bits per plane.
    .word 0, 0, capture_width - 1, capture_height - 1  # Image bounds.
    .word capture_width, capture_height  # Initial resolution fields.

pcx_header_color_map:
    .set shade, 0
    .rept palette_colors
        .byte shade, shade, shade
        .set shade, shade + grayscale_step
    .endr

    .byte 0, 1  # Reserved byte and plane count.
    .word capture_width  # Bytes per line.
    .word 0, 0, 0  # Palette info and optional screen dimensions.
    .zero 54  # Reserved PCX header filler.

_vgapal16:
    .set color, 0
    .rept palette_colors
        .set intensity, dac_low * (color >> 3)
        .byte intensity + dac_high * ((color >> 2) & 1)
        .if color == 6
            .byte dac_low  # Brown reduces the green component.
        .else
            .byte intensity + dac_high * ((color >> 1) & 1)
        .endif
        .byte intensity + dac_high * (color & 1)
        .set color, color + 1
    .endr
ps_module_end:
