/* Watcom port intrinsics, following Deer-RE 5dfb6e0.
 * See docs/C-RESTORATION-PROGRESS.md for the two register layouts. */
extern unsigned inp(unsigned);
#pragma intrinsic(inp);

int runtime_inp(unsigned port);
#pragma aux runtime_inp "inp_";

int runtime_inp(unsigned port)
{
    return inp(port);
}
