/* Reflected CRC-16, polynomial x^16 + x^15 + x^2 + 1.
 * The contribution of each earlier bit takes one more shift. XOR the
 * individual contributions to generate the 256 entries at compile time. */
#define STEP(x) (((x) >> 1) ^ (((x) & 1) ? 0xa001U : 0))
enum {
    bit7 = 0xa001U,
    bit6 = STEP(bit7), bit5 = STEP(bit6), bit4 = STEP(bit5),
    bit3 = STEP(bit4), bit2 = STEP(bit3), bit1 = STEP(bit2), bit0 = STEP(bit1)
};

#define PAIR(x)    (x), (x) ^ bit0
#define FOUR(x)    PAIR(x),   PAIR((x) ^ bit1)
#define EIGHT(x)   FOUR(x),   FOUR((x) ^ bit2)
#define ROW(x)     EIGHT(x),  EIGHT((x) ^ bit3)
#define TWO(x)     ROW(x),    ROW((x) ^ bit4)
#define QUARTER(x) TWO(x),    TWO((x) ^ bit5)
#define HALF(x)    QUARTER(x), QUARTER((x) ^ bit6)

unsigned short crc16tab[256] = { HALF(0), HALF(bit7) };
