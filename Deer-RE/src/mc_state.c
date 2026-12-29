/* Packed MemCheck options, counters and diagnostic state (object 3, 0xb7d0). */
#include "MCSTATE.H"

uint32 mc_checking = 0;
static uint32 brand_signature = 0xfabe05bb;
uint16 mc_brand_id = 0xa801;
char mc_brand_label[44] = "Xatrix Entertainment Inc.";

/* mc_bootstrap_reset copies 52 bytes of options beginning at mc_flags0. */
uint8 mc_flags0 = 0;
uint8 mc_flags1 = 0;
uint8 mc_flags2 = 0;
static uint8 reserved_option = 0;
uint16 mc_tree_pool = 0;
uint16 mc_near_extent = 0;
uint16 mc_far_extent = 0;
uint8 mc_guard_width = 0;
static uint8 reserved_guard = 0;
char mc_tree_directory[36] = "";
uint16 mc_danger_zone = 0;
uint16 mc_scan_frequency = 0;
static uint8 reserved_after_options = 0;
uint8 mc_fill_character = 0xfd;

/* The 84-byte counter reset ends immediately before mc_enabled. */
uint32 mc_total_added = 0;
uint32 mc_total_removed = 0;
uint32 mc_live_bytes = 0;
uint32 mc_peak_bytes = 0;
uint32 mc_operation_count = 0;
uint32 mc_allocation_sequence = 0;
uint32 mc_add_count = 0;
uint32 mc_remove_count = 0;
uint32 mc_leaked_bytes = 0;

const char *mc_initial_file = 0;
uint32 mc_initial_line = 0;
uint8 mc_operation = 0;
const char *mc_file = 0;
uint32 mc_line = 0;
uint8 mc_last_operation = 0;
uint8 mc_suppressed = 0;
uint32 mc_status = 0;
uint32 mc_error_bits_value = 0;
static uint8 reserved_after_errors[4] = {0};
uint32 mc_limit = 0;
struct mc_allocation *mc_active_record = 0;
uint8 mc_callback_depth = 0;
uint8 mc_trace_flags = 0;
uint8 mc_extra_flags = 0;
static uint8 reserved_after_flags[2] = {0};
uint32 mc_last_source = 0;
uint8 mc_enabled = 0;
uint8 mc_depth = 0;
uint8 mc_initialized = 0;
uint8 mc_severity = 0;
uint8 mc_reference_count = 0;
