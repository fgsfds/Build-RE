#include "MCFORMAT.H"

char *mc_origin_prefix(void)
{
    if (!mc_suppressed)
        return mc_normal_prefix;
    if (mc_depth > 1)
        return mc_nested_prefix;
    return mc_suppressed_prefix;
}
