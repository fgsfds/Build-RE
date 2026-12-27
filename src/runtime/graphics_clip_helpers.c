extern short clip_left, clip_right, clip_top, clip_bottom;
extern short cursor_enabled;

short set_cursor_enabled(short enable)
{
    short previous = cursor_enabled;
    cursor_enabled = enable;
    return previous;
}

extern void begin_graphics_device(void);
#pragma aux begin_graphics_device modify exact [eax];
extern void end_graphics_device(void);
#pragma aux end_graphics_device modify exact [eax];
/* Keep y in EDX when calling the existing span routine from the row loop. */
#pragma aux draw_span_y_first "_L1Fill_" parm [edx] [eax] [ebx] modify exact [eax edx ebx];
extern void draw_span_y_first(short y, short x, short width);

void fill_graphics_rectangle(short x1, short y1, short x2, short y2)
{
    short width;
    short tmp;
    if (x1 > x2) {
        tmp = x1;
        x1 = x2;
        x2 = tmp;
    }
    if (y1 > y2) {
        tmp = y1;
        y1 = y2;
        y2 = tmp;
    }
    width = x2 - x1 + 1;
    begin_graphics_device();
    for (; y1 <= y2; ++y1)
        draw_span_y_first(y1, x1, width);
    end_graphics_device();
}

extern short drawing_color;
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

/* Preserve the original allocation of the saved drawing action in SI. */
extern short saved_action_in_si(short action);
#pragma aux saved_action_in_si = "" parm [si] value [si] modify exact [];
extern short set_clear_drawing_action(short action);
#pragma aux set_clear_drawing_action "set_drawing_action_" modify exact [eax];
extern unsigned char *get_fill_pattern(unsigned char *pattern);
#pragma aux get_fill_pattern modify exact [eax];
extern void set_fill_pattern(const unsigned char *pattern);
#pragma aux set_fill_pattern modify exact [eax];
extern short get_drawing_color(void);
#pragma aux get_drawing_color modify exact [eax];
extern short set_drawing_color(short color);
#pragma aux set_drawing_color modify exact [eax];
extern void fill_clear_rectangle(short x1, short y1, short x2, short y2);
#pragma aux fill_clear_rectangle "fill_graphics_rectangle_" modify exact [eax edx ebx ecx];

void clear_graphics_region(short x1, short y1, short x2, short y2)
{
    unsigned char fill[8];
    short previous_action, previous_color;

    previous_action = set_clear_drawing_action(3);
    get_fill_pattern(fill);
    set_fill_pattern(0);
    previous_color = get_drawing_color();
    set_drawing_color(0);
    fill_clear_rectangle(x1, y1, x2, y2);
    set_drawing_color(previous_color);
    set_fill_pattern(fill);
    set_clear_drawing_action(saved_action_in_si(previous_action));
}

extern short drawing_action;
extern short get_drawing_action(void);
#pragma aux get_drawing_action modify exact [eax];

short set_drawing_action(short action)
{
    short previous = get_drawing_action();
    switch (action) {
    case 4:
        drawing_action = 1;
        break;
    case 1:
        drawing_action = 2;
        break;
    case 0:
        drawing_action = 3;
        break;
    case 2:
    case 3:
    default:
        drawing_action = 0;
        break;
    }
    return previous;
}

extern unsigned char clipping_enabled;
extern short saved_clip_left, saved_clip_right, saved_clip_top, saved_clip_bottom;
extern short screen_width, screen_height;
extern void recalculate_coordinate_scales(void);
#pragma aux recalculate_coordinate_scales modify exact [eax];

short set_graphics_clipping(unsigned char enabled)
{
    short previous = clipping_enabled;
    short bottom;

    clipping_enabled = enabled;
    if (enabled) {
        clip_left = saved_clip_left;
        clip_right = saved_clip_right;
        clip_top = saved_clip_top;
        bottom = saved_clip_bottom;
    } else {
        clip_right = screen_width - 1;
        bottom = screen_height;
        /* Preserve Watcom's ordering of the edge stores around the decrement. */
        *(volatile short *)&clip_left = 0;
        --bottom;
        *(volatile short *)&clip_top = 0;
    }
    clip_bottom = bottom;
    recalculate_coordinate_scales();
    return previous;
}

extern int cursor_row_in_ebx(int row);
#pragma aux cursor_row_in_ebx = "" parm [ebx] value [ebx] modify exact [];
/* Carry the text-cell span in the original draw registers. */
extern int left_cursor_edge(int column, int width);
#pragma aux left_cursor_edge = "lea edx,[eax+ebx]" parm [eax] [ebx] value [eax] modify exact [eax edx];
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
    x1 = left_cursor_edge((int)text_cursor_column * width, width);
    x2 = cursor_right_edge();
    y = cursor_row_in_ebx((cursor_row_in_ebx(text_cursor_row) + 1) * cursor_height_in_ecx(height));
    --x2;
    --y;
    draw_cursor_scanline(y, x2, (short)x1, y);
    set_drawing_action(action);
    set_drawing_color(color);
}
