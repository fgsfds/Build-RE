#include "HUNT.H"

void age_boar_tracks(void)
{
    short i, next;
    i = headspritestat[804];
    if (i >= 0) {
        do {
            next = nextspritestat[i];
            ++sprites[i].extra;
            i = next;
        } while (i >= 0);
    }
}
