/* Initial water animation phase and scope geometry. */
#include "SCOPE.H"

unsigned char water_wave[6] = {0, 1, 2, 3, 2, 1};
long water_phase = 0;
long water_count = 0;
int scope_prepared = 0;
int scope_width = 0;
int scope_height = 0;
int scope_offset = 0;
int view_width = 0;
int view_height = 0;
