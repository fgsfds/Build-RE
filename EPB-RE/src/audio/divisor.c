#include "gf1drv.h"

/* 617400 / active voices (14 through 32), truncated to whole Hz. */
unsigned short gf1_freq_divisor[19] = {
    44100, 41160, 38587, 36317, 34300, 32494, 30870, 29400, 28063, 26843,
    25725, 24696, 23746, 22866, 22050, 21289, 20580, 19916, 19293
};
