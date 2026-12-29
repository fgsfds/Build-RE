#ifndef MC_OPT_H
#define MC_OPT_H

/* The disk format has a signature followed by the serialized options. */
struct mc_options_block {
    unsigned magic;
    unsigned char options[52];
};

extern char *mc_environment, *mc_msg_options;

int __cdecl mc_read_options_block(const char *, void *, unsigned short);
#pragma aux (__cdecl) mc_read_options_block modify exact [eax ecx edx]
int mc_load_options_file(const char *, void *);
#pragma aux mc_load_options_file modify exact [eax edx]
void __cdecl mc_parse_options(void *);
#pragma aux (__cdecl) mc_parse_options modify exact [eax ecx edx]
void __cdecl mc_runtime_label(const char *, ...);
#pragma aux (__cdecl) mc_runtime_label modify exact [eax]

#endif
