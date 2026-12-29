#include "MCFORMAT.H"
#include "MCFAR.H"

char *__pascal mc_operation_name(uint8 operation)
{
    uint32 length = _fstrlen(mc_operation_names[operation]);

    if (length >= sizeof(mc_operation_buffer) - 1)
        length = sizeof(mc_operation_buffer) - 1;
    _fmemcpy(mc_operation_buffer, mc_operation_names[operation], length);
    mc_operation_buffer[length] = 0;
    return mc_operation_buffer;
}
