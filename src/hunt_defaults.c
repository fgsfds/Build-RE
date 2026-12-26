/* Initialized hunting state before the score tables. */
unsigned random_initialized = 0;
int ambient_sound = 0;
int last_ambient_clock = 0;
int last_step_sprite = -1;

/* configure_hunt_level preloads these sound numbers in order. */
unsigned short sound_list0[17] = {
    9, 10, 11, 12, 25, 35, 36, 37, 41, 60, 61, 62, 63, 64, 80, 81, 82
};
unsigned short sound_list1[18] = {
    13, 14, 15, 16, 25, 26, 27, 28, 32, 33, 34, 40, 43, 65, 66, 67, 68, 69
};
unsigned short sound_list2[18] = {
    17, 18, 19, 20, 25, 26, 27, 28, 29, 30, 31, 40, 42, 70, 71, 72, 73, 74
};
unsigned short sound_list3[14] = {
    21, 22, 23, 24, 25, 26, 27, 28, 40, 75, 76, 77, 78, 79
};

int hunt_key_step = 0;
int hunt_pause = 0;
int hunt_request = 0;
int hunt_request_value = 0;
