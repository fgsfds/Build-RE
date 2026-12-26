#ifndef RDH_SCOPE_H
#define RDH_SCOPE_H

#include "HUNT.H"

/* The mask tile is column-major. The view into the framebuffer has a row pitch. */
extern unsigned char *tile_data[9216], *framebuffer;
extern int scope_prepared, scope_width, scope_height, scope_offset;
extern int view_width, view_height, bytesperline;
extern const char scope_error[];

void allocate_tile(long, long, long);
#pragma aux allocate_tile modify exact [eax ebx edx]
void copy_tile_piece(long, long, long, long, long, long, long, long);
#pragma aux copy_tile_piece modify exact [eax ebx ecx edx]
void report_error(const char *);
#pragma aux report_error modify exact [eax]
void prepare_hunt_scope(void);
#pragma aux prepare_hunt_scope modify exact [eax]

#endif
