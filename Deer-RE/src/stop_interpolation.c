#include "INTERPOL.H"

/* These register constraints emit no instructions. Keep count in ECX
 * at the final store, after scanning backwards through the dynamic entries. */
long *pointer_in_eax(long *);
#pragma aux pointer_in_eax = parm nomemory [eax] value [eax] modify exact [];
int bound_in_edx(int);
#pragma aux bound_in_edx = parm nomemory [edx] value [edx] modify exact [];
int count_in_ecx(int);
#pragma aux count_in_ecx = parm nomemory [ecx] value [ecx] modify exact [];

void stop_interpolation(long *target)
{
    int count = interpolation_count;
    long *needle = pointer_in_eax(target);
    int i = count - 1;
    int lower;
    if (i >= bound_in_edx(interpolation_fixed_count)) {
        lower = interpolation_fixed_count;
        do {
            if (interpolation_targets[i] == needle) {
                interpolation_previous[i] = interpolation_previous[count - 1];
                interpolation_saved[i] = interpolation_saved[count - 1];
                --count;
                interpolation_targets[i] = interpolation_targets[count];
            }
            --i;
        } while (i >= lower);
    }
    interpolation_count = count_in_ecx(count);
}
