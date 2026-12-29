/* Board three cycles three floor tiles and scans the key and exit triggers.
 * The activation context stages the solved flag in EDI. Its 474-byte prefix
 * and the ordinary context's 458-byte tail retain every compiled branch. */
#ifdef PUZZLE_ACTIVATION_CONTEXT
#define update_level_sector_puzzle puzzle_activation_context
#endif

#include "bgeom.h"
#include "bsprite.h"
#include "trigger.h"

typedef struct { long x, y, z; } PuzzlePosition;

extern RegisteredTrigger trigger_sprite[TRIGGER_SLOTS];
extern short trigger_count, transition_marker;
extern unsigned char destination_level;
extern long player_x, player_y, last_tile_step, game_clock;
extern long puzzle_solved, key_sprite_consumed;
extern long previous_effect_active, effect_active;
extern PuzzlePosition effect_x;
extern long destination_x, destination_y;

extern long absolute_long(long);
#pragma aux absolute_long parm [eax] value [eax] modify exact [eax];
extern void activate_sector(long);
#pragma aux activate_sector parm [eax] modify exact [eax];
extern void remove_sprite(long);
#pragma aux remove_sprite parm [eax] modify exact [eax];
extern void spawn_level_effect(short, short, short, const PuzzlePosition *, short);
#pragma aux spawn_level_effect parm routine [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx];
extern void update_level_sector_puzzle(void);
#pragma aux update_level_sector_puzzle modify exact [eax];

extern int puzzle_int_eax(int);
#pragma aux puzzle_int_eax = "" parm [eax] value [eax] modify exact [];
extern int puzzle_int_ecx(int);
#pragma aux puzzle_int_ecx = "" parm [ecx] value [ecx] modify exact [];
extern int puzzle_int_edx(int);
#pragma aux puzzle_int_edx = "" parm [edx] value [edx] modify exact [];
extern short puzzle_tile_di(short);
#pragma aux puzzle_tile_di = "" parm nomemory [di] value [di] modify exact [];
extern int puzzle_int_esi(int);
#pragma aux puzzle_int_esi = "" parm [esi] value [esi] modify exact [];
extern int puzzle_enabled_edi(int);
#pragma aux puzzle_enabled_edi = "" parm [edi] value [edi] modify exact [];

void update_level_sector_puzzle(void)
{
    short index, base_tile, tile, wall_end, inner, exit_count;
    short sprite_id;
    unsigned short target;
    int selected;

    if (puzzle_solved == 0) {
        index = 0;
        sector[14].lotag = 0;
        sector[30].lotag = 0;
        sector[15].lotag = 0;
        if (absolute_long((long)((unsigned long)player_x - 0x7e6eUL)) < 0x400 &&
            absolute_long((long)((unsigned long)player_y - 0x6408UL)) < 0x400) {
            index = 107;
            effect_x.x = 0x7e6e;
            effect_x.y = 0x6408;
            base_tile = 0x68e;
        } else if (absolute_long((long)((unsigned long)player_x - 0x93f6UL)) < 0x400 &&
                   absolute_long((long)((unsigned long)player_y - 0x79f7UL)) < 0x400) {
            index = 109;
            effect_x.x = 0x93f6;
            effect_x.y = 0x79f7;
            base_tile = 0x691;
        } else if (absolute_long((long)((unsigned long)player_x - 0x69f8UL)) < 0x400 &&
                   absolute_long((long)((unsigned long)player_y - 0x79eaUL)) < 0x400) {
            index = 108;
            effect_x.x = 0x69f8;
            effect_x.y = 0x79ea;
            base_tile = 0x694;
        } else {
            index = -1;
        }
        if ((long)((unsigned long)game_clock - (unsigned long)last_tile_step) > 0xb4) {
            last_tile_step = game_clock;
            if ((selected = puzzle_int_eax(index)) > -1) {
                int limit;
                tile = puzzle_tile_di(sector[selected].floorpicnum);
                limit = base_tile + 2;
                ++tile;
                sector[selected].floorpicnum = tile;
                if (puzzle_int_esi(tile) > limit)
                    sector[selected].floorpicnum = base_tile;
            }
            if (puzzle_int_eax(sector[107].floorpicnum) == 0x68f &&
                puzzle_int_eax(sector[109].floorpicnum) == 0x693 &&
                puzzle_int_eax(sector[108].floorpicnum) == 0x694) {
#ifdef PUZZLE_ACTIVATION_CONTEXT
                int solved = puzzle_enabled_edi(1);
#else
                int solved = 1;
#endif
                sector[30].lotag = 6;
                puzzle_solved = solved;
                activate_sector(30);
                index = sector[30].wallptr;
                wall_end = (short)(index + sector[30].wallnum);
                sector[30].lotag = 0;
                /* The empty wall walk advances the shared index. */
                for (; index < wall_end; ++index)
                    ;
            }
        }
    }

    if (puzzle_solved == 1 && key_sprite_consumed == 0) {
        for (index = 1; index <= trigger_count; ++index) {
            sprite_id = trigger_sprite[index].sprite;
            target = trigger_sprite[index].target;
            if (puzzle_int_ecx(target) < 0x8000 &&
                puzzle_int_eax((unsigned short)(target - 0x4000U)) == 0x6a &&
                puzzle_int_edx(sprite[sprite_id].picnum) == 0x20f) {
                remove_sprite(sprite_id);
                wall[986].picnum = 0x689;
                sector[14].lotag = 6;
                key_sprite_consumed = 1;
                activate_sector(14);
                sector[14].lotag = 0;
                sector[15].lotag = 6;
                activate_sector(15);
                sector[15].lotag = 0;
            }
        }
    }

    effect_active = 0;
    if (puzzle_solved == 0 && index > -1) {
        effect_active = 1;
        spawn_level_effect(30, 6, 6, &effect_x, -3600);
    }
    if (effect_active != previous_effect_active) {
        if (effect_active == 1) {
            /* Preserve the original nested empty loops in the source. */
            for (index = 0; puzzle_int_eax(index) <= 5; ++index)
                for (inner = 0; puzzle_int_edx(inner) <= 5; ++inner)
                    ;
        }
        previous_effect_active = effect_active;
    }

    exit_count = trigger_count;
    for (index = 1; index <= exit_count; ++index) {
        sprite_id = trigger_sprite[index].sprite;
        target = trigger_sprite[index].target;
        if (puzzle_int_ecx(target) < 0x8000 &&
            puzzle_int_eax((unsigned short)(target - 0x4000U)) == 0x29 &&
            puzzle_int_eax(sprite[sprite_id].picnum) == 0x224) {
            transition_marker = 0x336;
            destination_x = 0x2ee5;
            destination_y = 0x17ff;
            destination_level = 4;
        }
    }
}
