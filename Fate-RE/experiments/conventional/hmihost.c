/* Link-only stand-ins for the remaining vector and DPMI bridges.
 * The linked image never runs the hardware routines. */

void allocate_driver_memory(void) {}
void allocate_exchange_block(void) {}
void chain_original_timer(void) {}
void copy_driver_record(void) {}
void copy_far_driver_interface(void) {}
void driver_command_11(void) {}
void free_dpmi_buffer(void) {}
void get_driver_alias(void) {}
void install_timer_vector(void) {}
void lock_memory_region(void) {}
void map_dpmi_buffer(void) {}
void query_dpmi_buffer(void) {}
void query_extender(void) {}
void read_driver_command_table(void) {}
void read_driver_image(void) {}
void release_dos_buffer(void) {}
void release_driver_memory(void) {}
void release_exchange_block(void) {}
void restore_timer_vector(void) {}
void unlock_memory_region(void) {}

int main(void)
{
    return 0;
}
