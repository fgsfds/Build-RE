/* SPDX-License-Identifier: GPL-2.0-or-later */
#ifndef PS_CONFIG_H
#define PS_CONFIG_H

#include "scriplib.h"

extern char setupfilename[128];
extern char *gamefunctions[39];
extern char *keydefaults[39][3];
extern char *mousedefaults[3], *mouseclickeddefaults[3];
extern char *joystickdefaults[4], *joystickclickeddefaults[4];
extern ScriptNumber FXVolume, MusicVolume, MixRate, MidiPort;
extern ScriptNumber NumVoices, NumChannels, NumBits, ReverseStereo;
extern ScriptNumber MusicDevice, FXDevice, ControllerType;
extern int timert;
#ifndef RELEASE_SEPT
extern int lMouseSens;
#endif

void ShutDown(void);
void SetupGameButtons(void);
void CONFIG_GetSetupFilename(void);
int CONFIG_FunctionNameToNum(const char *func);
const char *CONFIG_FunctionNumToName(int func);
void CONFIG_SetMouseDefaults(void);
void CONFIG_SetJoystickDefaults(void);
void CONFIG_SetDefaultKeys(void);
void CONFIG_SetDefaults(void);
void CONFIG_ReadKeys(void);
void CONFIG_ReadButtons(void);
void CONFIG_ReadSetup(void);
int GetTime(void);
void SetupInput(void);
void LoadConfig(void);

#endif
