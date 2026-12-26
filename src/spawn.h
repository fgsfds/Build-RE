#ifndef DEER_SPAWN_H
#define DEER_SPAWN_H

struct sprite_record;

int krand(void);
#pragma aux krand modify exact [eax]

short egs(short sect, int x, int y, int z, short pic, signed char shade, signed char xrepeat,
          signed char yrepeat, short ang, short xvel, int zvel, short owner, signed char stat);
#pragma aux egs modify exact [eax ebx ecx edx]

/* Only the money opcode narrows the argument before the call. All three
 * spawning loops use a signed short for the remaining count. */
void spawn_money(struct sprite_record *, short);
#pragma aux spawn_money modify exact [eax edx]
void spawn_mail(struct sprite_record *, long);
#pragma aux spawn_mail modify exact [eax edx]
void spawn_paper(struct sprite_record *, long);
#pragma aux spawn_paper modify exact [eax edx]

#endif
