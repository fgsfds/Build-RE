extern unsigned random_initialized;
extern short numplayers;

unsigned long config_clock(void);
#pragma aux config_clock modify exact [eax]
void srand(unsigned);
#pragma aux srand modify exact [eax]
int krand(void);
#pragma aux krand modify exact [eax]
int rand(void);
#pragma aux rand modify exact [eax]

int select_random(void);
#pragma aux select_random modify exact [eax]

int select_random(void)
{
    /* Seed the DOS runtime once. Multiplayer uses Build's synchronized seed. */
    if (!random_initialized && numplayers < 2) {
        srand(config_clock());
        random_initialized = 1;
    }
    if (numplayers > 1)
        return krand();
    return rand();
}
