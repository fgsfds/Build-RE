#include "gameaud.h"

extern void Error(const char *, ...);

void shutdown_music(void)
{
    if (NO_MUSIC_DEVICE || SKIP_NETWORK_MUSIC)
        return;
    if (MUSIC_Shutdown() != MUSIC_Ok)
        Error(MUSIC_ErrorString(MUSIC_ErrorCode));
}
