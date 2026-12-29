#ifndef BUILD_PIXEL_STORE_H
#define BUILD_PIXEL_STORE_H

/* Bind the address and the full color together, then store only AL.
 * These three register constraints emit no instructions. */
extern void bind_pixel(long address, long color);
#pragma aux bind_pixel = "" parm nomemory [edi] [eax] modify exact [];
extern volatile char *pixel_destination(void);
#pragma aux pixel_destination = "" parm nomemory value [edi] modify exact [];
extern char pixel_byte(void);
#pragma aux pixel_byte = "" parm nomemory value [al] modify exact [];

#endif
