#include "TROPHY.H"

extern const char trophy_index_label[], trophy_pointer_label[];
void show_trophy_score(short, long, long);
#pragma aux show_trophy_score modify exact [eax ebx edx]

void record_trophy_hit(short index, int weapon)
{
    long size, count = 0;
    check_sprite(index, trophy_index_label);
    check_sprite_pointer(&sprites[index], trophy_pointer_label);
    if (level_number > 3 || (sprites[index].cstat & 32768))
        return;
    switch (sprites[index].picnum) {
        case 4945:
        case 5635:
        case 6658:
        case 4260:
            break;
        default:
            hunt_quote(4);
            return;
    }
    if (has_trophy_hit(index))
        return;
    if (!is_trophy_eligible(sprites[index].picnum, weapon))
        return;
    if (hit_count < 20) {
        hits[hit_count].sprite = index;
        hits[hit_count].tile = sprites[index].picnum;
        size = sprites[index].xrepeat * sprites[index].yrepeat;
        switch (sprites[index].picnum) {
            case 5635:
                hits[hit_count].value = size / 40 - 2;
                if (hits[hit_count].value < 2)
                    hits[hit_count].value = 2;
                hits[hit_count].value += 2;
                if (hits[hit_count].value > current_5635)
                    current_5635 = hits[hit_count].value;
                count = ++count_5635;
                break;
            case 4945:
                hits[hit_count].value = size;
                hits[hit_count].value += 125;
                hits[hit_count].value += random_score_fraction(30, 125);
                hits[hit_count].value += random_score_fraction(10, 100);
                if (hits[hit_count].value > 350)
                    hits[hit_count].value = 348;
                if (hits[hit_count].value > current_4945)
                    current_4945 = hits[hit_count].value;
                count = ++count_4945;
                break;
            case 4260:
                hits[hit_count].value = size / 40;
                hits[hit_count].value += random_score_fraction(4, 125);
                hits[hit_count].value -= 3;
                if (hits[hit_count].value < 2)
                    hits[hit_count].value = 2;
                count = ++current_4260;
                break;
            case 6658:
                hits[hit_count].value = size / 16;
                hits[hit_count].value += random_score_fraction(10, 125);
                if (hits[hit_count].value < 8)
                    hits[hit_count].value = 8;
                count = ++current_6658;
                break;
        }
        show_trophy_score(hits[hit_count].tile, hits[hit_count].value, count);
        ++hit_count;
    }
    hunt_quote(8);
}
