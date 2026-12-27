#ifndef LOT7P_FORMATCB_H
#define LOT7P_FORMATCB_H

struct lot7p_output_state;

/* The formatter keeps the callback in ECX across emissions. Both
   destinations consume the state in EAX and the character in EDX. */
typedef void lot7p_emit_fn(struct lot7p_output_state *, int);
typedef lot7p_emit_fn *lot7p_format_callback;
#pragma aux lot7p_emit_fn parm [eax] [edx] modify exact [eax edx]

extern void lot7p_buffer_emit_byte(struct lot7p_output_state *, int);
extern void lot7p_format_emit_byte(struct lot7p_output_state *, int);
extern int lot7p_format_output(void *, const char *, char **, lot7p_format_callback);

#endif
