/* Recovered from the Gravis GF1ERROR member of Deer 1.06 AUDIO_WF.LIB. */
#include "gf1abi.h"

char *gf1_error_str(int code)
{
    switch (code) {
    case 0: return "Ok";
    case -1: return "No more voices available";
    case 1: return "Base port not found";
    case 2: return "Invalid IRQ - run setgus";
    case 3: return "Invalid DMA - run setgus";
    case 4: return "OS already loaded";
    case 5: return "Can't unload OS.  Not loaded";
    case 6: return "No more memory available on UltraSound card";
    case 7: return "DMA channel busy (conflict?)";
    case 8: return "Too many interrupt handlers";
    case 9: return "No response from DMA channel";
    case 10: return "UltraSound card not found";
    case 11: return "Another program is using the UltraSound card";
    case 12: return "No more DOS multiplex interrupts";
    case 13: return "Timer value must be 1 or 2";
    case 14: return "Invalid or malformed patch";
    case 15: return "Old patch, run update program";
    case 16: return "DOS error";
    case 17: return "File not found";
    default: return "Unknown error";
    }
}
