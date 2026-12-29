// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

/* Adapted from gamesrc-ver-recreation/build, MMULTI.C (19960904)
 * and the copy primitive in PRAGMAS.H. See docs/BUILD-SOURCE-REFERENCES.md.
 * Keep the import and API declaration groups before the state. Moving
 * declarations changes Watcom 10.5's order of private BSS symbols.
 *
 * Build, September 1996. The DOS communications driver supplies a
 * shared block and valid player, message and resend window indices.
 * /net is followed by a valid shared address for 1..16 players.
 * Driver packets include the 5-byte framing (7 for a pair). The total
 * fits 2048 bytes and the second payload fits 576. Callers provide a
 * writable receive area disjoint from the driver's packet storage.
 * The generic transfer reads its source rounded up to a whole DWORD.
 * Watcom /4r uses unsigned char and two's-complement 32-bit long. */
#define NULL ((void *)0)
#define min(a,b) ((a) < (b) ? (a) : (b))

extern int _argc;
extern char **_argv;
extern long totalclock;
void longcall(long);
union REGS { unsigned long words[7]; };
int int386(int, union REGS *, union REGS *);
char *strtok(char *, const char *);
int stricmp(const char *, const char *);
long atol(const char *);
void *memcpy(void *, const void *, unsigned);

#include "mmulti.h"

void copybuf(const void *, void *, unsigned long);
#pragma aux copybuf = "rep movsd" parm [esi] [edi] [ecx] modify exact [ecx esi edi];

/* PRAGMAS.H contributes these private words even without a divide
 * or timer call. They are part of the driver's original BSS. */
static long dmval;
static long timeroffs1mhz;

#define MAXPLAYERS 16
#define BAKSIZ 16384

#define updatecrc16(crc,dat) \
    (crc) = ((((crc)<<8)&65535) ^ crctable[((((unsigned short)(crc))>>8)&65535) ^ (dat)])

/* Sequence numbers wrap modulo 2^32. Resends retain signed ordering. */
static unsigned long incnt[MAXPLAYERS], outcntplc[MAXPLAYERS], outcntend[MAXPLAYERS];
static char errorgotnum[MAXPLAYERS];
static char errorfixnum[MAXPLAYERS];
static char errorresendnum[MAXPLAYERS];

long crctable[256];

static char lastpacket[576], inlastpacket = 0;
static short lastpacketfrom, lastpacketleng;

static long timeoutcount = 60, resendagaincount = 4, lastsendtime[MAXPLAYERS];

static short bakpacketptr[MAXPLAYERS][256], bakpacketlen[MAXPLAYERS][256];
static char bakpacketbuf[BAKSIZ];
static long bakpacketplc = 0;

short myconnectindex, numplayers;
short connecthead, connectpoint2[MAXPLAYERS];
char syncstate = 0;

#define MAXPACKETSIZE 2048
typedef struct
{
    short intnum;                // DOS interrupt or callback selector
    short command;               // 1-send, 2-get
    short other;                 // dest for send, set by get (-1 = no packet)
    short numbytes;
    short myconnectindex;
    short numplayers;
    short gametype;              // gametype: 1-serial,2-modem,3-net
    short filler;
    char buffer[MAXPACKETSIZE];
    long longcalladdress;
} gcomtype;
static gcomtype *gcom;

static union REGS regs;

/* The original driver calls the address held in EAX. */
#pragma aux longcall = "call eax" parm [eax];

void callcommit(void)
{
    if (gcom->intnum&0xff00)
        longcall(gcom->longcalladdress);
    else
        int386(gcom->intnum,&regs,&regs);
}

void initmultiplayers(char damultioption, char dacomrateoption, char dapriority)
{
    long i;
    char *parm, delims[4] = {'\\','-','/','\0'};

    initcrc();
    for (i=0;i<MAXPLAYERS;i++)
    {
        incnt[i] = 0L;
        outcntplc[i] = 0L;
        outcntend[i] = 0L;
        bakpacketlen[i][255] = -1;
    }

    for (i=_argc-1;i>0;i--)
        if ((parm = strtok(_argv[i],&delims[0])) != NULL)
            if (!stricmp("net",parm)) break;
    if (i == 0)
    {
        numplayers = 1; myconnectindex = 0;
        connecthead = 0; connectpoint2[0] = -1;
        return;
    }
    gcom = (gcomtype *)atol(_argv[i+1]);

    numplayers = gcom->numplayers;
    myconnectindex = gcom->myconnectindex-1;
    connecthead = 0;
    for (i=0;i<numplayers-1;i++) connectpoint2[i] = i+1;
    connectpoint2[numplayers-1] = -1;

    for (i=0;i<numplayers;i++) lastsendtime[i] = totalclock;
}

