/* A test entry for the cache subsystem only. Never linked into the game. */
#include "cache1d.h"

extern int puts(const char *line);

static unsigned char arena[128];
static long block[3];
static unsigned char lock[3];

int main(void) {
    long start = (long)arena;
    initcache(start, sizeof(arena));

    lock[0] = 1;
    allocache(&block[0], 64, &lock[0]);
    allocache(&block[1], 64, &lock[1]);
    if (block[0] != start || block[1] != start + 64) return 1;

    /* Wrap to the first locked block, then replace the unlocked one. */
    allocache(&block[2], 64, &lock[2]);
    if (block[0] != start || block[1] || block[2] != start + 64) return 2;

    uninitcache(0);
    if (block[0] != start || block[2]) return 3;
    uninitcache(1);
    if (block[0]) return 4;
    puts("Cache wrap and locks passed");
    return 0;
}
