/* Initialized world and network state in original address order. */
short spriteqamount = 64;
int respawnactortime = 768, respawnitemtime = 768;
short weaponsandammosprites[15] = {
    23, 22, 42, 44, 44, 57, 54, 53, 55, 44, 44, 23, 44, 24, 37
};
int rdnkfriction = 0xcc00;
unsigned char freezerhurtowner = 0;
signed char networkmode = -1;
unsigned char movesperpacket = 1, gamequit = 0;
unsigned char play_on_ten = 0;
int numfreezebounces = 3, bufferjitter = 1;

int interpolation_count = 0, interpolation_fixed_count = 0;
int WindTime = 0, WindDir = 0;
short word_119BD8 = 0, word_119BDA = 0, word_119BDC = 0;
short BellTime = 0, word_119BE0 = 0, word_119BE2 = 0;
