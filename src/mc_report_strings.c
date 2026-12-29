/* Keep the text and its writable slots in MemCheck report order. */
/* The exception walker recognizes this selector once, then clears it. */
unsigned short mc_fault_cs = 0;
static unsigned short reserved = 0;

static char allocation_role_text[] = "argument";
static char source_role_text[] = "source";
static char destination_role_text[] = "destination";
static char after_guard_text[] = "overwritten";
static char before_guard_text[] = "underwritten";
static char normal_prefix_text[] = "after";
static char suppressed_prefix_text[] = "at";
static char far_name_text[] = "far";
static char near_name_text[] = "near";
static char nested_prefix_text[] = "within";
static char buffer_role_text[] = "buffer";

static char msg_active_text[] = "MemCheck V%x.%x Active (License: %s)";
static char msg_brand_text[] = "Please run MCBRAND.EXE to initialize MemCheck!";
static char msg_guard_text[] = "%s: %s %s before call...";
static char msg_guard_detail_text[] = "  %s is %s";
static char msg_bounds_text[] = "%s,len=%lu: overwrites destination...";
static char msg_bounds_detail_text[] = "  destination is %s";
static char msg_allocation_text[] = "No %s for %s";
static char msg_null_pointer_text[] = "%s: NULL %s";
static char msg_invalid_free_text[] = "%s: invalid pointer 0x%p";
static char msg_nomemory_text[] = "%s, size=%lu, #%lu: out of memory";
static char reserved_21_text[] = "";
static char msg_null_text[] = "%s: %s NULL ptr assignment BEFORE call";
static char msg_before_alloc_text[] = "%s: must be called before any allocations";
static char reserved_24_text[] = "";
static char msg_stack_text[] = "%s,len=%lu: invalid stack %s...";
static char msg_stack_detail_text[] = "  %s pointer 0x%p is %u bytes below stack top";
static char msg_frame_text[] = "%s,len=%lu: overwrites stack frame";
static char msg_overlap_text[] = "%s,len=%lu: source overlaps dest...";
static char msg_overlap_detail_text[] = "  %s dest is 0x%p, source is 0x%p";
static char msg_internal_text[] = "%s: internal msg \"%s\"";
static char msg_limit_text[] = "%s,len=%lu: overwrites dest, size=%u";
static char msg_disk_warning_text[] =
    "Warning: DiskRocket options set, but DROCKET.LIB not linked!";
static char msg_tree_text[] = "%s: internal msg \"%s\" (err=%d)";
static char msg_directory_text[] = "Couldn't open files in specified DiskRocket directory!";
static char msg_pointer_text[] = "%s: invalid %s ptr 0x%p (GPF)";
static char msg_free_new_text[] = "%s: free of ptr 0x%p allocated with new";
static char msg_options_text[] = "MemCheck warning: configuration file not found!";
static char msg_invalid_file_text[] = "%s: invalid FILE ptr 0x%p";
static char msg_open_text[] = "%s: fopen failed";
static char msg_code_text[] = "%s: destination ptr 0x%p points to CODE";
static char msg_heap_text[] = "%s: invalid %s heap ptr 0x%p";
static char msg_leak1_text[] =
    "  >>> MemCheck Tip: use erf_find_leaks() to track down leaking";
static char msg_leak2_text[] =
    "  >>> buffers reported 'after' a file & line location.  See the";
static char msg_leak3_text[] =
    "  >>> MemCheck Troubleshooting Appendix or Knowledge Base for details.";

char *mc_allocation_role = allocation_role_text;
char *mc_source_role = source_role_text;
char *mc_destination_role = destination_role_text;
char *mc_after_guard = after_guard_text;
char *mc_before_guard = before_guard_text;
char *mc_normal_prefix = normal_prefix_text;
char *mc_suppressed_prefix = suppressed_prefix_text;
char *mc_far_name = far_name_text;
char *mc_near_name = near_name_text;
char *mc_nested_prefix = nested_prefix_text;
char *mc_buffer_role = buffer_role_text;

char *mc_msg_active = msg_active_text;
char *mc_msg_brand = msg_brand_text;
char *mc_msg_guard = msg_guard_text;
char *mc_msg_guard_detail = msg_guard_detail_text;
char *mc_msg_bounds = msg_bounds_text;
char *mc_msg_bounds_detail = msg_bounds_detail_text;
char *mc_msg_allocation = msg_allocation_text;
char *mc_msg_null_pointer = msg_null_pointer_text;
char *mc_msg_invalid_free = msg_invalid_free_text;
char *mc_msg_nomemory = msg_nomemory_text;
static char *reserved_21 = reserved_21_text;
char *mc_msg_null = msg_null_text;
static char *mc_msg_before_alloc = msg_before_alloc_text;
static char *reserved_24 = reserved_24_text;
char *mc_msg_stack = msg_stack_text;
char *mc_msg_stack_detail = msg_stack_detail_text;
char *mc_msg_frame = msg_frame_text;
char *mc_msg_overlap = msg_overlap_text;
char *mc_msg_overlap_detail = msg_overlap_detail_text;
static char *mc_msg_internal = msg_internal_text;
char *mc_msg_limit = msg_limit_text;
char *mc_msg_disk_warning = msg_disk_warning_text;
char *mc_msg_tree = msg_tree_text;
char *mc_msg_directory = msg_directory_text;
char *mc_msg_pointer = msg_pointer_text;
static char *mc_msg_free_new = msg_free_new_text;
char *mc_msg_options = msg_options_text;
static char *mc_msg_invalid_file = msg_invalid_file_text;
static char *mc_msg_open = msg_open_text;
static char *mc_msg_code = msg_code_text;
static char *mc_msg_heap = msg_heap_text;
char *mc_msg_leak1 = msg_leak1_text;
char *mc_msg_leak2 = msg_leak2_text;
char *mc_msg_leak3 = msg_leak3_text;

static unsigned char reserved_end[5] = {0};
