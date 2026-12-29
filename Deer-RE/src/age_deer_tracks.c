#include "HUNT.H"

void age_deer_tracks(void)
{
    short i, next;
    i = headspritestat[802];
    if (i >= 0) {
        do {
            next = nextspritestat[i];
            ++sprites[i].extra;
            i = next;
        } while (i >= 0);
    }
}
