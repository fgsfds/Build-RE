#include "MCFORMAT.H"

char *mc_context(void)
{
    char location[32];

    mc_format_location(location, mc_basename(mc_file), mc_line);
    mc_format_text(mc_context_buffer, mc_s_6d57, mc_operation_name(mc_current_operation()),
                   mc_origin_prefix(), location);
    return mc_context_buffer;
}
