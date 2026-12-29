/* Deer game-side declarations for the Apogee driver setup paths. */
#ifndef DEER_AUDIOCTL_H
#define DEER_AUDIOCTL_H

#include "CFGVARS.H"
#include "MUSIC.H"

extern unsigned char serial_game;
extern short numplayers;

void sound_callback(unsigned long number);
void Error(char *format, ...);

#endif
