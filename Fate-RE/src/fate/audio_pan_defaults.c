/* The input words have odd offsets in the original DATA group. */
#pragma pack(1)
typedef struct { unsigned short value; } PackedUnsignedWord;
#pragma pack()
volatile PackedUnsignedWord weapon_charge = {256};
unsigned short input_defaults[2] = {0, 1};
long close_hit_last_tick = -1;
short close_hit_frame = 0;
unsigned char adjust_view_held = 0;
short mouse_history_index = 0;
short primary_button_latch = 0;
short secondary_button_latch = 0;
short button_alternate = 0;
unsigned char input_alignment[3] = {0};

/* The pan sweep includes the original intermediate values at indices 10 and 18. */
#define PAN(step) ((step) * 4096UL)
unsigned long audio_pan_table[36] = {
    PAN(8), PAN(7), PAN(6), PAN(5), PAN(4), PAN(3), PAN(2), PAN(1), PAN(0),
    PAN(1), 8432, PAN(2), PAN(3), PAN(4), PAN(5), PAN(6), PAN(7), PAN(8),
    28912, PAN(8), PAN(9), PAN(10), PAN(11), PAN(12), PAN(13), PAN(14), PAN(15),
    65535, PAN(15), PAN(14), PAN(13), PAN(12), PAN(11), PAN(10), PAN(9), PAN(8)
};
#undef PAN

int audio_driver = -1;
unsigned long audio_flag_a = 1;
unsigned long audio_flag_b = 1;
long audio_level_a = 12;
long audio_level_b = 12;
long audio_reserved[2] = {0, 0};
long sample_bytes_read = 0;
