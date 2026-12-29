/* MemCheck indexes live allocations by address in the runtime handle store. */
#ifndef MC_TREE_H
#define MC_TREE_H

#include "HANDLES.H"

struct mc_allocation;
typedef char tree_key_size_check[sizeof(struct handle_record) == 10 ? 1 : -1];

extern struct handle_store *mc_tree_handle;
extern struct handle_record mc_tree_key;
extern uint32 mc_tree_count_value, mc_tree_record_size;
extern int mc_tree_status_value;
extern uint32 mc_filename_sequence;
extern char *mc_tree_error_strings[];
extern char mc_default_directory[], mc_tree_extension[];
extern char mc_tree_probe_format[], mc_tree_name_format[];

uint32 mark_handle_store(uint16 *);
#pragma aux mark_handle_store modify exact [eax]
uint16 open_handle_store(struct handle_store **, uint32, uint16, uint16, compare_function *, uint16);
#pragma aux open_handle_store modify exact [eax ebx ecx edx]
uint16 close_handle_store(struct handle_store *);
#pragma aux close_handle_store modify exact [eax]
uint16 insert_handle_entry(struct handle_store *, struct handle_record *);
#pragma aux insert_handle_entry modify exact [eax ebx ecx edx]
uint16 update_handle_record(struct handle_store *, struct handle_record *);
#pragma aux update_handle_record modify exact [eax edx]
uint16 step_handle_store(struct handle_store *, struct handle_record *);
#pragma aux step_handle_store modify exact [eax]

char *__pascal mc_make_tree_filename(const char *prefix);
#pragma aux (__pascal) mc_make_tree_filename modify exact [eax ebx ecx edx]
uint32 __pascal mc_tree_open(uint32 size, uint32 mode, const char *prefix, uint16 pool);
#pragma aux (__pascal) mc_tree_open modify exact [eax ebx ecx edx]
void mc_tree_close(void);
#pragma aux mc_tree_close modify exact [eax]
uint32 __pascal mc_tree_insert(uint32 address, struct mc_allocation *record);
#pragma aux (__pascal) mc_tree_insert modify exact [eax ebx ecx edx]
uint32 __pascal mc_tree_delete(uint32 address);
#pragma aux (__pascal) mc_tree_delete modify exact [eax edx]
uint32 __pascal mc_tree_find(uint32 address, struct mc_allocation *record);
#pragma aux (__pascal) mc_tree_find modify exact [eax edx]
uint32 mc_tree_read_current(void);
#pragma aux mc_tree_read_current modify exact [eax edx]
uint32 mc_tree_first(void);
#pragma aux mc_tree_first modify exact [eax edx]
uint32 __pascal mc_tree_step(struct mc_allocation *record);
#pragma aux (__pascal) mc_tree_step modify exact [eax edx]
uint32 mc_tree_disk_rocket(void);
#pragma aux mc_tree_disk_rocket modify exact [eax]
char *__pascal mc_tree_error_text(uint32 error);
#pragma aux (__pascal) mc_tree_error_text modify exact [eax]
uint32 mc_tree_count(void);
#pragma aux mc_tree_count modify exact [eax]
int mc_tree_status(void);
#pragma aux mc_tree_status modify exact [eax]

#endif
