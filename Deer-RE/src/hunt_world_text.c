/* Tracking, target practice and arrow diagnostics.
 * Keep the original dword spacing, including separate copies of identical messages. */
#pragma data_seg("_DATA", "DATA")

const char track_capacity_error[48] = "not enuff sprites left for deer and boar trax";
const char upwind_sprite_label[24] = "ghtrax_isplrupwind 03";
const char upwind_pointer_label[24] = "ghtrax_isplrupwind 04";
const char upwind_player_label[24] = "ghtrax_isplrupwind 01";
const char upwind_player_pointer_label[24] = "ghtrax_isplrupwind 02";
const char tracks_sprite_label[20] = "ghtrax_leavetrax 01";
const char tracks_pointer_label[20] = "ghtrax_leavetrax 02";
const char tracks_sector_label[20] = "ghtrax_leavetrax 05";
const char tracks_sector_pointer_label[20] = "ghtrax_leavetrax 06";

const char deer_drop_error[44] = "ghtrax_deerdroppings: insertsprite failed";
const char deer_drop_pointer[24] = "ghtrax_deerdroppings 01";
const char boar_drop_error[44] = "ghtrax_boardroppings: insertsprite failed";
const char boar_drop_pointer[24] = "ghtrax_boardroppings 01";
const char drops_sprite_label[28] = "ghtrax_leavedroppings 10";
const char drops_pointer_label[28] = "ghtrax_leavedroppings 11";
const char drops_sector_label[28] = "ghtrax_leavedroppings 12";
const char drops_sector_pointer_label[28] = "ghtrax_leavedroppings 13";

const char range_player_label[28] = "ghtarget_runningclock 01";
const char moving_target_label[20] = "ghtarget_move 01";
const char target_sprite_label[24] = "ghtarget_setanimal 01";
const char target_hit_sprite_label[16] = "ghtarget_hit 01";
const char target_hit_player_label[16] = "ghtarget_hit 02";
const char target_hit_sector_label[16] = "ghtarget_hit 03";
const char target_hit_sector_error[40] = "WARNING: ghtarget_hit: spr not in track";

const char moving_arrow_label[16] = "gharrow_move 01";
const char arrow_player_label[24] = "gharrow_spawnarrow 01";
const char arrow_player_pointer[24] = "gharrow_spawnarrow 02";
const char arrow_allocation_error[40] = "gharrow_spawnarrow: insertsprite failed";
const char arrow_pointer_error[32] = "gharrow_spawnarrow: null sprptr";
