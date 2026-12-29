#ifndef DEER_GAME_TIME_H
#define DEER_GAME_TIME_H

#include "TASK_MAN.H"

extern task *timer_handle;
void next_counter(task *);
void start_game_timer(void);
void stop_game_timer(void);

#endif
