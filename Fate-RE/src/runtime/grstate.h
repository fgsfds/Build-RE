#ifndef FATE_GRAPHICS_STATE_H
#define FATE_GRAPHICS_STATE_H

/* GRAPH dispatch records contain twenty near pointers. The drawing
 * operations after setup have driver-specific register conventions. */
#pragma pack(push, 1)
typedef void (*GraphicsOp)(void);
typedef struct {
    short (*initialize)(short);
    void (*shutdown)(void);
    void (*begin)(void);
    void (*end)(void);
    void (*setup)(short x, short y, short color);
    GraphicsOp up, left, down, right;
    GraphicsOp replace, xor_pixel, and_pixel, or_pixel;
    GraphicsOp get, zap, fill, copy, read, scan_left, scan_right;
} GraphicsDevice;

typedef struct {
    short width, height, columns, rows, colors;
    short bits, pages, mode, adapter, monitor, memory;
} VideoConfiguration;

typedef struct {
    unsigned long address;
    unsigned short selector, color, mask, bit;
} ScreenPixel;

typedef struct { short row, column; } TextPosition;
extern TextPosition _TextPos;

typedef struct {
    VideoConfiguration video;
    const GraphicsDevice *device;
    short clip_left, clip_right, clip_top, clip_bottom;
    short saved_left, saved_right, saved_top, saved_bottom;
    unsigned short current_selector;
    unsigned long current_offset;
    unsigned short video_selector;
    unsigned long video_offset;
    short page_paragraphs, flags;
} GraphicsConfiguration;
extern GraphicsConfiguration _ConfigBuffer;

typedef struct {
    short x_direction, y_direction, path, width, height, spacing;
    short horizontal, vertical;
} TextSettings;
extern TextSettings _TextSettings;
#pragma pack(pop)

#endif
