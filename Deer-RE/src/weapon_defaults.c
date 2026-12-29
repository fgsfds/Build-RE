/* Initial weapon animation state. The rifle has separate open and scoped
 * frame sequences. Each transition names the next index within its sequence. */
#include "WEAPONS.H"

typedef char frame_size_check[sizeof(struct weapon_frame) == 20 ? 1 : -1];

#define BOB_X {0, -1, -2, -3, -4, -3, -2, -1}
#define BOB_Y {0, -1, -2, -2, -1, -2, -2, -1}

int shotgun_state = 0;
int shotgun_loaded = 0;
unsigned shotgun_clock = 0;
int shotgun_ammo = 0;
int shotgun_first = 1;
struct weapon_frame shotgun_frames[15] = {
    {1, 2860, 136, 152, 0},
    {10, 2861, 136, 142, 2},
    {10, 2862, 136, 142, 5},
    {10, 2862, 136, 142, 4},
    {10, 2861, 136, 142, 0},
    {4, 2863, 144, 162, 5},
    {16, 2864, 204, 160, 5},
    {22, 2865, 136, 142, 8},
    {22, 2869, 136, 142, 9},
    {22, 2868, 136, 142, 10},
    {18, 2865, 136, 142, 5},
    {22, 2865, 136, 142, 12},
    {22, 2866, 136, 142, 13},
    {22, 2867, 136, 142, 14},
    {18, 2865, 136, 142, 5},
};
int shotgun_bob_x[8] = BOB_X;
int shotgun_bob_y[8] = BOB_Y;
unsigned shotgun_bob_clock = 0;
int shotgun_bob = 0;

int rifle_state = 0;
int rifle_loaded = 0;
unsigned rifle_clock = 0;
int rifle_ammo = 0;
int rifle_first = 1;
struct weapon_frame rifle_frames[17] = {
    {1, 2816, 135, 152, 0},
    {10, 2822, 135, 132, 2},
    {10, 2817, 135, 132, 5},
    {10, 2817, 135, 132, 4},
    {10, 2822, 135, 132, 0},
    {4, 2818, 144, 130, 5},
    {16, 2819, 144, 130, 5},
    {28, 2817, 135, 132, 8},
    {28, 2823, 135, 132, 9},
    {28, 2824, 135, 132, 10},
    {28, 2823, 135, 132, 11},
    {28, 2817, 135, 132, 5},
    {28, 2817, 135, 132, 13},
    {28, 2820, 135, 132, 14},
    {28, 2821, 135, 132, 15},
    {28, 2823, 135, 132, 16},
    {28, 2817, 135, 132, 5},
};
struct weapon_frame rifle_view_frames[17] = {
    {1, 2830, 135, 152, 0},
    {10, 2831, 135, 132, 2},
    {10, 2832, 135, 132, 5},
    {10, 2832, 135, 132, 4},
    {10, 2831, 135, 132, 0},
    {4, 2833, 146, 136, 5},
    {16, 2834, 146, 136, 5},
    {28, 2832, 135, 132, 8},
    {28, 2837, 135, 132, 9},
    {28, 2838, 135, 132, 10},
    {28, 2837, 135, 132, 11},
    {28, 2832, 135, 132, 5},
    {28, 2832, 135, 132, 13},
    {28, 2836, 135, 132, 14},
    {28, 2835, 135, 132, 15},
    {28, 2837, 135, 132, 16},
    {28, 2832, 135, 132, 5},
};
int rifle_bob_x[8] = BOB_X;
int rifle_bob_y[8] = BOB_Y;
unsigned rifle_bob_clock = 0;
int rifle_bob = 0;

int pistol_state = 0;
int pistol_loaded = 0;
unsigned pistol_clock = 0;
int pistol_ammo = 0;
struct weapon_frame pistol_frames[15] = {
    {1, 3328, 198, 152, 0},
    {4, 3329, 198, 132, 2},
    {4, 3330, 198, 132, 3},
    {4, 3331, 198, 136, 4},
    {4, 3332, 198, 136, 5},
    {4, 3333, 198, 132, 6},
    {4, 3334, 198, 132, 7},
    {4, 3333, 198, 132, 8},
    {4, 3332, 198, 132, 9},
    {4, 3331, 198, 132, 0},
    {12, 3336, 198, 132, 11},
    {12, 3337, 198, 132, 12},
    {12, 3338, 198, 132, 13},
    {12, 3337, 198, 132, 14},
    {12, 3336, 198, 132, 0},
};
int pistol_bob_x[8] = BOB_X;
int pistol_bob_y[8] = BOB_Y;
unsigned pistol_bob_clock = 0;
int pistol_bob = 0;

int bow_state = 0;
int bow_loaded = 0;
unsigned bow_clock = 0;
int bow_ammo = 0;
struct weapon_frame bow_frames[7] = {
    {1, 3454, 216, 158, 0},
    {4, 3452, 216, 162, 1},
    {4, 3453, 216, 158, 3},
    {12, 3455, 216, 158, 0},
    {12, 3456, 216, 132, 5},
    {12, 3457, 216, 132, 6},
    {12, 3458, 216, 132, 1},
};
int bow_bob_x[8] = BOB_X;
int bow_bob_y[8] = BOB_Y;
unsigned bow_bob_clock = 0;
int bow_bob = 0;
