extern short cursor_visible;

/* Keep extracted display codes in AX and the EGA memory count in BX.
 * These register constraints do not emit instructions. */
extern short display_in_ax(short code);
#pragma aux display_in_ax = "" parm [ax] value [ax] modify exact [];
extern short memory_in_bx(short count);
#pragma aux memory_in_bx = "" parm [bx] value [bx] modify exact [];

extern short text_rows_bios(int service, int address, int screen, int control);
#pragma aux text_rows_bios = "push bp" "int 10h" "pop bp" parm [eax] [edx] [ecx] [ebx] value [ax] modify exact [eax ebx ecx edx];

/* The BIOS mode query returns the column count in AH. Discard the
 * no-clear bit in AL, then extract the mode from the low byte. */
#define current_bios_mode() (display_in_ax(text_rows_bios(0xf00, 0, 0, 0) & ~0x80) & 0xff)

extern unsigned short bios_data_selector;
extern unsigned long bios_data_offset;

extern short graphics_error, text_rows, text_columns;
extern short text_window_top, text_window_bottom, text_window_left, text_window_right;
extern short text_cursor_row, text_cursor_column, text_page_offset, active_text_page;
extern unsigned char graphics_active;
extern short rounded_in_dx(short count);
#pragma aux rounded_in_dx = "" parm [dx] value [dx] modify exact [];
extern short block_count_in_cx(short count);
#pragma aux block_count_in_cx = "" parm [cx] value [cx] modify exact [];
extern short text_page_count, video_memory_kib;

void initialize_text_pages(void)
{
    short characters, padded, blocks, pages;
    unsigned short __far *page_size;
    characters = text_rows * text_columns;
    /* Clear the low nine bits in the original register order. */
    padded = rounded_in_dx(characters & 0xfeff) & 0xff00;
    if (padded < characters)
        padded += 0x200;
    page_size = (unsigned short __far *)((__segment)bios_data_selector :> (unsigned short *)(bios_data_offset + 0x4c));
    *page_size = 2 * padded;
    if (video_memory_kib == 0x40)
        blocks = 0x10;
    else
        blocks = 0x20;
    pages = block_count_in_cx(blocks) / (rounded_in_dx(padded) >> 9);
    if (pages > 8)
        pages = 8;
    text_page_count = pages;
}

/* Keep the detected adapter class in DX through the memory lookup. */
extern short adapter_in_dx(short adapter);
#pragma aux adapter_in_dx = "" parm [dx] value [dx] modify exact [];
extern short pixel_width, pixel_height, bitmap_bits_per_pixel, bitmap_layout_flags;
extern short palette_size, video_mode;
extern short adapter_class, monitor_class, cursor_shape;
extern short adapter_class_table[], monitor_class_table[], video_memory_table[];
extern short _SysMonType(void);
#pragma aux _SysMonType modify exact [eax];
extern short query_ega_memory(int address, int screen, int control, int service);
#pragma aux query_ega_memory = "push bp" "int 10h" "pop bp" parm [edx] [ecx] [ebx] [eax] value [bx] modify exact [eax ebx ecx edx];

extern void reset_text_pages(void);
#pragma aux reset_text_pages "initialize_text_pages_" modify exact [eax];

void read_graphics_mode_state(void)
{
    unsigned char __far *bios_row_count;
    unsigned short __far *bios_columns;
    unsigned short __far *bios_cursor;
    short rows, adapter, display_class;
    pixel_width = 0;
    pixel_height = 0;
    bitmap_bits_per_pixel = 0;
    bitmap_layout_flags = 0;

    bios_row_count = (unsigned char __far *)((__segment)bios_data_selector :> (unsigned char *)(bios_data_offset + 0x84));
    rows = *bios_row_count + 1;
    if (rows == 1)
        rows = 25;
    text_rows = rows;
    bios_columns = (unsigned short __far *)((__segment)bios_data_selector :> (unsigned short *)(bios_data_offset + 0x4a));
    text_columns = *bios_columns;
    palette_size = 0x20;
    video_mode = current_bios_mode();

    adapter = _SysMonType() & 0xff;
    display_class = adapter_in_dx(adapter_class_table[adapter]);
    monitor_class = monitor_class_table[adapter];
    video_memory_kib = video_memory_table[display_class];
    adapter_class = display_class;
    if (video_memory_kib == -1)
        video_memory_kib =
            (memory_in_bx(query_ega_memory(0, 0, 0x10, 0x1200) & 0xff) + 1) << 6;
    if (graphics_active || adapter_class < 4)
        text_page_count = 8;
    else
        reset_text_pages();
    bios_cursor = (unsigned short __far *)((__segment)bios_data_selector :> (unsigned short *)(bios_data_offset + 0x60));
    cursor_shape = *bios_cursor;
}

