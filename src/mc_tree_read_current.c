/* The tree backend returns a signed status in AX. Both entries sign-extend it. */
typedef unsigned short uint16;
typedef unsigned uint32;
struct handle_store;
struct tree_key {
    uint32 key, value;
    uint16 flags;
};

extern struct handle_store *mc_tree_handle;
extern struct tree_key mc_tree_key;
extern int mc_tree_status_value;

uint16 update_handle_record(struct handle_store *, struct tree_key *);
#pragma aux update_handle_record modify exact [eax edx]
uint16 lookup_handle_entry(struct handle_store *, struct tree_key *);
#pragma aux lookup_handle_entry modify exact [eax edx]
uint32 mc_tree_read_current(void);
#pragma aux mc_tree_read_current modify exact [eax edx]
uint32 mc_tree_first(void);
#pragma aux mc_tree_first modify exact [eax edx]

uint32 mc_tree_read_current(void)
{
    mc_tree_status_value = (short)update_handle_record(mc_tree_handle, &mc_tree_key);
    return mc_tree_status_value;
}

uint32 mc_tree_first(void)
{
    mc_tree_status_value = (short)lookup_handle_entry(mc_tree_handle, (struct tree_key *)0);
    return mc_tree_status_value;
}
