/* Link-only storage for save fields outside the combined subsystems.
 * The extents here separate unrelated targets. The slot code gets its
 * declarations from the same headers as the independent updates trial. */
#include "svfields.h"
#include "crush.h"

long board_state_630bc[16];
short board_state_6317c[16], board_state_6304c[16];
short numwalls;
short prevspritesect[4096];
short prevspritestat[4096];
short numpalookups;
long parallaxvisibility, parallaxyoffs;
short board_state_1cf6c[16], board_state_7deca;
short teleport_sectors[16], teleport_count, wall_pan_sectors[16], wall_pan_count;
short pan_walls[64], pan_wall_count, floor_pan_sectors[64], floor_pan_count;
short drag_sectors[16], drag_dx[16], drag_dy[16], drag_count;
long drag_min_x[16], drag_min_y[16], drag_max_x[16], drag_max_y[16], drag_z[16];
short swing_count, swingwall[32][5], swingsector[32];
short swingangopen[32], swingangclosed[32], swingangopendir[32];
short swingang[32], swinganginc[32];
long swingx[32][8], swingy[32][8];
short rotating_sectors[4], rotating_angle[4], rotating_sector_count;
long rotating_wall_x[4][16], rotating_wall_y[4][16], rotating_x[4], rotating_y[4];
short subwaytracksector[4][128], subwaynumsectors[4], subway_count;
long subwaystop[4][8], subwaystopcnt[4], subwaytrackx1[4], subwaytracky1[4];
long subwaytrackx2[4], subwaytracky2[4], subwayx[4], subwaygoalstop[4];
long subwayvel[4], subwaypausetime[4];
short fountain_wall[16], fountain_count[16], slime_sound_count[16];
long animatevel[512], animateacc[512];
long animatecnt;
long last_step_clock;
unsigned long save_state_287e74;
LevelIcons level_left_icon[26];
long destination_x, destination_y;
short destination_entry, board_state_7494c[16];
short interaction_state_729dc[16];
unsigned char actor_recovery_counter[ACTOR_SLOTS], actor_visibility_timer[ACTOR_SLOTS];
unsigned char actor_engaged[ACTOR_SLOTS], actor_has_fired[ACTOR_SLOTS];
short actor_target;
short force_attack_frame[16], defer_mode_change[16], player_hit_timer[16];
long player_hit_x[16], player_hit_y[16];
short pan_sectors[64];
short float_sprite_list[512], projectile_list[512];
short active_sequence_count, active_sequence_sprites[512];
volatile long vertical_velocity[16], use_near_distance;
volatile short activation_latch[16], activation_near_sector;
volatile short activation_near_wall, activation_near_sprite;
volatile unsigned char horizontal_active[16];
unsigned char save_state_5addc[32], save_state_5adfc[32];
unsigned char save_state_5abbc[64], save_state_5abfc[64];
unsigned char save_state_770ac[4];
char parallaxtype;

ActorDestination startup_actor_destinations[ACTOR_SLOTS];
SavedActorPosition startup_saved_actor_positions[ACTOR_SLOTS];
ActorWaypoints startup_actor_waypoints[ACTOR_SLOTS];
ActorTiles startup_actor_tile_rows[ACTOR_SLOTS];
short actor_health[ACTOR_SLOTS], saved_actor_lotag[ACTOR_SLOTS];
signed char actor_enabled[ACTOR_SLOTS];
unsigned char actor_board[ACTOR_SLOTS];
unsigned char actor_profile[ACTOR_SLOTS];
unsigned char actor_projectile_type[ACTOR_SLOTS];

short status_flag;
short item_enabled[8], item_alternate_stock[8];
Waypoint patrol_points[256];

ActorTemplate actor_templates[11];

short level_sector_count[DOOR_BOARDS];
RegisteredDoor level_sector_ids[DOOR_BOARDS][DOOR_SLOTS];
DoorCenter level_sector_x[DOOR_BOARDS][DOOR_SLOTS];

unsigned char board_player_palette[256];

CrusherBank crush_banks[25];
CrusherSector *crush_current_sector;
long crush_view_before, crush_view_after;
long *animateptr[512], animategoal[512];

void makepalookup(void) {}
