// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

/* animateoffs, adapted for the original single tile argument. The
   signed clock shift and remainder also apply after the tick wraps. */
extern long lot7p_tile_flags[4096];
extern long lot7p_animation_tick;

int lot7p_tile_animation_offset(short tile)
{
    long tick, frame, offset;

    offset = 0;
    tick = lot7p_animation_tick >> ((lot7p_tile_flags[tile] >> 24) & 15);
    if ((lot7p_tile_flags[tile] & 63) > 0) {
        switch (lot7p_tile_flags[tile] & 192) {
        case 64:
            frame = tick % ((lot7p_tile_flags[tile] & 63) << 1);
            if (frame < (lot7p_tile_flags[tile] & 63))
                offset = frame;
            else
                offset = ((lot7p_tile_flags[tile] & 63) << 1) - frame;
            break;
        case 128:
            offset = tick % ((lot7p_tile_flags[tile] & 63) + 1);
            break;
        case 192:
            offset = -(tick % ((lot7p_tile_flags[tile] & 63) + 1));
        }
    }
    return offset;
}
