/* Water animation, weapon handling, snow and track diagnostics.
 * Keep the original dword spacing, including separate copies of identical messages. */
#pragma data_seg("_DATA", "DATA")

const char water_sprite_error[52] = "ghrender_movewatersprites: bad watersprite sprnum";
const char water_phase_error[52] = "ghrender_movewatersprites: currepeat out of range";

const char shotgun_state_player[20] = "ghshtgn_setmode 01";
const char shotgun_fire_player[16] = "ghshtgn_fire 03";
const char shotgun_fire_pointer[16] = "ghshtgn_fire 04";
const char shotgun_hitsect_error[36] = "WARNING: ghshtgn_fire hitsect < 0";
const char shotgun_hitsprite_label[16] = "ghshtgn_fire 08";
const char shotgun_cstat_error[32] = "ERROR: hit spr with cstat 32768";
const char shotgun_hitsector_label[16] = "ghshtgn_fire 09";
const char shotgun_rest_error[36] = "ERROR: hit spr in REST_AREA sector";
const char shotgun_render_state_error[32] = "ERROR: ghshtgn_draw bad index";
const char shotgun_render_player_error[32] = "ERROR: ghshtgn_render bad index";
const char shotgun_bob_error[44] = "ERROR: ghshtgn_render bobcnt out of bounds";

const char rifle_state_player[20] = "ghrifle_setmode 01";
const char rifle_fire_player[16] = "ghrifle_fire 03";
const char rifle_fire_pointer[16] = "ghrifle_fire 04";
const char rifle_hitsect_error[36] = "WARNING: ghrifle_fire hitsect < 0";
const char rifle_hitsprite_label[16] = "ghrifle_fire 08";
const char rifle_cstat_error[32] = "ERROR: hit spr with cstat 32768";
const char rifle_hitsector_label[16] = "ghrifle_fire 09";
const char rifle_rest_error[36] = "ERROR: hit spr in REST_AREA sector";
const char rifle_render_state_error[32] = "ERROR: ghrifle_draw bad index";
const char rifle_render_player_error[32] = "ERROR: ghrifle_render bad index";
const char rifle_bob_error[44] = "ERROR: ghrifle_render bobcnt out of bounds";

const char pistol_state_player[20] = "ghpistol_setmode 01";
const char pistol_empty_error[36] = "ghpistol_setmode: pistolloaded at 0";
const char pistol_fire_player[20] = "ghpistol_fire 03";
const char pistol_fire_pointer[20] = "ghpistol_fire 04";
const char pistol_hitsect_error[36] = "WARNING: ghpistol_fire hitsect < 0";
const char pistol_hitsprite_label[20] = "ghpistol_fire 08";
const char pistol_cstat_error[32] = "ERROR: hit spr with cstat 32768";
const char pistol_hitsector_label[20] = "ghpistol_fire 09";
const char pistol_rest_error[36] = "ERROR: hit spr in REST_AREA sector";
const char pistol_render_state_error[32] = "ERROR: ghpistol_draw bad index";
const char pistol_render_player_error[36] = "ERROR: ghpistol_render bad index";
const char pistol_bob_error[44] = "ERROR: ghpistol_render bobcnt out of bounds";

const char bow_invalid_state[24] = "ERROR: ghbow_setmode ";
const char bow_state_player[20] = "ghbow_setmode 01";
const char bow_fire_player[16] = "ghbow_fire 03";
const char bow_fire_pointer[16] = "ghbow_fire 04";
const char bow_render_state_error[28] = "ERROR: ghbow_draw bad index";
const char bow_render_player_error[32] = "ERROR: ghbow_render bad index";
const char bow_bob_error[44] = "ERROR: ghbow_render bobcnt out of bounds";

const char snow_player_label[12] = "ghprecip 05";
const char snow_sector_error[32] = "ghprecip_snowfall: bad sectnum";
const char snow_change_error[24] = "changespritesect failed";

const char deer_oldest_label[44] = "ghtrax_getoldestdeertrax: oldest trax at ";
const char deer_insert_error[40] = "ghtrax_deertrax: insertsprite failed";
const char deer_limit_label[36] = "                 set maxtraxdeer to";
const char deer_invalid_track[44] = "ghtrax_deertrax: invalid oldest trax sprite";
const char deer_track_pointer[20] = "ghtrax_deertrax 01";

const char boar_oldest_label[44] = "ghtrax_getoldestboartrax: oldest trax at ";
const char boar_insert_error[40] = "ghtrax_boartrax: insertsprite failed";
const char boar_limit_label[36] = "                 set maxtraxboar to";
const char boar_invalid_track[44] = "ghtrax_boartrax: invalid oldest trax sprite";
const char boar_track_pointer[20] = "ghtrax_boartrax 01";
