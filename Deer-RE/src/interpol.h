#ifndef DEER_INTERPOL_H
#define DEER_INTERPOL_H

#define MAX_INTERPOLATIONS 2048
extern int interpolation_count, interpolation_fixed_count;
extern long *interpolation_targets[MAX_INTERPOLATIONS];
extern long interpolation_previous[MAX_INTERPOLATIONS];
extern long interpolation_saved[MAX_INTERPOLATIONS];

void set_interpolation(long *);
#pragma aux set_interpolation parm [eax] modify exact [eax]
void stop_interpolation(long *);
#pragma aux stop_interpolation parm [eax] modify exact [eax]

#endif
