extern short cursor_visible;
extern unsigned char graphics_active;
extern void set_bios_cursor_visible(short visible);
#pragma aux set_bios_cursor_visible modify exact [eax];
extern void toggle_graphics_cursor_line(void);
#pragma aux toggle_graphics_cursor_line modify exact [eax];

void show_graphics_cursor(void)
{
    if (cursor_visible)
        return;
    if (!graphics_active)
        set_bios_cursor_visible(1);
    else
        toggle_graphics_cursor_line();
    cursor_visible = 1;
}

extern short set_drawing_action(short action);
extern int cursor_row_in_ebx(int row);
#pragma aux cursor_row_in_ebx = "" parm [ebx] value [ebx] modify exact [];
/* Carry the text-cell span in the original draw registers. */
extern int bind_cursor_edges(int left, int right);
#pragma aux bind_cursor_edges = "" parm [eax] [edx] value [eax] modify exact [];
extern int left_in_eax(int);
#pragma aux left_in_eax = "" parm [eax] value [eax] modify exact [];
extern int cell_width_in_ebx(int);
#pragma aux cell_width_in_ebx = "" parm [ebx] value [ebx] modify exact [];
extern int cursor_right_edge(void);
#pragma aux cursor_right_edge = value [edx] modify exact [];
extern int cursor_height_in_ecx(int height);
#pragma aux cursor_height_in_ecx = "" parm [ecx] value [ecx] modify exact [];
extern void draw_cursor_scanline(int y2, int x2, int x1, int y1);
#pragma aux draw_cursor_scanline "_L1SLine_" parm [ecx] [ebx] [eax] [edx] modify exact [eax edx ebx ecx];
extern short drawing_color, palette_size;
extern short pixel_width, pixel_height, text_columns, text_rows;
extern short text_cursor_column, text_cursor_row;
#pragma aux set_drawing_action modify exact [eax];
extern short set_drawing_color(short color);
#pragma aux set_drawing_color modify exact [eax];

extern short action_in_si(short action);
#pragma aux action_in_si = "" parm [si] value [si] modify exact [];
extern short cell_width_in_cx(short width);
#pragma aux cell_width_in_cx = "" parm [cx] value [cx] modify exact [];
extern short cell_height_in_di(short height);
#pragma aux cell_height_in_di = "" parm [di] value [di] modify exact [];
extern short zero_cursor_color_high(short color);
#pragma aux zero_cursor_color_high = "" parm [ax] value [ax] modify exact [];
void toggle_graphics_cursor_line(void)
{
    short action, width, height;
    short color;
    int x1;
    short x2, y;

    action = action_in_si(set_drawing_action(4));
    color = drawing_color;
    {
        union { short word; unsigned char byte[2]; } color_mask;
        color_mask.word = palette_size - 1;
        color_mask.byte[0] &= 0x0f;
        color_mask.byte[1] = 0;
        drawing_color = zero_cursor_color_high(color_mask.word);
    }
    width = cell_width_in_cx(pixel_width / text_columns);
    height = cell_height_in_di(pixel_height / text_rows);
    {
        int cell_width = cell_width_in_ebx(width);
        x1 = left_in_eax((int)text_cursor_column * cell_width);
        x1 = bind_cursor_edges(x1, x1 + cell_width);
        x2 = cursor_right_edge();
    }
    y = cursor_row_in_ebx((cursor_row_in_ebx(text_cursor_row) + 1) * cursor_height_in_ecx(height));
    --x2;
    --y;
    draw_cursor_scanline(y, x2, (short)x1, y);
    set_drawing_action(action);
    set_drawing_color(color);
}