void initcrc(void)
{
    long i, j, k, a;

    for (j=0;j<256;j++)      // Calculate CRC table
    {
        k = (j<<8); a = 0;
        for (i=7;i>=0;i--)
        {
            if (((k^a)&0x8000) > 0)
                a = ((a<<1)&65535) ^ 0x1021;   // 0x1021 = genpoly
            else
                a = ((a<<1)&65535);
            k = ((k<<1)&65535);
        }
        crctable[j] = (a&65535);
    }
}

void setpackettimeout(long datimeoutcount, long daresendagaincount)
{
    long i;

    timeoutcount = datimeoutcount;
    resendagaincount = daresendagaincount;
    for (i=0;i<numplayers;i++) lastsendtime[i] = totalclock;
}

int getcrc(char *buffer, short bufleng)
{
    long i, j;

    j = 0;
    for (i=bufleng-1;i>=0;i--) updatecrc16(j,buffer[i]);
    return(j&65535);
}

void uninitmultiplayers(void)
{
}

void sendlogon(void)
{
}

void sendlogoff(void)
{
    long i;
    char tempbuf[2];

    tempbuf[0] = 255;
    tempbuf[1] = myconnectindex;
    for (i=connecthead;i>=0;i=connectpoint2[i])
        if (i != myconnectindex)
            sendpacket(i,tempbuf,2L);
}

int getoutputcirclesize(void)
{
    return(0);
}

void setsocket(short newsocket)
{
}

void sendpacket(long other, char *bufptr, long messleng)
{
    long i, j;

    if (numplayers < 2) return;

    i = 0;
    if (bakpacketlen[other][(outcntend[other]-1)&255] == messleng)
    {
        j = bakpacketptr[other][(outcntend[other]-1)&255];
        for (i=messleng-1;i>=0;i--)
            if (bakpacketbuf[(i+j)&(BAKSIZ-1)] != bufptr[i]) break;
    }
    bakpacketlen[other][outcntend[other]&255] = messleng;

    if (i < 0)   // Point to last packet to save space on bakpacketbuf
        bakpacketptr[other][outcntend[other]&255] = j;
    else
    {
        bakpacketptr[other][outcntend[other]&255] = bakpacketplc;
        for (i=0;i<messleng;i++)
            bakpacketbuf[(bakpacketplc+i)&(BAKSIZ-1)] = bufptr[i];
        bakpacketplc = ((bakpacketplc+messleng)&(BAKSIZ-1));
    }
    outcntend[other]++;

    lastsendtime[other] = totalclock;
    dosendpackets(other);
}

void dosendpackets(long other)
{
    long i, j, k, messleng;
    unsigned short dacrc;

    if (outcntplc[other] == outcntend[other]) return;

    if (outcntplc[other]+1 == outcntend[other])
    {     // Send 1 sub-packet
        k = 0;
        gcom->buffer[k++] = (outcntplc[other]&255);
        gcom->buffer[k++] = (errorgotnum[other]&7)+((errorresendnum[other]&7)<<3);
        gcom->buffer[k++] = (incnt[other]&255);

        j = bakpacketptr[other][outcntplc[other]&255];
        messleng = bakpacketlen[other][outcntplc[other]&255];
        for (i=0;i<messleng;i++)
            gcom->buffer[k++] = bakpacketbuf[(i+j)&(BAKSIZ-1)];
        outcntplc[other]++;
    }
    else
    {     // Send 2 sub-packets
        k = 0;
        gcom->buffer[k++] = (outcntplc[other]&255);
        gcom->buffer[k++] = (errorgotnum[other]&7)+((errorresendnum[other]&7)<<3)+128;
        gcom->buffer[k++] = (incnt[other]&255);

        // First half-packet
        j = bakpacketptr[other][outcntplc[other]&255];
        messleng = bakpacketlen[other][outcntplc[other]&255];
        gcom->buffer[k++] = (char)(messleng&255);
        gcom->buffer[k++] = (char)(messleng>>8);
        for (i=0;i<messleng;i++)
            gcom->buffer[k++] = bakpacketbuf[(i+j)&(BAKSIZ-1)];
        outcntplc[other]++;
        // Second half-packet
        j = bakpacketptr[other][outcntplc[other]&255];
        messleng = bakpacketlen[other][outcntplc[other]&255];
        for (i=0;i<messleng;i++)
            gcom->buffer[k++] = bakpacketbuf[(i+j)&(BAKSIZ-1)];
        outcntplc[other]++;
    }

    dacrc = getcrc(gcom->buffer,k);
    gcom->buffer[k++] = (dacrc&255);
    gcom->buffer[k++] = (dacrc>>8);

    gcom->other = other+1;
    gcom->numbytes = k;

    gcom->command = 1;
    callcommit();
}

