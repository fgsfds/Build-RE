#ifndef LOT7P_MAPIO_H
#define LOT7P_MAPIO_H

extern long lot7p_map_version;
extern short lot7p_wall_count;
extern unsigned char lot7p_sprite_visibility[512], lot7p_wall_visibility[512];

extern void lot7p_reset_sprites(void);
#pragma aux lot7p_reset_sprites modify exact [eax]
extern int lot7p_link_sprite(short, short);
#pragma aux lot7p_link_sprite modify exact [eax edx]

#endif
