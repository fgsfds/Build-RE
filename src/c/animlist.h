#ifndef LOT7P_ANIMLIST_H
#define LOT7P_ANIMLIST_H

/* A four-byte counter. The registration loop reloads it on each test,
   while the lookup loop takes a snapshot before the first comparison. */
union animation_count { int size; volatile int live; };
extern union animation_count lot7p_animation_count;
extern int *lot7p_animation_pointers[512];
extern int lot7p_animation_goals[512];
extern int lot7p_animation_speeds[512];

#endif
