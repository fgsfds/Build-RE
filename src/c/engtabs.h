#ifndef LOT7P_ENGINE_TABLES_H
#define LOT7P_ENGINE_TABLES_H

/* The angle table holds signed angles in a full turn of 2048 units.
   The root table retains ten fractional bits. */
extern short lot7p_radar_angle[320];
extern unsigned lot7p_sqrt_table[2048];
extern unsigned char lot7p_setup[6];
extern int lot7p_iterative_sqrt(int);

#endif
