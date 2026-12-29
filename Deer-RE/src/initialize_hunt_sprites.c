/* Restored from the original Deer RDH.EXE instructions; see docs/RDH.md. */
#include "HUNT.H"
#include "WALL.H"

extern short numwalls;
extern int tile_memory[9216];
extern const char section_label[], level_label[], floating_sprite_label[], x_label[], y_label[],
    z_label[], sector_label[], sector_count_label[], wall_count_label[], sprite_count_label[],
    tile_memory_label[], cached_tiles_label[];

void print_notice_pair(const char *, int);
#pragma aux print_notice_pair modify exact [eax edx];
/* This loop passes the full sprite index in EAX. Build reads AX. */
long deletesprite(int);
#pragma aux deletesprite modify exact [eax];
int is_blocking_sprite(short);
#pragma aux is_blocking_sprite modify exact [eax];
void limit_sprite_count(short, unsigned);
#pragma aux limit_sprite_count modify exact [eax edx];
char random_percent_byte(int, int);
#pragma aux random_percent_byte modify exact [eax edx];
int change_sprite_stat(short, short);
#pragma aux change_sprite_stat modify exact [eax edx];
int select_random(void);
#pragma aux select_random modify exact [eax];
void configure_hunt_level(int);
#pragma aux configure_hunt_level modify exact [eax];

int hunt_abs(int);
#pragma aux hunt_abs = "test eax,eax" "jns abs_done" "neg eax" "abs_done:" parm nomemory [eax] value [eax] modify exact [eax];
int tile_scale7(int, int);
#pragma aux tile_scale7 = "imul edx" "shrd eax,edx,7" parm nomemory [eax] [edx] value [eax] modify exact [eax edx];

void initialize_hunt_mirrors(void);
#pragma aux initialize_hunt_mirrors modify exact [eax];
void reset_trophy_scores(void);
#pragma aux reset_trophy_scores modify exact [eax];
void initialize_rifle(void);
#pragma aux initialize_rifle modify exact [eax];
void initialize_pistol(void);
#pragma aux initialize_pistol modify exact [eax];
void initialize_shotgun(void);
#pragma aux initialize_shotgun modify exact [eax];
void initialize_bow(void);
#pragma aux initialize_bow modify exact [eax];
void initialize_hunt_tracks(void);
#pragma aux initialize_hunt_tracks modify exact [eax];
void reset_hunt_status(void);
#pragma aux reset_hunt_status modify exact [eax];
void initialize_water_sprites(void);
#pragma aux initialize_water_sprites modify exact [eax];
void reset_hunt_map(void);
#pragma aux reset_hunt_map modify exact [eax];
void initialize_range_targets(void);
#pragma aux initialize_range_targets modify exact [eax];
void reset_hunt_decoys(void);
#pragma aux reset_hunt_decoys modify exact [eax];
void clear_sneaking(void);
#pragma aux clear_sneaking modify exact [eax];
void initialize_hunt_feedback(int);
#pragma aux initialize_hunt_feedback modify exact [eax];

/* These constraints keep the register lifetimes of the inlined sprite
 * checks and fixed-point size calculations. They emit no instructions. */
int in_edx(int);
#pragma aux in_edx = parm nomemory [edx] value [edx] modify exact [];
short width_dx(short);
#pragma aux width_dx = parm nomemory [dx] value [dx] modify exact [];
short width_ax(short);
#pragma aux width_ax = parm nomemory [ax] value [ax] modify exact [];
short zero_dx(short);
#pragma aux zero_dx = parm nomemory [dx] value [dx] modify exact [];
unsigned char repeat_al(unsigned char);
#pragma aux repeat_al = parm nomemory [al] value [al] modify exact [];
int in_eax(int);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact [];
short pic_ax(short);
#pragma aux pic_ax = parm nomemory [ax] value [ax] modify exact [];
short cstat_dx(short);
#pragma aux cstat_dx = parm nomemory [dx] value [dx] modify exact [edx];
int sum_dx(int);
#pragma aux sum_dx = parm nomemory [edx] value [edx] modify exact [];
int loaded_cx(int);
#pragma aux loaded_cx = parm nomemory [ecx] value [ecx] modify exact [];
int area_si(int);
#pragma aux area_si = parm nomemory [esi] value [esi] modify exact [];
int tile_pic_ax(int);
#pragma aux tile_pic_ax = parm nomemory [eax] value [eax] modify exact [];
unsigned char repeat_dl(unsigned char);
#pragma aux repeat_dl = parm nomemory [dl] value [dl] modify exact [];

