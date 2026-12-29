/* Complete EPB Ultrasound environment parser, reconstructed from pinned OMF.
 * The caller supplies eight writable bytes. Bytes 0..1 remain untouched.
 * Parsed values deliberately truncate to unsigned 16/8-bit fields; success
 * checks the truncated fields, without adding range or syntax validation.
 * Original ULTRASND text, its relocated pointer and parser cursor stay owned
 * by the native module. A missing variable leaves the output untouched.
 */
#include "gf1abi.h"

typedef char UltraWordWidthCheck[sizeof(unsigned short) == 2 && sizeof(long) == 4 ? 1 : -1];
typedef char UltraConfigWidthCheck[sizeof(struct load_os) == 8 ? 1 : -1];
extern const char *ultrasnd;
extern char *ustr;
extern char *getenv(const char *);
#pragma aux getenv modify exact [eax];
extern long strtol(const char *, char **, int);
#pragma aux strtol modify exact [eax ebx edx];

int GetUltraCfg(struct load_os *config)
{
    ustr = getenv(ultrasnd);
    if (!ustr)
        return 0;
    config->base = (unsigned short)strtol(ustr, &ustr, 16);
    if (*ustr == ',') ++ustr;
    config->dma1 = (unsigned char)strtol(ustr, &ustr, 10);
    if (*ustr == ',') ++ustr;
    config->dma2 = (unsigned char)strtol(ustr, &ustr, 10);
    if (*ustr == ',') ++ustr;
    config->forced_gf1_irq = (unsigned char)strtol(ustr, &ustr, 10);
    if (*ustr == ',') ++ustr;
    config->midi_irq = (unsigned char)strtol(ustr, &ustr, 10);
    return config->base && config->dma2 && config->dma1 &&
           config->forced_gf1_irq && config->midi_irq;
}
