/* The final three entries of the GF1 startup table are consecutive.
   Each is an ordinary near callback with priority zero. The dispatcher
   sets bit 1 of the first byte as it visits the records. */
extern int lot7p_voice_support_35cbc(void);
extern int lot7p_gf1_voice_init(void);
extern int lot7p_gf1_timer_init(void);

#pragma pack(1)
struct gf1_startup {
    unsigned char flags, priority;
    int (*initialize)(void);
};
#pragma pack()

typedef char gf1_startup_size[sizeof(struct gf1_startup) == 6 ? 1 : -1];

struct gf1_startup lot7p_gf1_startup_tail[] = {
    {0, 0, lot7p_voice_support_35cbc},
    {0, 0, lot7p_gf1_voice_init},
    {0, 0, lot7p_gf1_timer_init}
};
