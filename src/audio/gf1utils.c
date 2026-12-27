/* Recovered from the Gravis GF1UTILS member of Deer 1.06 AUDIO_WF.LIB. */
#include "gf1abi.h"

extern char *getenv(const char *);
extern long strtol(const char *, char **, int);

static char *ultrasnd = "ULTRASND";
static char *ustr;

int GetUltraCfg(struct load_os *os)
{
    ustr = getenv(ultrasnd);
    if (!ustr)
        return 0;

    os->base = strtol(ustr, &ustr, 16);
    if (*ustr == ',')
        ustr++;
    os->dma1 = strtol(ustr, &ustr, 10);
    if (*ustr == ',')
        ustr++;
    os->dma2 = strtol(ustr, &ustr, 10);
    if (*ustr == ',')
        ustr++;
    os->forced_gf1_irq = strtol(ustr, &ustr, 10);
    if (*ustr == ',')
        ustr++;
    os->midi_irq = strtol(ustr, &ustr, 10);
    if (os->base && os->dma2 && os->dma1 &&
        os->forced_gf1_irq && os->midi_irq)
        return 1;
    return 0;
}
