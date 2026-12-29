#include "HUNT.H"
#include "HUNTABS.H"

void leave_hunt_tracks(short index)
{
    short sector;
    long difference;
    check_sprite(index, tracks_sprite_label);
    check_sprite_pointer(&sprites[index], tracks_pointer_label);
    sector = sprites[index].sectnum;
    trace_sector_index(sector, tracks_sector_label);
    check_sector_pointer(&sectors[sector], tracks_sector_pointer_label);
    difference = sectors[sector].ceilingheinum - sectors[sector].floorheinum;
    difference = klabs(difference);
    if (difference <= 576) {
        switch (sprites[index].picnum) {
            case 5635:
                if (sectors[sector].hitag == 0)
                    leave_deer_track(index);
                break;
            case 4945:
                if (sectors[sector].hitag == 0)
                    leave_boar_track(index);
                break;
        }
    }
}
