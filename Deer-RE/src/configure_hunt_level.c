/* Restored from the original Deer RDH.EXE instructions; see docs/RDH.md. */
#include "SOUNDTBL.H"
#include "WEAPONS.H"

extern const char preload_trace[], preload_sound_error[];
void trace_player_index(short,const char *);
#pragma aux trace_player_index modify exact [eax]
extern unsigned short sound_list0[17],sound_list1[18],sound_list2[18],sound_list3[14];
extern const char log_text[];
char load_sound(unsigned short);
#pragma aux load_sound modify exact [eax]
void print_notice_pair(const char *,int);
#pragma aux print_notice_pair modify exact [eax]
unsigned short number_ax(unsigned short);
#pragma aux number_ax = parm nomemory [ax] value [ax] modify exact [];
unsigned short *list_si(unsigned short *);
#pragma aux list_si = parm nomemory [esi] value [esi] modify exact [];
/* Zero-byte AX/ESI identities retain the original load and pointer update.
 * The sound-99 path deliberately adds sound_sizes[98], matching the original. */
void configure_hunt_level(int which)
{
    unsigned short *list = 0;
    int count, i, total = 0;
    switch (which) {
        case 0:
            count = 17;
            list = sound_list0;
            break;
        case 1:
            count = 18;
            list = sound_list1;
            break;
        case 2:
            count = 18;
            list = sound_list2;
            break;
        case 3:
            count = 14;
            list = sound_list3;
            break;
    }
    if (list)
        for (i = 0; i < count; i++, list = list_si(list) + 1) {
            unsigned short number = number_ax(*list);
            if (number > 500)
                print_notice(preload_sound_error);
            else if (number > 0 && !sounds[number].pointer) {
                load_sound(number);
                total += sound_sizes[number];
            }
        }
    trace_player_index(myconnectindex, preload_trace);
    switch (players[myconnectindex].range_weapon) {
        case 0:
            if (!sounds[1].pointer) {
                load_sound(1);
                total += sound_sizes[1];
            }
            if (!sounds[2].pointer) {
                load_sound(2);
                total += sound_sizes[2];
            }
            break;
        case 1:
        case 2:
            if (!sounds[5].pointer) {
                load_sound(5);
                total += sound_sizes[5];
            }
            if (!sounds[6].pointer) {
                load_sound(6);
                total += sound_sizes[6];
            }
            break;
        case 3:
            if (!sounds[3].pointer) {
                load_sound(3);
                total += sound_sizes[3];
            }
            if (!sounds[4].pointer) {
                load_sound(4);
                total += sound_sizes[4];
            }
            break;
        case 4:
            if (!sounds[7].pointer) {
                load_sound(7);
                total += sound_sizes[7];
            }
            if (!sounds[8].pointer) {
                load_sound(8);
                total += sound_sizes[8];
            }
            break;
    }
    if (!sounds[98].pointer) {
        load_sound(98);
        total += sound_sizes[98];
    }
    if (!sounds[99].pointer) {
        load_sound(99);
        total += sound_sizes[98];
    }
    if (!sounds[100].pointer) {
        load_sound(100);
        total += sound_sizes[100];
    }
    if (!sounds[101].pointer) {
        load_sound(101);
        total += sound_sizes[101];
    }
    print_notice_pair(log_text, total);
}