void initialize_hunt_sprites(void)
{
    int i, count = 0, nonanimal, prop, total, loaded;
    short sect, sprite_index, pic;
    volatile unsigned char repeat;
    int width;

    print_notice(section_label);
    print_notice_pair(level_label, level_number);
    initialize_hunt_mirrors();
    reset_trophy_scores();

    for (i = 0; i < 4096; i++) {
        {
            short flags = zero_dx(0);
            unsigned char pal = 0;
            sprites[i].cstat = flags;
            sprites[i].pal = pal;
            sect = sprites[i].sectnum;
            sprites[i].statnum = flags;
        }
        sprite_index = (short)i;
        if (sprite_index < 0 || sprite_index >= 4096)
            nonanimal = 0;
        else
            switch ((unsigned short)sprites[sprite_index].picnum) {
                case 4945:
                case 5635:
                case 6658:
                case 1076:
                case 4260:
                    nonanimal = 0;
                    break;
                default:
                    nonanimal = 1;
            }
        if (in_edx(nonanimal) && sect >= 0 && sect < numsectors &&
            !sectors[sect].ceilingheinum && !sectors[sect].floorheinum &&
            hunt_abs(sprites[i].z - sectors[sect].floorz) > 1024 &&
            sprites[i].z < sectors[sect].floorz) {
            print_notice_pair(floating_sprite_label, i);
            print_notice_pair(x_label, sprites[i].x);
            print_notice_pair(y_label, sprites[i].y);
            print_notice_pair(z_label, sprites[i].z);
            print_notice_pair(sector_label, sect);
            {
                int index = in_eax(i);
                short reset = 0;
                deletesprite(index);
                sprites[i].picnum = reset;
                sprites[i].cstat = reset;
            }
        }
        if (i < 0 || i >= 4096)
            prop = 0;
        else
            switch ((unsigned short)sprites[i].picnum) {
                case 2603:
                case 2990:
                case 976:
                case 977:
                    prop = 1;
                    break;
                default:
                    prop = 0;
            }
        if (in_eax(prop)) {
            sprites[i].cstat = 1;
            sprites[i].clipdist = 8;
        }
        if (is_blocking_sprite((short)i)) {
            sprites[i].cstat = 1;
            sprites[i].xoffset = 0;
            sprites[i].yoffset = 0;
            sprites[i].clipdist = 8;
        }
        pic = pic_ax(sprites[i].picnum);
        if (pic == 998 || pic == 999 || pic == 1007 || pic == 1008) {
            *(volatile short *)&sprites[i].cstat = 32;
            *(volatile unsigned char *)&sprites[i].clipdist = 127;
        }
        if (sprites[i].picnum)
            count++;
    }

    limit_sprite_count(4945, 4);
    limit_sprite_count(5635, 4);
    limit_sprite_count(4260, 8);
    limit_sprite_count(6658, 4);
    limit_sprite_count(7065, 64);

    for (i = 0; i < 4096; i++) {
        if (sprites[i].picnum == 4945) {
            sprites[i].cstat = 257;
            change_sprite_stat((short)i, 1);
            sprites[i].xrepeat = 10 + random_percent_byte(5, 125);
            sprites[i].yrepeat = 10 + random_percent_byte(5, 125);
            sprites[i].clipdist = tile_scale7(
                repeat_al(sprites[i].xrepeat),
                in_edx(width_dx(tile_width[tile_pic_ax(sprites[i].picnum)])));
        }
        if (sprites[i].picnum == 5635) {
            sprites[i].cstat = 257;
            change_sprite_stat((short)i, 1);
            sprites[i].xrepeat = 14 + random_percent_byte(7, 100);
            sprites[i].yrepeat = 14 + random_percent_byte(7, 100);
            {
                int tile = tile_pic_ax(sprites[i].picnum);
                unsigned char saved = repeat_dl(sprites[i].xrepeat);
                short pixels = width_ax(tile_width[tile]);
                repeat = saved;
                sprites[i].clipdist = tile_scale7(repeat, pixels);
            }
        }
        /* For both 8-pixel sizes, keep the first range in EAX and the
         * second percentage in EDX across the xrepeat store. */
        if (sprites[i].picnum == 4260) {
            sprites[i].cstat = cstat_dx(257);
            change_sprite_stat((short)i, 1);
            sprites[i].xrepeat = 8 + random_percent_byte(in_eax(4), 100);
            sprites[i].yrepeat = 8 + random_percent_byte(4, in_edx(100));
            sprites[i].clipdist = tile_scale7(
                repeat_al(sprites[i].xrepeat),
                in_edx(width_dx(tile_width[tile_pic_ax(sprites[i].picnum)])));
        }
        if (sprites[i].picnum == 6658) {
            sprites[i].cstat = cstat_dx(257);
            change_sprite_stat((short)i, 1);
            sprites[i].xrepeat = 8 + random_percent_byte(in_eax(4), 100);
            sprites[i].yrepeat = 8 + random_percent_byte(4, in_edx(100));
            {
                int tile = tile_pic_ax(sprites[i].picnum);
                unsigned char saved = repeat_dl(sprites[i].xrepeat);
                short pixels = width_ax(tile_width[tile]);
                repeat = saved;
                sprites[i].clipdist = tile_scale7(repeat, pixels);
            }
        }
        if (sprites[i].picnum == 7065) {
            sprites[i].cstat = 0;
            sprites[i].z -= select_random() << 3;
            change_sprite_stat((short)i, 801);
        }
    }

    print_notice_pair(sector_count_label, numsectors);
    print_notice_pair(wall_count_label, numwalls);
    print_notice_pair(sprite_count_label, count);
    for (i = 0; i < numwalls; i++) {
        if (walls[i].nextsector != -1)
            *((unsigned char *)&walls[i].cstat) &= 0xbf;
    }

    /* Watcom keeps the area in ESI, reloading the saved width into EDI
     * between the height load and its sign extension. */
    total = 0;
    loaded = 0;
    for (i = 0; i < 9216; i++) {
        if (tile_memory[i]) {
            width = tile_width[i];
            total = sum_dx(total) + area_si(tile_height[i] * width);
            loaded = loaded_cx(loaded) + 1;
        }
    }
    print_notice_pair(tile_memory_label, total);
    print_notice_pair(cached_tiles_label, loaded);

    initialize_rifle();
    initialize_pistol();
    initialize_shotgun();
    initialize_bow();
    initialize_hunt_tracks();
    reset_hunt_status();
    configure_hunt_level(level_number);
    initialize_water_sprites();
    reset_hunt_map();
    initialize_range_targets();
    reset_hunt_decoys();
    initialize_hunt_feedback(level_number);
    clear_sneaking();
}
