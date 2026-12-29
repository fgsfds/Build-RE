#include "animlist.h"

int lot7p_find_animation(int *address)
{
    int index, result;

    result = -1;
    for (index = 0; index < lot7p_animation_count.size; ++index) {
        if (lot7p_animation_pointers[index] == address) {
            result = index;
            break;
        }
    }
    return result;
}

int slot_reg(int);
#pragma aux slot_reg = parm [ebx] value [ebx] modify exact []
int count_reg(int);
#pragma aux count_reg = parm [edx] value [edx] modify exact []
int size_reg(int);
#pragma aux size_reg = parm [eax] value [eax] modify exact []

/* Preserve the count reads while registering a goal. The original
   returns the final list index even when it replaces an earlier entry. */
int lot7p_set_animation(int *address, int goal, int speed)
{
    int count, index, slot;

    count = count_reg(lot7p_animation_count.size);
    if (count >= 511)
        return -1;
    slot = slot_reg(count);
    for (index = 0; index < lot7p_animation_count.live; ++index) {
        if (lot7p_animation_pointers[index] == address) {
            slot = index;
            break;
        }
    }
    lot7p_animation_pointers[slot] = address;
    lot7p_animation_goals[slot] = goal;
    lot7p_animation_speeds[slot] = speed;
    count = size_reg(lot7p_animation_count.size);
    if (slot == count)
        lot7p_animation_count.size = count_reg(count + 1);
    return lot7p_animation_count.size - 1;
}
