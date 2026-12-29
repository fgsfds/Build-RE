#ifndef LOT7P_GF_SLOTS_H
#define LOT7P_GF_SLOTS_H

/* The allocation pool has 32 entries. Startup leaves the release
   callback in the third dword alone and clears the active mask. */
struct voice_slot {
    unsigned serial;
    unsigned priority;
    unsigned owner;
};
typedef char voice_slot_stride[sizeof(struct voice_slot) == 12 ? 1 : -1];
extern struct voice_slot lot7p_voice_slots[32];

extern volatile unsigned lot7p_active_voices;

#endif
