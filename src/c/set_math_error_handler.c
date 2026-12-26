#include "matherr.h"

void lot7p_set_math_error_handler(lot7p_error_handler handler)
{
    lot7p_math_handler = handler;
}
