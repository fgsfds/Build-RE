// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef EPB_MMULTI_H
#define EPB_MMULTI_H

void callcommit(void);
void initmultiplayers(char damultioption, char dacomrateoption, char dapriority);
void initcrc(void);
void setpackettimeout(long datimeoutcount, long daresendagaincount);
int getcrc(char *buffer, short bufleng);
void uninitmultiplayers(void);
void sendlogon(void);
void sendlogoff(void);
int getoutputcirclesize(void);
void setsocket(short newsocket);
void sendpacket(long other, char *bufptr, long messleng);
void dosendpackets(long other);
short getpacket(short *other, char *bufptr);
void flushpackets(void);
void genericmultifunction(long other, char *bufptr, long messleng, long command);

#endif
