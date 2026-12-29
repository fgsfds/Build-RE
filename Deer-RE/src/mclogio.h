#ifndef MC_LOG_IO_H
#define MC_LOG_IO_H

extern unsigned char mc_flags1, mc_log_initialized;
extern char *mc_log_filename;
extern void *mc_log_stream;

int mc_put_string(const char *, void *);
#pragma aux mc_put_string modify exact [eax edx]
void *mc_open_stream(const char *, const char *);
#pragma aux mc_open_stream modify exact [eax edx]
int mc_close_stream(void *);
#pragma aux mc_close_stream modify exact [eax]
void __pascal mc_log_indent(const char *, void *);
#pragma aux (__pascal) mc_log_indent modify exact [eax edx ebx]
void __pascal mc_log_detail(const char *, void *);
#pragma aux (__pascal) mc_log_detail modify exact [eax edx ebx]
void *__pascal mc_log_open(const char *);
#pragma aux (__pascal) mc_log_open modify exact [eax edx]
int mc_log_close(void);
#pragma aux mc_log_close modify exact [eax]

#endif
