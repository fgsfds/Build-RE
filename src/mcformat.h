/* MemCheck formats a source location separately from the operation and record. */
#ifndef MC_FORMAT_H
#define MC_FORMAT_H

#include "mcblock.h"

extern char *mc_operation_names[];
extern char mc_operation_buffer[20];
extern uint8 mc_suppressed, mc_depth;
extern uint32 mc_allocation_sequence, mc_line;
extern const char *mc_file;
extern char *mc_normal_prefix, *mc_suppressed_prefix, *mc_nested_prefix;
extern char mc_context_buffer[], mc_s_6d48[], mc_s_6d4f[], mc_s_6d57[], mc_s_6d60[];

char *__pascal mc_basename(const char *);
#pragma aux (__pascal) mc_basename modify exact [eax ebx ecx edx]
uint8 mc_current_operation(void);
#pragma aux mc_current_operation value [al] modify exact [eax]
char *__pascal mc_operation_name(uint8);
#pragma aux (__pascal) mc_operation_name modify exact [eax ebx ecx edx]
char *mc_origin_prefix(void);
#pragma aux mc_origin_prefix modify exact [eax]
int __cdecl mc_format_text(char *, const char *, ...);
int __pascal mc_format_location(char *, const char *, uint32);
#pragma aux (__pascal) mc_format_location modify exact [eax ecx edx]
char *__pascal mc_record_text(struct mc_allocation *);
#pragma aux (__pascal) mc_record_text modify exact [eax ebx ecx edx]
char *mc_context(void);
#pragma aux mc_context modify exact [eax ebx ecx edx]

#endif
