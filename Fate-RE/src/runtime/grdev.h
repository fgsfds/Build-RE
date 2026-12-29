#ifndef FATE_GRAPHICS_DRIVER_H
#define FATE_GRAPHICS_DRIVER_H

#include "grstate.h"

extern ScreenPixel _Screen;

/* The alias preserves the driver's argument order and register scheduling.
 * _GrInit takes width in EAX, height in EDX, colors in EBX and bits in ECX. */
extern void set_graphics_layout(short width, short bits, short colors, short height,
                                int pages, int selector, unsigned long offset,
                                int page_paragraphs, int flags);
#pragma aux set_graphics_layout "_GrInit_" parm routine [eax] [ecx] [ebx] [edx] modify exact [eax edx ebx ecx];
extern short _SetMode(short mode);
#pragma aux _SetMode modify exact [eax];
extern unsigned long _EgaOff;
extern short _EgaSeg;

#endif
