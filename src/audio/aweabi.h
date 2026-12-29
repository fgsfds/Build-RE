/* Sound Blaster AWE32 declarations for the Apogee driver in EPB.
 * The vendor library owns the work areas and the packet tail. The
 * entry points use Pascal stack arguments and upper-case OMF names.
 * This interface is independent of the vendor SDK header.
 */
#ifndef EPB_AWE_ABI_H
#define EPB_AWE_ABI_H

typedef unsigned short WORD;
typedef unsigned long DWORD;
typedef long LONG;
enum { MAXBANKS = 64, FALSE = 0, TRUE = 1 };

#pragma pack(1)
typedef struct {
    WORD bank_no;
    WORD total_banks;
    LONG *banksizes;
    unsigned char private_fields[34];
} SOUND_PACKET;
typedef char AWE_PacketSize[sizeof(SOUND_PACKET) == 42 ? 1 : -1];
#pragma pack()

extern WORD awe32NumG;
extern unsigned char awe32SPad1Obj[], awe32SPad2Obj[], awe32SPad3Obj[];
extern unsigned char awe32SPad4Obj[], awe32SPad5Obj[], awe32SPad6Obj[], awe32SPad7Obj[];
extern struct {
    unsigned char *SPad1, *SPad2, *SPad3, *SPad4, *SPad5, *SPad6, *SPad7;
} awe32SoundPad;

void __pascal awe32NoteOn(WORD, WORD, WORD);
void __pascal awe32NoteOff(WORD, WORD, WORD);
void __pascal awe32PolyKeyPressure(WORD, WORD, WORD);
void __pascal awe32ChannelPressure(WORD, WORD);
void __pascal awe32Controller(WORD, WORD, WORD);
void __pascal awe32ProgramChange(WORD, WORD);
void __pascal awe32PitchBend(WORD, WORD, WORD);
WORD __pascal awe32Detect(WORD);
WORD __pascal awe32InitHardware(void);
WORD __pascal awe32InitMIDI(void);
void __pascal awe32InitNRPN(void);
void __pascal awe32Terminate(void);
void __pascal awe32TotalPatchRam(SOUND_PACKET *);
void __pascal awe32DefineBankSizes(SOUND_PACKET *);

/* Both the entry points and the returned code ranges are locked. */
void *__midieng_code(void);
void *__midieng_ecode(void);
void *__nrpn_code(void);
void *__nrpn_ecode(void);
#pragma aux __midieng_code "_*"
#pragma aux __midieng_ecode "_*"
#pragma aux __nrpn_code "_*"
#pragma aux __nrpn_ecode "_*"
extern unsigned char __midivar_data, __midivar_edata;
extern unsigned char __nrpnvar_data, __nrpnvar_edata;
extern unsigned char __embed_data, __embed_edata;
#endif
