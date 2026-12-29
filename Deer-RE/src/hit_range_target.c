#include "HUNT.H"

void register_kill_info(short, long, long);
#pragma aux register_kill_info modify exact [eax ebx edx]
void arrow_notice(long);
#pragma aux arrow_notice modify exact [eax]
void add_range_score(unsigned);
#pragma aux add_range_score modify exact [eax]
void set_hunt_score(unsigned);
#pragma aux set_hunt_score modify exact [eax]
extern const char target_hit_sprite_label[], target_hit_player_label[],
    target_hit_sector_label[], target_hit_sector_error[];

long target_abs(short);
#pragma aux target_abs = "cwde" "test eax,eax" "jns abs_done" "neg eax" "abs_done:" \
    parm nomemory [ax] value [eax] modify exact [eax];

void hit_range_target(short index)
{
    unsigned score;
    check_sprite(index, target_hit_sprite_label);
    check_player(myconnectindex, target_hit_player_label);
    if (range_state != 0)
        return;

    if (sprites[index].picnum == 1076) {
        ++range_hits;
        add_range_score(1);
        set_hunt_score(range_hits);
        return;
    }
    if (sprites[index].statnum != 808)
        return;
    /* Keep the two one-point cases separate for Watcom. */
    switch (sprites[index].picnum) {
        case 7110:
            score = 1;
            break;
        case 7111:
            score = 1;
            break;
        case 7112:
            score = 4;
            break;
        default:
            return;
    }
    register_kill_info(sprites[index].picnum, 0, 0);
    score += target_abs(sprites[index].xvel) / 32;
    trace_sector_index(sprites[index].sectnum, target_hit_sector_label);
    switch (sectors[sprites[index].sectnum].hitag) {
        case 2004:
            ++score;
            break;
        case 2005:
            score += 2;
            break;
        case 2006:
            score += 4;
            break;
        case 2007:
            score += 8;
            break;
        case 2008:
            score += 16;
            break;
        default:
            print_notice(target_hit_sector_error);
            break;
    }
    /* Weapon 3 replaces the accumulated score. */
    switch (players[myconnectindex].range_weapon) {
        case 0:
            ++score;
            break;
        case 1:
            score += 2;
            break;
        case 3:
            score = 2;
            break;
        case 4:
            score += 3;
            break;
    }
    sprites[index].cstat |= 0x8000;
    sprites[index].cstat &= ~0x100;
    player_sound(87, players[myconnectindex].i);
    randomize_hunt_target(index);
    sprites[index].extra = 1;
    if (score > 18)
        arrow_notice(512);
    range_hits += score;
    add_range_score(score);
    set_hunt_score(range_hits);
}