extern unsigned char graphics_init_pending;
extern short initial_video_mode, initial_text_rows;
extern void initialize_graphics_memory_windows(void);
#pragma aux initialize_graphics_memory_windows modify exact [eax];
extern void read_initial_graphics_state(void);
#pragma aux read_initial_graphics_state "read_graphics_mode_state_" modify exact [eax];

/* Match the register assignment for the text window dimensions and BIOS cursor. */
extern short rows_in_bx(short rows);
#pragma aux rows_in_bx = "" parm [bx] value [bx] modify exact [];
extern unsigned short cursor_in_dx(unsigned short cursor);
#pragma aux cursor_in_dx = "" parm [dx] value [dx] modify exact [];

void initialize_graphics_once(void)
{
    unsigned short cursor;
    volatile unsigned short __far *bios_cursor;
    short mode, rows, bottom;
    if (!graphics_init_pending)
        return;
    graphics_init_pending = 0;
    initialize_graphics_memory_windows();
    read_initial_graphics_state();
    mode = video_mode;
    rows = rows_in_bx(*(volatile short *)&text_rows);
    initial_video_mode = mode;
    initial_text_rows = rows;
    bottom = rows - 1;
    bios_cursor = (volatile unsigned short __far *)((__segment)bios_data_selector :> (volatile unsigned short *)(bios_data_offset + 0x50));
    cursor = cursor_in_dx(*bios_cursor);

    text_window_top = 0;
    text_window_left = 0;
    text_cursor_row = (int)cursor >> 8;
    text_window_bottom = bottom;
    text_cursor_column = cursor & 0xff;
    text_window_right = text_columns - 1;
}

extern void cursor_bios(int service, short shape, int address, int page);
#pragma aux cursor_bios = "push bp" "int 10h" "pop bp" parm [eax] [cx] [edx] [ebx] modify exact [eax ebx ecx edx];

void set_bios_cursor_visible(short visible)
{
    unsigned short shape = cursor_shape;
    if (!visible)
        shape |= 0x2000;
    cursor_bios(0x100, shape, 0, 0);
}

extern void write_bios_cursor_visibility(short visible);
#pragma aux write_bios_cursor_visibility "set_bios_cursor_visible_" modify exact [eax];
extern void toggle_graphics_cursor_line(void);
#pragma aux toggle_graphics_cursor_line modify exact [eax];
extern short bios_cursor_in_bx(short cursor);
#pragma aux bios_cursor_in_bx = "" parm [bx] value [bx] modify exact [];
extern unsigned long offset_in_dx(unsigned long offset);
#pragma aux offset_in_dx = "" parm [edx] value [edx] modify exact [];

void hide_graphics_cursor(void)
{
    if (!cursor_visible)
        return;
    if (!graphics_active) {
        write_bios_cursor_visibility(0);
    } else {
        short __far *bios_cursor;
        short cursor;
        int page, row, column;

        page = active_text_page;
        bios_cursor = (short __far *)((__segment)bios_data_selector :> (short *)(2 * page + offset_in_dx(bios_data_offset) + 0x50));
        cursor = bios_cursor_in_bx(*bios_cursor);
        row = text_cursor_row;
        column = text_cursor_column;
        if (cursor == row * 256 + column)
            toggle_graphics_cursor_line();
    }
    cursor_visible = 0;
}

extern unsigned long mode_buffer_offset, current_buffer_offset;
extern short mode_buffer_selector, mode_buffer_stride, current_buffer_stride;

extern int stride_in_edx(int stride);
#pragma aux stride_in_edx = "" parm [edx] value [edx] modify exact [];

/* Keep the selector reload between the mode buffer offset and page count writes. */
void apply_graphics_mode_state(short width, short height, short colors, short bits,
                               int pages, int stride, unsigned long offset,
                               volatile int selector, int flags)
{
    unsigned long start;
    int count, buffer_stride;
    int active_selector;

    graphics_active = 1;
    read_initial_graphics_state();
    start = offset;
    pixel_width = width;
    pixel_height = height;
    palette_size = colors;
    bitmap_bits_per_pixel = bits;
    count = pages;
    mode_buffer_offset = start;
    active_selector = selector;
    text_page_count = count;
    buffer_stride = stride_in_edx(stride);
    mode_buffer_selector = active_selector;
    mode_buffer_stride = buffer_stride;
    bitmap_layout_flags |= flags;
    start = offset;
    current_buffer_stride = buffer_stride;
    current_buffer_offset = start;
}

