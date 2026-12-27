#ifndef LOT7P_SPRLIST_H
#define LOT7P_SPRLIST_H

#define MAX_LISTS 1024
#define MAX_SPRITES 4096

/* Early Build sprites have a 40-byte stride. List links live separately. */
struct sprite {
    long x, y, z;
    unsigned char flags;
    signed char shade;
    unsigned char x_repeat, y_repeat;
    short tile;
    short angle, x_velocity, y_velocity, z_velocity, owner;
    short sector, status;
    unsigned long tags;
    unsigned char trailing[4];
};

extern struct sprite lot7p_sprites[MAX_SPRITES];
extern short lot7p_sector_heads[MAX_LISTS + 1];
extern short lot7p_status_heads[MAX_LISTS + 1];
extern short lot7p_next_sector[MAX_SPRITES], lot7p_prev_sector[MAX_SPRITES];
extern short lot7p_next_status[MAX_SPRITES], lot7p_prev_status[MAX_SPRITES];

typedef char lot7p_sprite_size[sizeof(short) == 2 && sizeof(struct sprite) == 40 ? 1 : -1];

#endif
