/* MACT random streams. See mactrand.c for attribution. */
#ifndef MACT_RAND_H
#define MACT_RAND_H

int GetRandomNumberSeed(void);
void InitializeRandomNumberGenerator(void);
void SetRandomNumberIndex(unsigned long idx);
unsigned long GetRandomNumberIndex(void);
unsigned char GameRandom(void);
unsigned char Random(void);

#endif