short getpacket(short *other, char *bufptr)
{
    long i, messleng;
    unsigned short dacrc;

    if (numplayers < 2) return(0);

    for (i=connecthead;i>=0;i=connectpoint2[i])
        if (i != myconnectindex)
        {
            /* Wrap clock arithmetic before the signed deadline comparison. */
            if (totalclock < lastsendtime[i]) lastsendtime[i] = totalclock;
            if (totalclock > (long)((unsigned long)lastsendtime[i] + timeoutcount))
            {
                errorgotnum[i] = errorfixnum[i]+1;

                if ((outcntplc[i] == outcntend[i]) && ((long)outcntplc[i] > 0))
                {
                    outcntplc[i]--;
                    lastsendtime[i] = totalclock;
                }
                else
                    lastsendtime[i] += (unsigned long)resendagaincount;
                dosendpackets(i);
            }
        }

    if (inlastpacket != 0)
    {
        // Second half of the previous double packet
        inlastpacket = 0;
        *other = lastpacketfrom;
        memcpy(bufptr,lastpacket,lastpacketleng);
        return(lastpacketleng);
    }

    gcom->command = 2;
    callcommit();

    if (gcom->other < 0) return(0);
    *other = gcom->other-1;

    messleng = gcom->numbytes;

    dacrc = ((unsigned short)gcom->buffer[messleng-2]);
    dacrc += (((unsigned short)gcom->buffer[messleng-1])<<8);
    if (dacrc != getcrc(gcom->buffer,messleng-2))        // CRC check
    {
        errorgotnum[*other] = errorfixnum[*other]+1;
        return(0);
    }

    while ((errorfixnum[*other]&7) != ((gcom->buffer[1]>>3)&7))
        errorfixnum[*other]++;

    if ((gcom->buffer[1]&7) != (errorresendnum[*other]&7))
    {
        errorresendnum[*other]++;
        outcntplc[*other] = (outcntend[*other]&0xffffff00)+gcom->buffer[2];
        if ((long)outcntplc[*other] > (long)outcntend[*other])
            outcntplc[*other] -= 256;
    }

    if (gcom->buffer[0] != (incnt[*other]&255))   // CNT check
    {
        if ((long)((incnt[*other]-gcom->buffer[0])&255) > 32)
        {
            errorgotnum[*other] = errorfixnum[*other]+1;
        }
        return(0);
    }

    if ((gcom->buffer[1]&128) == 0)           // Single packet
    {
        messleng = gcom->numbytes-5;

        memcpy(bufptr,&gcom->buffer[3],messleng);

        incnt[*other]++;
        return(messleng);
    }

    // Double packet
    messleng = ((long)gcom->buffer[3]) + (((long)gcom->buffer[4])<<8);
    lastpacketleng = gcom->numbytes-7-messleng;
    inlastpacket = 1; lastpacketfrom = *other;

    memcpy(bufptr,&gcom->buffer[5],messleng);
    memcpy(lastpacket,&gcom->buffer[messleng+5],lastpacketleng);

    incnt[*other] += 2;
    return(messleng);
}

void flushpackets(void)
{
}

void genericmultifunction(long other, char *bufptr, long messleng, long command)
{
    if (numplayers < 2) return;

    gcom->command = command;
    gcom->numbytes = min(messleng,MAXPACKETSIZE);
    copybuf(bufptr,gcom->buffer,(gcom->numbytes+3)>>2);
    gcom->other = other+1;
    callcommit();
}
