// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release.
// Adapted from NBlood/Redneck-Rampage-RE enginera/MMULTI.C for Deer.
// Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/enginera/MMULTI.C

#include "MMULTI.H"

extern int _argc;
extern char **_argv;
char *strtok(char *, const char *);
#pragma aux strtok modify exact [eax edx]
int stricmp(const char *, const char *);
#pragma aux stricmp modify exact [eax edx]
long atol(const char *);
#pragma aux atol modify exact [eax]

void init_multiplayers(char multioption, char comrate, char priority)
{
    long i;
    char *parm;
    char delims[] = "\\-/";

    init_crc();
    for (i = 0; i < MAXPLAYERS; i++) {
        incnt[i] = 0;
        outcntplc[i] = 0;
        outcntend[i] = 0;
        bakpacketlen[i][255] = -1;
    }

    /* The driver supplies its address immediately after the last /net option. */
    for (i = _argc - 1; i > 0; i--)
        if ((parm = strtok(_argv[i], delims)) != 0)
            if (!stricmp(network_option, parm))
                break;

    if (i == 0) {
        numplayers = 1;
        myconnectindex = 0;
        connecthead = 0;
        connectpoint2[0] = -1;
        return;
    }

    gcom = (struct gcomtype *)atol(_argv[i + 1]);
    numplayers = gcom->numplayers;
    myconnectindex = gcom->myconnectindex - 1;
    connecthead = 0;
    for (i = 0; i < numplayers - 1; i++)
        connectpoint2[i] = i + 1;
    connectpoint2[numplayers - 1] = -1;
    for (i = 0; i < numplayers; i++)
        lastsendtime[i] = totalclock;
}
