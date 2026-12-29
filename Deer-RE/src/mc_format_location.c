#include "MCFORMAT.H"
#include "MCTEXT.H"

int __pascal mc_format_location(char *buffer, const char *file, uint32 line)
{
    return mc_format_text(buffer, line ? mc_text_file_line : mc_text_startup, file, line);
}
