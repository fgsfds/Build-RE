#include "HUNT.H"

short oldest_deer_track(void)
{
    short i, next, age = -1, result = 0;
    for (i = headspritestat[802]; i >= 0; i = next) {
        next = nextspritestat[i];
        if (age < sprites[i].extra) {
            age = sprites[i].extra;
            result = i;
        }
        if (sprites[i].extra > deer_track_limit)
            log_number(deer_oldest_label, sprites[i].extra);
    }
    return result;
}
