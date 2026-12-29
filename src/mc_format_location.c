#include "MCFORMAT.H"

int __pascal mc_format_location(char *buffer, const char *file, uint32 line)
{
    return mc_format_text(buffer, line ? mc_s_6d48 : mc_s_6d4f, file, line);
}
