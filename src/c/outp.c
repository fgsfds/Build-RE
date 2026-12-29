/* Watcom port intrinsics, following Deer-RE 5dfb6e0.
 * See docs/C-RESTORATION-PROGRESS.md for the two register layouts. */
extern unsigned outp(unsigned, unsigned);
#pragma intrinsic(outp);

#ifdef RELEASE_EU
#define output_port(p) (p)
#define output_value(v) (v)
#else
extern unsigned output_port(unsigned);
#pragma aux output_port = "" parm nomemory [ebx] value [ebx] modify exact nomemory [];
extern unsigned output_value(unsigned);
#pragma aux output_value = "" parm nomemory [ecx] value [ecx] modify exact nomemory [];
#endif

int runtime_outp(unsigned port, int value);
#pragma aux runtime_outp "outp_";

int runtime_outp(unsigned port, int value)
{
    return outp(output_port(port), output_value(value));
}
