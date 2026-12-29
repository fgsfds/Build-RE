#include "seqctx.h"

/* The pinned Watcom x86 target reads the initialized dword's low short
 * from the same little-endian union storage. */
typedef union {
    int full;
    short low;
} SequenceFrameWord;

typedef struct {
    SequencePosition position;
    SequenceFrameWord spawned;
    SequenceFrameWord sign_y, sign_x;
    SequenceFrameWord sequence;
    volatile SequenceFrameWord debris;
} SequenceFrame;

typedef char CheckSequenceFrameWord[sizeof(SequenceFrameWord) == 4 ? 1 : -1];
typedef char CheckSequenceFrame[sizeof(SequenceFrame) == 32 ? 1 : -1];

/* Empty Watcom register bindings emit no instructions. Keep the spread
 * in CX through the second roll. Reserve EBX for the sprite
 * reload after each scan index has been promoted. */
extern int in_eax(int);
#pragma aux in_eax = "" parm nomemory [eax] value [eax] modify exact [];
extern int in_ecx(int);
#pragma aux in_ecx = "" parm nomemory [ecx] value [ecx] modify exact [];
extern int in_edx(int);
#pragma aux in_edx = "" parm nomemory [edx] value [edx] modify exact [];
extern int y_roll(int, short);
#pragma aux y_roll = "" parm nomemory [eax] [cx] value [eax] modify exact [];
extern int in_ebx(int);
#pragma aux in_ebx = "" parm nomemory [ebx] value [ebx] modify exact [];
extern short in_dx(short);
#pragma aux in_dx = "" parm nomemory [dx] value [dx] modify exact [];
extern short in_ax(short);
#pragma aux in_ax = "" parm nomemory [ax] value [ax] modify exact [];
extern short in_si(short);
#pragma aux in_si = "" parm nomemory [si] value [si] modify exact [];
extern short in_di(short);
#pragma aux in_di = "" parm nomemory [di] value [di] modify exact [];
extern unsigned char in_dl(unsigned char);
#pragma aux in_dl = "" parm nomemory [dl] value [dl] modify exact [];
extern unsigned char in_dh(unsigned char);
#pragma aux in_dh = "" parm nomemory [dh] value [dh] modify exact [];

extern int scan_slot(int);
#pragma aux scan_slot = "" parm nomemory [edx] value [edx] modify exact [ebx];

/* A row contains a four-word header, twelve four-word debris descriptors
 * and eight sounds. The compiler shares each descriptor's byte offset. */
enum { FIRST_DEBRIS = 4, DEBRIS_WORDS = 4, FIRST_SOUND = 52 };
#define PIECE_INFO \
    (*(const struct SequenceDebris *)((const char *)&object_sequence_definitions + offset))
#define PIECE \
    (*(spritetype *)((char *)&sprite + index))
#define FLAGS_LOW(slot) (*(unsigned char *)&(slot).cstat)

/* Both builds compile this complete function. The 386 speed build has
 * a different frame but keeps X at ESP+12 and the signed slot in EBP
 * at the two movement loads. The 486 build supplies everything else. */
#ifdef SEQUENCE_MOVE_LAYOUT
#define start_sequence sequence_move_layout
#endif

