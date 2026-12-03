extern void WaitTicks(int ticks);
extern int StepFadeCDaudio(void);
extern int CDplaying(void);

extern short gMusicVolume;
extern short nLastVolumeSet;

void StartfadeCDaudio(void) {
    if (CDplaying()) {
        nLastVolumeSet = gMusicVolume;
    }
}

int fadecdaudio(void) {
    StartfadeCDaudio();
    while ((short)StepFadeCDaudio() != 0) {
        WaitTicks(1);
    }
    return 1;
}
