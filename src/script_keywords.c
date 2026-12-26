/*
 * Adapted from NBlood/Redneck-Rampage-RE gamedef1.c, script keyword list.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/gamedef1.c
 */
#include "LEXER.H"

const char *con_keywords[NUMKEYWORDS + 3] = {
    "definelevelname", "actor", "addammo", "ifrnd", "enda", "ifcansee", "ifhitweapon",
    "action", "ifpdistl", "ifpdistg", "else", "strength", "break", "shoot", "palfrom",
    "sound", "fall", "state", "ends", "define", "//", "ifai", "killit", "addweapon", "ai",
    "addphealth", "ifdead", "ifsquished", "sizeto", "{", "}", "spawn", "move",
    "ifwasweapon", "ifaction", "ifactioncount", "resetactioncount", "debris", "pstomp",
    "/*", "cstat", "ifmove", "resetplayer", "ifonwater", "ifinwater", "ifcanshoottarget",
    "ifcount", "resetcount", "addinventory", "ifactornotstayput", "hitradius", "ifp",
    "count", "ifactor", "music", "include", "ifstrength", "definesound", "guts",
    "ifspawnedby", "gamestartup", "wackplayer", "ifgapzl", "ifhitspace", "ifoutside",
    "ifmultiplayer", "operate", "ifinspace", "debug", "endofgame", "ifbulletnear",
    "ifrespawn", "iffloordistl", "ifceilingdistl", "spritepal", "ifpinventory",
    "betaname", "cactor", "ifphealthl", "definequote", "quote", "ifinouterspace",
    "ifnotmoving", "respawnhitag", "tip", "ifspritepal", "feathers", "soundonce",
    "addkills", "stopsound", "ifawayfromwall", "ifcanseetarget", "globalsound",
    "lotsofglass", "ifgotweaponce", "getlastpal", "pkick", "mikesnd", "useractor",
    "sizeat", "addstrength", "cstator", "mail", "paper", "tossweapon", "sleeptime",
    "nullop", "definevolumename", "defineskillname", "ifnosounds", "ifnocover",
    "iffindnewspot", "iftipcow", "isdrunk", "iseat", "destroyit", "leavetrax",
    "strafeleft", "straferight", "ifactorhealthg", "ifactorhealthl", "slapplayer",
    "ifpdrunk", "leavedroppings", "deploybias", "soundtagonce", "soundtag", "ifsoundid",
    "ifsounddist", "ifonmud", "ifcoop", "ifmotofast", "ifpupwind", "smacksprite",
    "ifonmoto", "ifonboat", "fakebubba", "mamatrigger", "mamaspawn", "mamaquake",
    "clipdist", "mamaend", "newpic", "garybanjo", "motoloopsnd", "ifsizedown", "rndmove",

    /* WCC aligns each literal. Pad the last filename to its full slot. */
    "GAME.CON", "USER.CON", "DEFS.CON\0\0\0"
};
