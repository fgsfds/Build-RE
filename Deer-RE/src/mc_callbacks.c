/* The registered no-op receives the startup, allocation and removal events. */
#include "MCTRACK.H"

mc_record_callback handle_noop;
mc_record_callback *mc_allocation_callback = handle_noop;
uint8 mc_search_heap = 1;
static uint8 align_after_search[3] = {0};
mc_bad_free_callback *mc_bad_free_handler = 0;
