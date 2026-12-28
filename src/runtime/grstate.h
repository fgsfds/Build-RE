#ifndef FATE_GRAPHICS_STATE_H
#define FATE_GRAPHICS_STATE_H

/* Shared fields of the packed DOS GRAPH records.
 * The device calls only need the first four entries of the dispatch table. */
#pragma pack(push, 1)
typedef struct {
    short (*initialize)(short);
    void (*shutdown)(void);
    void (*begin)(void);
    void (*end)(void);
} GraphicsDevice;

extern struct {
    short width, height, columns, rows, colors;
    short bits, pages, mode, adapter, monitor, memory;
    const GraphicsDevice *device;
    short clip_left, clip_right, clip_top, clip_bottom;
    short saved_left, saved_right, saved_top, saved_bottom;
    unsigned char reserved[14];
    unsigned char flags;
} _ConfigBuffer;

extern struct {
    short x_direction, y_direction, path, width, height, spacing;
    short horizontal, vertical;
} _TextSettings;
#pragma pack(pop)

#endif
