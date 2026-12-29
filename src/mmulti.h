// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release.
// Adapted from NBlood/Redneck-Rampage-RE enginera/MMULTI.C for Deer.
// Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/enginera/MMULTI.C

#ifndef DEER_MMULTI_H
#define DEER_MMULTI_H

#include "DPMIREG.H"

#define MAXPLAYERS 16
#define BAKSIZ 16384
#define PACKET_BUFFER_SIZE 2048
#define LAST_PACKET_SIZE 576

/* Deer uses the interrupt driver. Player numbers on the wire start at one. */
struct gcomtype {
    short intnum, command, other, numbytes;
    short myconnectindex, numplayers, gametype, filler;
    char buffer[PACKET_BUFFER_SIZE];
};

typedef char driver_size_check[sizeof(struct gcomtype) == 2064 ? 1 : -1];
typedef char packet_byte_check[(char)255 == 255 ? 1 : -1];
extern struct gcomtype *gcom;
extern union registers regs;
int int386(int, union registers *, union registers *);
#pragma aux int386 modify exact [eax ebx ecx edx]

extern short myconnectindex, numplayers, connecthead, connectpoint2[MAXPLAYERS];
extern long totalclock, timeoutcount, resendagaincount, lastsendtime[MAXPLAYERS];
extern long crctable[256];

/* Sequence numbers wrap at 32 bits. Only the low byte travels in a packet. */
extern unsigned long incnt[MAXPLAYERS], outcntplc[MAXPLAYERS], outcntend[MAXPLAYERS];
extern char errorgotnum[MAXPLAYERS], errorfixnum[MAXPLAYERS], errorresendnum[MAXPLAYERS];
extern short bakpacketptr[MAXPLAYERS][256], bakpacketlen[MAXPLAYERS][256];
extern char bakpacketbuf[BAKSIZ];
extern long bakpacketplc;

extern char lastpacket[LAST_PACKET_SIZE], inlastpacket;
extern short lastpacketfrom, lastpacketleng;
extern char network_option[4], multi_source_name[12];

void init_crc(void);
#pragma aux init_crc modify exact [eax]
int get_crc(char *, short);
#pragma aux get_crc modify exact [eax edx]
void send_packet(long, char *, long);
#pragma aux send_packet modify exact [eax ebx edx]
void do_send_packets(long);
#pragma aux do_send_packets modify exact [eax]

#endif
