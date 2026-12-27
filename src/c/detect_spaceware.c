#include "spacewar.h"

extern const unsigned char lot7p_spaceware_signature[];

int lot7p_detect_spaceware(int number)
{
    const unsigned char *signature = lot7p_spaceware_signature;
    unsigned char __far *address = lot7p_get_real_mode_vector(number);
    int failed = 0;

    if (!address)
        return 0;
    address += 3;  /* Skip the jump at the vector. */
    while (*signature && !failed) {
        if (*address++ != *signature++)
            failed = 1;
    }
    if (!failed)
        return 1;
    return 0;
}
