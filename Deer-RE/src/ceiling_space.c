#include "WEAPONS.H"

int ceiling_space(short index);
#pragma aux ceiling_space parm [eax] value [eax] modify exact [eax]

int ceiling_space(short index)
{
    if (!(sectors[index].ceilingstat & 1))
        return 0;
    if (sectors[index].ceilingpal != 0)
        return 0;
    switch (sectors[index].ceilingpicnum) {
        case 1022:
        case 1026:
            return 1;
    }
    return 0;
}
