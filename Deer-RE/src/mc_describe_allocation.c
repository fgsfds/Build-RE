#include "MCFORMAT.H"

char *__pascal mc_describe_allocation(struct mc_allocation *record)
{
    return mc_record_text(record);
}
