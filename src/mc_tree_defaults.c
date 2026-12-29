/* State shared by the MemCheck allocation index and its disk filename generator. */
#include "MCTREE.H"

struct handle_store *mc_tree_handle = 0;
uint32 mc_tree_count_value = 0;
int mc_tree_status_value = 0;
uint32 mc_tree_record_size = 0;
uint32 mc_filename_sequence = 0;
