/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCDIAG.H"
#include "MCTEXT.H"

extern char mc_selector_buffer[];
uint32 __cdecl mc_selector_limit(uint32);
#pragma aux (__cdecl) mc_selector_limit modify exact [eax ecx edx]
char *mc_copy_text(char *, const char *);
#pragma aux mc_copy_text modify exact [eax edx]
int __cdecl mc_format_text(char *, const char *, ...);
#pragma aux (__cdecl) mc_format_text modify exact [eax]

char *mc_selector_description(uint32 selector)
{
    uint32 limit = mc_selector_limit(selector);

    if (limit == (uint32)-2)
        mc_copy_text(mc_selector_buffer, mc_text_invalid_selector);
    else
        mc_format_text(mc_selector_buffer, mc_text_hex_value, limit);
    return mc_selector_buffer;
}
