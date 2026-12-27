#ifndef TRIGDAT_H
#define TRIGDAT_H

extern int MySinTable[2048];
extern short AngTable[2048];

short GetMyAngle(int x, int y);
short AngleDiff(short a, short b);
short AnglePick(short a, short b);
short AngleDelta(short a, short b, short c);

#endif
