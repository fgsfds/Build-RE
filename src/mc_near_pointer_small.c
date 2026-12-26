/* Both pointer checks use the same comparison and Pascal return. */
typedef unsigned char uint8;
typedef unsigned short uint16;
typedef unsigned uint32;

extern uint16 mc_near_extent, mc_far_extent;
uint8 __pascal mc_near_pointer_small(uint32);
#pragma aux (__pascal) mc_near_pointer_small value [al] modify exact [eax]
uint8 __pascal mc_far_pointer_small(uint32);
#pragma aux (__pascal) mc_far_pointer_small value [al] modify exact [eax]

uint8 __pascal mc_near_pointer_small(uint32 pointer)
{
    return mc_near_extent > pointer;
}

uint8 __pascal mc_far_pointer_small(uint32 pointer)
{
    return mc_far_extent > pointer;
}
