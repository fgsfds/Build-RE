/* The first release follows Build status lists. The update visits
 * every slot and consults the two different sound ownership tables. */
typedef struct {
    unsigned char before_tile[14];
    unsigned short tile;
    unsigned char middle[20];
    unsigned short z_velocity;
    unsigned char tail[6];
} Sprite;
typedef char SpriteWidthCheck[sizeof(Sprite) == 44 ? 1 : -1];
typedef Sprite SpriteTable[4096];
extern SpriteTable sprites;
extern void sprite_action_a(int);
#pragma aux sprite_action_a modify exact [eax];

#if GAME_UPDATE

extern int sound_enabled;
extern int find_sound_owner_a(int), find_sound_owner_b(int);
#pragma aux find_sound_owner_a modify exact [eax];
#pragma aux find_sound_owner_b modify exact [eax];
/* Build's deletesprite reads AX. Pass the already sign-extended
 * slot in EAX to avoid a second conversion in the owner-B arm. */
extern int delete_slot(int);
#pragma aux delete_slot "deletesprite_" parm [eax] modify exact [eax];
extern void sprite_action_b(int);
#pragma aux sprite_action_b modify exact [eax];

/* Instruction-free constraints on initialized values. The loop counter
 * in ECX outlives the saved ID in ESI. EDX holds the owner through
 * both action calls. Delay the store until the first argument is ready. */
extern int first_slot(int);
#pragma aux first_slot = parm [ecx] value [ecx] modify exact [];
extern unsigned offset_eax(unsigned);
#pragma aux offset_eax = parm [eax] value [eax] modify exact [];
extern SpriteTable *base_ebx(SpriteTable *);
#pragma aux base_ebx = parm [ebx] value [ebx] modify exact [];
extern int id_esi(int);
#pragma aux id_esi = parm [esi] value [esi] modify exact [];
extern int owner_edx(int);
#pragma aux owner_edx = parm [edx] value [edx] modify exact [];
extern int action_eax(int);
#pragma aux action_eax = parm [eax] value [eax] modify exact [];
extern unsigned short velocity_si(unsigned short);
#pragma aux velocity_si = parm [si] value [si] modify exact [];
extern unsigned short velocity_di(unsigned short);
#pragma aux velocity_di = parm [di] value [di] modify exact [];

void scan_sound_sprites(void)
{
    int slot;
    for (slot = first_slot(0); slot < 4096; ++slot) {
        unsigned offset = offset_eax((unsigned)(short)slot * sizeof(Sprite));
        Sprite *sprite = (Sprite *)((unsigned char *)base_ebx(&sprites) + offset);
        int id, owner, action;
        unsigned short velocity;
        unsigned short tile = sprite->tile;
        id = id_esi(slot);

        switch (tile) {
        case 0x23c: case 0x33c: case 0x93c: case 0xa3c:
        case 0xb3c: case 0xc3c: case 0xd3c:
            owner = owner_edx((short)id);
            if (find_sound_owner_a(owner) < 0 || !sound_enabled) {
                delete_slot((short)id);
                continue;
            }
            velocity = (unsigned short)(velocity_si(sprite->z_velocity) + 2000);
            action = action_eax(owner);
            sprite->z_velocity = velocity;
            sprite_action_a(action);
            sprite_action_b(owner);
            break;

        case 0x23a: case 0x33a: case 0x93a: case 0xa3a:
        case 0xb3a: case 0xc3a: case 0xd3a:
            owner = owner_edx((short)id);
            if (find_sound_owner_b(owner) < 0) {
                delete_slot(owner);
                continue;
            }
            velocity = (unsigned short)(velocity_di(sprite->z_velocity) + 2000);
            action = action_eax(owner);
            sprite->z_velocity = velocity;
            sprite_action_a(action);
            sprite_action_b(owner);
            break;

        default:
            continue;
        }
    }
}

#else

extern short headspritestat[], nextspritestat[];
extern int first_group(int);
#pragma aux first_group = parm [esi] value [esi] modify exact [];
extern int id_ebx(int);
#pragma aux id_ebx = parm [ebx] value [ebx] modify exact [];

void scan_sound_sprites(void)
{
    int group;
    for (group = first_group(0); group < 15; ++group) {
        short id = headspritestat[group];
        short next;
        for (;; id = next) {
            Sprite *sprite;
            int index;
            if (id < 0)
                break;

            /* The action can change list membership. */
            index = id_ebx(id);
            next = nextspritestat[index];
            sprite = &sprites[index];
            switch (sprite->tile) {
            case 0x23c: case 0x33c: case 0x93c: case 0xa3c:
            case 0xb3c: case 0xc3c: case 0xd3c:
            case 0x23a: case 0x33a: case 0x93a: case 0xa3a:
            case 0xb3a: case 0xc3a: case 0xd3a:
                sprite->z_velocity = (unsigned short)(sprite->z_velocity + 1000);
                sprite_action_a(id);
                break;
            }
        }
    }
}

#endif
