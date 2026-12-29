/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCOPT.H"
#include "MCTEXT.H"

char *mc_get_environment(const char *);
#pragma aux mc_get_environment modify exact [eax]
int mc_compare_strings(const char *, const char *);
#pragma aux mc_compare_strings modify exact [eax edx]
char *mc_find_character(const char *, unsigned);
#pragma aux mc_find_character modify exact [eax edx]
void mc_copy_far_text(char __far *, const char __far *);
#pragma aux mc_copy_far_text parm [eax dx] [ebx cx] modify exact [eax ebx ecx edx]

void __cdecl mc_parse_options(void *configuration)
{
    char buffer[100];
    unsigned char *options = configuration;
    char *environment = mc_get_environment(mc_environment);

    if (environment) {
        options[0] |= 1;
        if (mc_compare_strings(environment, mc_text_fast) == 0)
            options[0] |= 2;
        else if (mc_load_options_file(environment, options) != 0 &&
                 (mc_find_character(environment, '.') || mc_find_character(environment, '\\'))) {
            mc_copy_far_text(buffer, mc_msg_options);
            mc_runtime_label(mc_text_options_line, buffer);
        }
    }
}
