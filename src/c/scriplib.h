/* Adapted for PowerSlave from the MACT token and script routines in
 * Deer-RE. See docs/C-RESTORATION-PROGRESS.md for source history. */
//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment

This file is NOT part of Duke Nukem 3D version 1.5 - Atomic Edition
However, it is either an older version of a file that is, or is
some test code written during the development of Duke Nukem 3D.
This file is provided purely for educational interest.

Duke Nukem 3D is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms
*/

#ifndef MACT_SCRIPLIB_H
#define MACT_SCRIPLIB_H

typedef struct ScriptEntry_t {
    char *name;
    char *value;
    struct ScriptEntry_t *nextentry;
    struct ScriptEntry_t *preventry;
} ScriptEntry_t;

typedef struct ScriptSection_t {
    char *name;
    ScriptEntry_t *entries;
    struct ScriptSection_t *nextsection;
    struct ScriptSection_t *prevsection;
} ScriptSection_t;

/* Both scan formats write four bytes under Watcom C386. */
typedef union {
    long decimal;
    unsigned hexadecimal;
} ScriptNumber;

extern char token[128];

void ResetScript(void);
void FreeScriptSection(ScriptSection_t *section);
void FreeScript(void);
void InitScript(void);
ScriptSection_t *SectionExists(char *sectionname);
void AddScriptSection(char *sectionname);
ScriptEntry_t *EntryExists(ScriptSection_t *section, char *entryname);
void AddScriptEntry(char *entryname, char *entryvalue);

int SkipToEOL(char **p);
void CheckParseOverflow(void);
void SkipWhiteSpace(int crossline);
void UnGetToken(void);
void GetToken(int crossline, int whole_line);
void DecodeToken(void);
int TokenAvailable(int crossline);

int NumberOfScriptSections(void);
char *ScriptSection(int which);
int NumberOfScriptEntries(char *sectionname);
char *ScriptEntry(char *sectionname, int which);

void LoadScript(char *filename, int tokens_only);
char *ReadScriptRaw(char *sectionname, char *entryname);
void ReadScriptString(char *sectionname, char *entryname, char *dest);
void ReadScriptDoubleString(char *sectionname, char *entryname, char *dest1, char *dest2);
int ReadScriptNumber(char *sectionname, char *entryname, ScriptNumber *number);

void OpenSaveScript(char *filename);
void CloseSaveScript(void);
void SafeWriteString(int handle, const char *str);
void WriteScriptComment(const char *comment);
void WriteScriptMultiComment(const char *fmt, ...);
void WriteScriptEOL(void);
void WriteScriptSectionHeader(char *name);
void WriteScript(char *str);
void WriteScriptRaw(char *entryname, char *entryvalue);
void WriteScriptString(char *entryname, char *string);
void WriteScriptDoubleString(char *entryname, char *string1, char *string2);
void WriteScriptNumber(char *entryname, long number, int hex, int blank);

void GetSpecificToken(const char *tok);
void GetInteger(int *val, int crossline);
void GetDouble(double *val, int crossline);
int CountLinesInFile(void);

#endif
