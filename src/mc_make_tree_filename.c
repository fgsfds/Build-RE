/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCTREE.H"

uint32 mc_string_length(const char *);
#pragma aux mc_string_length modify exact [eax ecx edx]
uint32 mc_raw_allocate(uint32);
#pragma aux mc_raw_allocate modify exact [eax]
int __cdecl mc_format_text(char *, const char *, ...);
#pragma aux (__cdecl) mc_format_text modify exact [eax]
int mc_file_access(const char *, uint32);
#pragma aux mc_file_access modify exact [eax edx]

char *__pascal mc_make_tree_filename(const char *prefix)
{
    char *buffer = (char *)mc_raw_allocate(mc_string_length(prefix) + 23);
    do {
        mc_format_text(buffer, mc_tree_probe_format, *prefix ? prefix : mc_default_directory,
                       ++mc_filename_sequence, mc_tree_extension);
    } while (mc_file_access(buffer, 0) == 0);
    mc_format_text(buffer, mc_tree_name_format, *prefix ? prefix : mc_default_directory,
                   mc_filename_sequence);
    return buffer;
}
