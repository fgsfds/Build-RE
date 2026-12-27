/* Video page and glyph selection shared by the text rendering paths. */
extern short video_mode, mono_text_selector, color_text_selector;
extern long mono_text_offset, color_text_offset;
extern void cell_offset(long);
#pragma aux cell_offset = "" parm [eax] modify exact [];
extern void cell_selector(short);
#pragma aux cell_selector = "" parm [dx] modify exact [];
void select_text_cell_buffer(void);
#pragma aux select_text_cell_buffer modify exact [eax edx] aborts;
void select_text_cell_buffer(void)
{
    if (video_mode == 7) {
        cell_offset(mono_text_offset);
        cell_selector(mono_text_selector);
    } else {
        cell_offset(color_text_offset);
        cell_selector(color_text_selector);
    }
}

/* The row mover keeps the text selector in CX. */
extern void row_selector(short);
#pragma aux row_selector = "" parm [cx] modify exact [];
void select_text_row_buffer(void);
#pragma aux select_text_row_buffer modify exact [eax ecx] aborts;
void select_text_row_buffer(void)
{
    if (video_mode == 7) {
        cell_offset(mono_text_offset);
        row_selector(mono_text_selector);
    } else {
        cell_offset(color_text_offset);
        row_selector(color_text_selector);
    }
}

extern unsigned char font_8_rows[], font_14_rows[];
extern long glyph_eax(void);
#pragma aux glyph_eax = "" value [eax] modify exact [];
extern long glyph_edx(void);
#pragma aux glyph_edx = "" value [edx] modify exact [];
extern short glyph_bx(void);
#pragma aux glyph_bx = "" value [bx] modify exact [];
extern void glyph_set_eax(long);
#pragma aux glyph_set_eax = "" parm [eax] modify exact [];
extern void glyph_set_edx(long);
#pragma aux glyph_set_edx = "" parm [edx] modify exact [];
extern long *glyph_frame(void);
#pragma aux glyph_frame = "" value [ebp] modify exact [];
/* Select the bitmap font and its height in the text renderer's frame. */
void select_bitmap_glyph(short height);
#pragma aux select_bitmap_glyph parm [ax] modify exact [eax edx] aborts;
void select_bitmap_glyph(short height)
{
    volatile long *frame = glyph_frame();
    if (height < 14) {
        glyph_set_eax((short)glyph_bx());
        glyph_set_edx((long)font_8_rows);
        glyph_set_eax(glyph_eax() << 3);
        glyph_set_edx(glyph_edx() + glyph_eax());
        frame[-8] = 8;
    } else {
        glyph_set_eax((short)glyph_bx());
        glyph_set_eax(glyph_eax() * 14);
        glyph_set_edx((long)font_14_rows);
        glyph_set_edx(glyph_edx() + glyph_eax());
        frame[-8] = 14;
    }
}

extern short pixel_height, text_rows;
extern long glyph_ecx(void);
#pragma aux glyph_ecx = "" value [ecx] modify exact [];
extern void glyph_set_ecx(long);
#pragma aux glyph_set_ecx = "" parm [ecx] modify exact [];
/* Determine the pixel height of one text row. */
void measure_bitmap_text_height(void);
#pragma aux measure_bitmap_text_height modify exact [eax ecx edx] aborts;
void measure_bitmap_text_height(void)
{
    glyph_set_eax((short)pixel_height);
    glyph_set_ecx((short)text_rows);
    glyph_set_ecx(glyph_eax() / glyph_ecx());
}

extern long glyph_edi(void);
#pragma aux glyph_edi = "" value [edi] modify exact [];
extern void glyph_set_edi(long);
#pragma aux glyph_set_edi = "" parm [edi] modify exact [];
/* Prepare the bitmap glyph position in the renderer's frame. */
void prepare_bitmap_glyph_position(void);
#pragma aux prepare_bitmap_glyph_position modify exact [eax ecx edx edi];
void prepare_bitmap_glyph_position(void)
{
    volatile long *frame = glyph_frame();
    frame[-9] = glyph_edx();
    glyph_set_edi(glyph_edi() * glyph_ecx());
    glyph_set_eax(frame[-7]);
    glyph_set_eax(glyph_eax() << 3);
    frame[-4] = glyph_eax();
    glyph_set_eax(glyph_ecx());
    glyph_set_eax(glyph_eax() - frame[-8]);
    frame[-5] = glyph_eax();
    frame[-3] = glyph_edi();
    if ((short)glyph_eax() > 0) {
        glyph_set_eax((short)glyph_eax() / 2);
        glyph_set_edx(glyph_eax());
        glyph_set_eax((short)glyph_edi());
        glyph_set_eax(glyph_eax() + glyph_edx());
        frame[-3] = glyph_eax();
    }
}
