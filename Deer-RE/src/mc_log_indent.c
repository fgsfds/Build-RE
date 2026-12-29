/* Restored from the pinned MemCheck settings/logging instructions; see docs/RDH.md. */
#include "MCLOGIO.H"
#include "MCTEXT.H"

/* The detail entry sets up its own prefix, then jumps to the first
 * put call in the indentation entry with the stream already in EDX. */
extern void *stream_in_edx(void *);
#pragma aux stream_in_edx = parm [edx] value [edx] modify exact [];

void __pascal mc_log_indent(const char *text, void *stream)
{
    mc_put_string(mc_text_indent, stream_in_edx(stream));
    mc_put_string(text, stream_in_edx(stream));
}

void __pascal mc_log_detail(const char *text, void *stream)
{
    mc_put_string(mc_text_detail, stream_in_edx(stream));
    mc_put_string(text, stream_in_edx(stream));
}
