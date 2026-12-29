#ifndef LOT7P_ARTIO_H
#define LOT7P_ARTIO_H

/* Archive open uses a caller-cleaned stack. Close and read use the
   register ABI and read leaves the tile index in ECX intact. */
extern int lot7p_open_handle(const char *, unsigned, unsigned);
#pragma aux lot7p_open_handle parm caller [] value [eax] modify exact [eax ebx ecx edx]
extern int lot7p_close_handle(int);
#pragma aux lot7p_close_handle modify exact [eax]
extern int lot7p_read_handle(int, void *, unsigned);
#pragma aux lot7p_read_handle modify exact [eax edx ebx]

#endif
