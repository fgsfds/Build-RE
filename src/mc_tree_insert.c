/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "HANDLES.H"

struct mc_allocation;
extern struct handle_record mc_tree_key;
extern struct handle_store *mc_tree_handle;
extern uint32 mc_tree_count_value;
extern int mc_tree_status_value;

uint16 insert_handle_entry(struct handle_store *, struct handle_record *);
#pragma aux insert_handle_entry modify exact [eax ebx ecx edx]
uint32 __pascal mc_tree_insert(uint32 address, struct mc_allocation *record);
#pragma aux (__pascal) mc_tree_insert modify exact [eax ebx ecx edx]

/* The original wrapper preserves ES across insertion and the success counter. */
void save_es(void);
#pragma aux save_es = "push es" modify exact [];
void restore_es(void);
#pragma aux restore_es = "pop es" modify exact [];

uint32 __pascal mc_tree_insert(uint32 address, struct mc_allocation *record)
{
    mc_tree_key.key = address;
    mc_tree_key.value = (uint32)record;
    save_es();
    mc_tree_status_value = (short)insert_handle_entry(mc_tree_handle, &mc_tree_key);
    if (!mc_tree_status_value)
        ++mc_tree_count_value;
    restore_es();
    return mc_tree_status_value;
}