void start_sequence(short slot)
{
    short i, type, sector_number, speed, spread, start_tile;
    long count;
    short spawned;
    int number, j, offset, index;
    long raw_slot;
    SequenceFrame frame;

    number = (sprite[slot].lotag & 0xff00) >> 8;
    frame.sequence.full = number;
    if (!(short)number)
        return;

    for (i = 1; i <= *(volatile short *)&active_sequence_count; i++)
        if (slot == active_sequence_sprites[scan_slot(i)])
            return;

    {
        int sound_sequence = in_edx(frame.sequence.low);
        if (object_sequence_definitions[sound_sequence].sounds[0]) {
            short sound = object_sequence_definitions[sound_sequence].sounds[sequence_random() & 7];
            sequence_sound(sound, sprite[slot].x, sprite[slot].y, 2);
        }
    }

    i = in_si(active_sequence_count + 1);
    count = i;
    active_sequence_count = i;
    if (count > 511) {
        format_sequence_error(start_sequence_error_buffer, start_sequence_overflow_text);
        report_sequence_error(start_sequence_error_buffer);
    }
    /* A returning error handler can change the count. */
    active_sequence_sprites[active_sequence_count] = slot;

    start_tile = object_sequence_definitions[frame.sequence.low].start;
    if (start_tile > 0) {
        sprite[slot].picnum = start_tile;
        number = in_edx(start_tile);
        if (number == 807 || number == 803 || number == 827 ||
            number == 910 || number == 771 || number == 866)
            goto special_tile;
        if (!in_edx(sprite[slot].cstat & 128))
            goto debris;
        (*(volatile unsigned char *)&sprite[slot].cstat) &= 127;

        sprite[slot].z =
            sector[sprite[slot].sectnum].floorz;
        goto debris;

special_tile:
        sprite[slot].shade = -64;
        if (in_edx(sprite[slot].owner) == 1) {
            sprite[slot].xrepeat = in_dl(sprite[slot].xrepeat) * 2;
            sprite[slot].yrepeat = in_dl(sprite[slot].yrepeat) * 2;
        }
        if (!in_edx(in_dx(sprite[slot].extra) & 0x2000))
            goto debris;
        FLAGS_LOW(sprite[slot]) = in_dh(FLAGS_LOW(sprite[slot]) & 127);
        sprite[slot].z =
            sector[sprite[slot].sectnum].floorz;
    }

debris:
    for (frame.debris.full = FIRST_DEBRIS;
         (j = in_edx(frame.debris.low)) <= FIRST_SOUND - 1;
         frame.debris.full += DEBRIS_WORDS) {
        type = ((const struct SequenceDebris *)
            ((const char *)&object_sequence_definitions[frame.sequence.low] + j * sizeof(short)))->type;
        if (!type)
            return;
        if (!(sequence_random() & 1))
            frame.sign_x.full = 1;
        else
            frame.sign_x.full = -1;
        if (!(sequence_random() & 1))
            frame.sign_y.full = 1;
        else
            frame.sign_y.full = -1;
        frame.position.x = sprite[slot].x;
        frame.position.y = sprite[slot].y;
        frame.position.z = sprite[slot].z;
        sector_number = sprite[slot].sectnum;
        raw_slot = sequence_spawn(in_si(type), &frame.position, sector_number);
        frame.spawned.full = raw_slot;
        spawned = (short)raw_slot;

        index = in_ebx(frame.sequence.low);
        offset = frame.debris.low * sizeof(short) + index * sizeof(ObjectSequenceDefinition);
        speed = in_di(PIECE_INFO.speed);
        if (!speed) {
            long height;
            if (in_edx(sprite[spawned].cstat & 128)) {
                height = start_sequence_tile_heights[in_edx(sprite[spawned].picnum)]
                       * in_ebx(*(volatile unsigned char *)&sprite[spawned].yrepeat) * 2;
            } else {
                height = 0;
            }
            sprite[frame.spawned.low].z =
                (long)((unsigned long)sector[sector_number].floorz - height);
        } else {
            int sign_x, sign_y, dir_y;
            short vx;

            sign_x = frame.sign_x.low;
            spread = PIECE_INFO.spread;
            frame.position.x = DEBRIS_OFFSET(sequence_random(), sign_x, spread);
            sign_y = frame.sign_y.low;
            frame.position.y = in_ebx((long)((unsigned long)(spread *
                in_eax((y_roll(sequence_random(), spread) & 32767) * sign_y)) << 6));
            frame.position.z = in_ebx(0);
            sequence_move(spawned, frame.position.x, frame.position.y,
                          0, 1024, 1024, 0);

            index = (int)spawned * sizeof(spritetype);
            vx = (short)((sequence_random() & 255) * in_ecx(frame.sign_x.full) * speed);
            dir_y = frame.sign_y.full;
            PIECE.xvel = in_ax(vx);
            PIECE.yvel = (short)(dir_y * (sequence_random() & 255) * speed);
            PIECE.zvel = (short)(speed * ((sequence_random() & 511) * -1));
            if (in_eax(PIECE_INFO.mark) == 1)
                PIECE.extra = in_ax((short)(in_ax(PIECE.extra) | 32768U));
            sequence_append_movement(frame.spawned.low);
        }
    }
}