extern unsigned short preserve_display;

extern short bios_mode_supported(int mode);
#pragma aux bios_mode_supported modify exact [eax];

/* Check the signed low word and keep the complete request for INT 10h. */
extern int mode_in_ebx(int mode);
#pragma aux mode_in_ebx = parm [ebx] value [ebx] modify exact [];
short set_and_query_bios_mode(int mode)
{
    volatile unsigned char __far *bios_equipment;

    if (bios_mode_supported((short)mode)) {
        bios_equipment = (unsigned char __far *)((__segment)bios_data_selector :> (unsigned char *)(bios_data_offset + 0x10));
        /* Select the display type in bits 4 and 5 of the BIOS equipment byte. */
        *bios_equipment &= 0xcf;
        if ((short)mode == 7 || (short)mode == 0xf)
            *bios_equipment |= 0x30;
        else
            *bios_equipment |= 0x20;
        if (preserve_display)
            mode |= 0x80;
        text_rows_bios(mode_in_ebx(mode), 0, 0, 0);
    }
    return current_bios_mode();
}

extern const unsigned char hercules_crtc_registers[];
extern unsigned long mono_video_offset;
extern unsigned short mono_video_selector;

extern int hercules_crtc_port(int port);
#pragma aux hercules_crtc_port = "" parm [edx] value [edx] modify exact [];
/* Clear the entire 32 KiB monochrome aperture through its selector.
 * The BIOS offsets on either side of the fill share EAX. */
extern void __far *_fmemset(void __far *, int, unsigned);
#pragma intrinsic(_fmemset)
extern unsigned long bios_in_eax(unsigned long);
#pragma aux bios_in_eax = "" parm [eax] value [eax] modify exact [];

extern unsigned outp(unsigned, unsigned);
extern unsigned outpw(unsigned, unsigned);
#pragma intrinsic(outp, outpw)

extern short crtc_index_in_di(short index);
#pragma aux crtc_index_in_di = parm [di] value [di] modify exact [];
extern unsigned char mode_byte(unsigned char value, unsigned port);
#pragma aux mode_byte = parm [al] [edx] value [al] modify exact [];

/* Save the BIOS selector in FS at the column write. The last-row
 * store uses that copy while ES remains available for the cursor. */
extern unsigned char __far *bios_byte_in_es(unsigned long);
#pragma aux bios_byte_in_es = parm [edx] value [es edx] modify exact [es];
extern void save_bios_selector(unsigned char __far *address);
#pragma aux save_bios_selector = parm [fs edx] modify exact [fs];
extern unsigned char __far *hercules_last_row(unsigned char __far *address);
#pragma aux hercules_last_row = "" parm [es edx] value [fs edx] modify exact [];
extern unsigned short __far *bios_cursor(unsigned long);
#pragma aux bios_cursor = parm [eax] value [es eax] modify exact [];
extern unsigned char __far *bios_mode_address(unsigned char __far *);
#pragma aux bios_mode_address = parm [es edx] value [es edx] modify exact [];

void program_hercules_graphics(void)
{
    unsigned long address;
    unsigned short selector;
    __segment bios_segment;
    short index;
    unsigned char __far *equipment;
    unsigned char __far *frame;

    equipment = (unsigned char __far *)((__segment)bios_data_selector :> (unsigned char *)(bios_in_eax(bios_data_offset) + 0x10));
    /* Select the monochrome aperture and blank the display during setup. */
    *equipment |= 0x30;
    outp(0x3bf, 1);
    index = 0;
    outp(0x3b8, mode_byte(2, 0x3b8));

    do {
        int command = index + ((int)hercules_crtc_registers[index] << 8);
        int port = hercules_crtc_port(0x3b4);
        index = crtc_index_in_di(index + 1);
        outpw(port, command);
    } while (index < 12);

    address = mono_video_offset;
    selector = mono_video_selector;
    frame = (unsigned char __far *)((__segment)selector :> (unsigned char *)address);
    _fmemset(frame, 0, 0x8000);
    outp(hercules_crtc_port(0x3b8), 10);

    /* BIOS mode, columns, last row and cursor position. */
    address = bios_in_eax(bios_data_offset);
    bios_segment = (__segment)bios_data_selector;
    *bios_mode_address((unsigned char __far *)(bios_segment :>
                      (unsigned char *)(address + 0x49))) = 0x0b;
    save_bios_selector(bios_byte_in_es(address + 0x4a));
    *bios_byte_in_es(address + 0x4a) = 90;
    *hercules_last_row(bios_byte_in_es(address + 0x84)) = 24;
    *bios_cursor(address + 0x50) = 0;
}
