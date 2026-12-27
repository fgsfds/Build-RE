#include "spacewar.h"

extern const char lot7p_driver_data_error[], lot7p_driver_init_error[];
extern int lot7p_print_formatted(const char *, ...);
#pragma aux lot7p_print_formatted parm caller [] modify exact [eax]

int lot7p_initialize_spaceware(void)
{
    /* Keep the original read before incrementing the vector number. */
    volatile int i;
    int found = 0;

    for (i = 0; !found && i < 256; i++) {
        if (lot7p_detect_spaceware(i)) {
            lot7p_driver_interrupt = i;
            found = 1;
        }
    }
    if (found) {
        if (!lot7p_allocate_driver_buffer()) {
            lot7p_print_formatted(lot7p_driver_data_error);
            return 0;
        }
        if (!lot7p_call_real_mode_driver(0, 0)) {
            lot7p_print_formatted(lot7p_driver_init_error);
            return 0;
        }
        return 1;
    }
    return 0;
}
