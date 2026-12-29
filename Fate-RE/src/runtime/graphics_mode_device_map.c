#include "gfxmode.h"

/* Every adapter exposes a vector of twenty callback addresses. */
typedef void (*DeviceCallbacks[20])(void);
extern DeviceCallbacks _GrCGA_4, _GrCGA_6, _TextDevice;
extern DeviceCallbacks graphics_hercules_device[1];
extern DeviceCallbacks graphics_planar_devices[8];
extern DeviceCallbacks _GrSVGA_100, _GrSVGA_102, _GrSVGA_103, _GrSVGA_104, _GrSVGA_105;

#define DEVICE(table, index) ((const struct graphics_device *)&table[index])

union video_mode_map video_device_table = { {
    { 0x00, (const struct graphics_device *)&_TextDevice },
    { 0x01, (const struct graphics_device *)&_TextDevice },
    { 0x02, (const struct graphics_device *)&_TextDevice },
    { 0x03, (const struct graphics_device *)&_TextDevice },
    { 0x04, (const struct graphics_device *)&_GrCGA_4 },
    { 0x05, (const struct graphics_device *)&_GrCGA_4 },
    { 0x06, (const struct graphics_device *)&_GrCGA_6 },
    { 0x07, (const struct graphics_device *)&_TextDevice },
    { 0x0b, DEVICE(graphics_hercules_device, 0) },
    { 0x0d, DEVICE(graphics_planar_devices, 0) },
    { 0x0e, DEVICE(graphics_planar_devices, 1) },
    { 0x0f, DEVICE(graphics_planar_devices, 2) },
    { 0x10, DEVICE(graphics_planar_devices, 3) },
    { 0x11, DEVICE(graphics_planar_devices, 5) },
    { 0x12, DEVICE(graphics_planar_devices, 6) },
    { 0x13, DEVICE(graphics_planar_devices, 7) },
    { 0x100, DEVICE(_GrSVGA_100, 0) },
    { 0x101, DEVICE(_GrSVGA_100, 0) },
    { 0x102, DEVICE(_GrSVGA_102, 0) },
    { 0x103, DEVICE(_GrSVGA_103, 0) },
    { 0x104, DEVICE(_GrSVGA_104, 0) },
    { 0x105, DEVICE(_GrSVGA_105, 0) },
    { -1, 0 }
} };
