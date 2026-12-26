#include "HUNT.H"

/* Build klabs, as used by the overhead map. See src/build/pragmas.h. */
long klabs(long);
#pragma aux klabs = "test eax,eax" "jns abs_done" "neg eax" "abs_done:" parm nomemory [eax] value [eax] modify exact [eax];

void leave_hunt_droppings(short index)
{
    short sector;
    long difference;
    check_sprite(index, drops_sprite_label);
    check_sprite_pointer(&sprites[index], drops_pointer_label);
    sector = sprites[index].sectnum;
    check_sector(sector, drops_sector_label);
    check_sector_pointer(&sectors[sector], drops_sector_pointer_label);
    difference = sectors[sector].ceilingheinum - sectors[sector].floorheinum;
    difference = klabs(difference);
    if (difference <= 576) {
        switch (sprites[index].picnum) {
            case 5635:
                if (sectors[sector].hitag == 0)
                    leave_deer_droppings(index);
                break;
            case 4945:
                if (sectors[sector].hitag == 0)
                    leave_boar_droppings(index);
                break;
        }
    }
}
