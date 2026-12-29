// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release.
// Adapted from NBlood/Redneck-Rampage-RE enginera/MMULTI.C for Deer.
// Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/enginera/MMULTI.C

#include "MMULTI.H"

/* The player list, send clocks and CRC table are shared with game_bss.c. */
short bakpacketlen[MAXPLAYERS][256], bakpacketptr[MAXPLAYERS][256];
char bakpacketbuf[BAKSIZ];
char errorresendnum[MAXPLAYERS], errorfixnum[MAXPLAYERS], errorgotnum[MAXPLAYERS];
char lastpacket[LAST_PACKET_SIZE];
short lastpacketleng, lastpacketfrom;
unsigned long incnt[MAXPLAYERS], outcntplc[MAXPLAYERS], outcntend[MAXPLAYERS];
union registers regs;
struct gcomtype *gcom;
