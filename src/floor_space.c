#include "WEAPONS.H"

int floor_space(short index);
#pragma aux floor_space parm [eax] value [eax] modify exact [eax]

int floor_space(short index)
{
    if (!(sectors[index].floorstat & 1))
        return 0;
    if (sectors[index].ceilingpal != 0)
        return 0;
    switch (sectors[index].floorpicnum) {
        case 1022:
        case 1026:
            return 1;
    }
    return 0;
}
