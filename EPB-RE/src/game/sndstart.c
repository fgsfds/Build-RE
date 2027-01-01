/* Reconstructed EPB effects and music startup. */
#include "fx_man.h"
#include "music.h"

extern long FXDevice, NumVoices, num_channels, num_bits, mix_rate, fx_volume, reverse_stereo,
    midi_port, music_volume;
extern int music_device;
extern unsigned char mute_network_music;
extern short numplayers;
extern fx_blaster_config fx_blaster;
/* Native DOS entry alias for release_sound. AudioLib passes an unsigned
 * long in EAX and the mixer handler reads that same word as a signed int.
 * This symbol binds to its verified address in each DOS image. */
extern void dos_release_sound(unsigned long);
extern void SoundShutdown(void), uninittimer(void), uninitengine(void), CONTROL_Shutdown(void);
extern void CONFIG_WriteSetup(void), KB_Shutdown(void), uninitgroupfile(void);
extern void trigger_handler(const char *), exit_program(int);
extern int puts(const char *), unlink(const char *);
extern char temporary_file[], audio_error[], stop_error[], music_error[];

/* Audio errors unwind the timer, engine, input, setup and group file
 * before reporting the message and exiting. */
void audio_abort(const char *text)
{
    SoundShutdown();
    uninittimer();
    uninitengine();
    CONTROL_Shutdown();
    CONFIG_WriteSetup();
    KB_Shutdown();
    uninitgroupfile();
    unlink(temporary_file);
    puts(text);
    exit_program(-1);
}

void SoundStartup(void)
{
    int status;
    int voices, bits, channels;
    if (FXDevice == NumSoundCards)
        return;
    if (FXDevice == SoundBlaster || FXDevice == Awe32)
        status = FX_SetupSoundBlaster(fx_blaster, &voices, &bits, &channels);
    else
        status = FX_Ok;
    if (status == FX_Ok) {
        /* Slow multiplayer links restrict effects to four mono voices. */
        if (mute_network_music && numplayers > 1)
            status = FX_Init(FXDevice, NumVoices < 4 ? NumVoices : 4, 1, 8, 8000);
        else
            status = FX_Init(FXDevice, NumVoices, num_channels, num_bits, mix_rate);
        if (status == FX_Ok) {
            FX_SetVolume(fx_volume);
            if (reverse_stereo == 1)
                FX_SetReverseStereo(!FX_GetReverseStereo());
        }
    }
    if (status != FX_Ok)
        audio_abort(audio_error);
    if (FX_SetCallBack(dos_release_sound) != FX_Ok)
        audio_abort(audio_error);
}

void SoundShutdown(void)
{
    if (FXDevice == NumSoundCards)
        return;
    if (FX_Shutdown() != FX_Ok) {
        puts(audio_error);
        trigger_handler(stop_error);
    }
}

void MusicStartup(void)
{
    int voices, bits, channels;
    if (music_device == NumSoundCards)
        return;
    if (mute_network_music && numplayers > 1)
        return;
    /* The music path updates the shared card block and ignores the
     * digital setup result. Only MUSIC_Init decides between the two paths. */
    fx_blaster.Midi = midi_port;
    if (FXDevice == SoundBlaster || FXDevice == Awe32)
        FX_SetupSoundBlaster(fx_blaster, &voices, &bits, &channels);
    if (MUSIC_Init(music_device, midi_port) == 0)
        MUSIC_SetVolume(music_volume);
    else
        audio_abort(music_error);
}
