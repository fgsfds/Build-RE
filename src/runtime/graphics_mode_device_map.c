#include "gfxmode.h"

/* Every adapter exposes a vector of twenty callback addresses. */
typedef void (*DeviceCallbacks[20])(void);
extern DeviceCallbacks graphics_cga_devices[3];
extern DeviceCallbacks graphics_hercules_device[1];
extern DeviceCallbacks graphics_planar_devices[8];
extern DeviceCallbacks _GrSVGA_100, _GrSVGA_102, _GrSVGA_103, _GrSVGA_104, _GrSVGA_105;

#define DEVICE(table, index) ((const struct graphics_device *)&table[index])

union video_mode_map video_device_table = { {
    { 0x00, DEVICE(graphics_cga_devices, 2) },
    { 0x01, DEVICE(graphics_cga_devices, 2) },
    { 0x02, DEVICE(graphics_cga_devices, 2) },
    { 0x03, DEVICE(graphics_cga_devices, 2) },
    { 0x04, DEVICE(graphics_cga_devices, 0) },
    { 0x05, DEVICE(graphics_cga_devices, 0) },
    { 0x06, DEVICE(graphics_cga_devices, 1) },
    { 0x07, DEVICE(graphics_cga_devices, 2) },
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
