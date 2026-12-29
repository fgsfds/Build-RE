/* Status bar, decoys, speech and disc errors.
 * Keep the original dword spacing, including separate copies of identical messages. */
#pragma data_seg("_DATA", "DATA")

const char invalid_kill_tile[48] = "ERROR: ghstatbr_registerkillinfo bad pic range";
const char invalid_kill_weight[44] = "ERROR: ghstatbr_registerkillinfo neg points";
const char ammo_player_label[28] = "ghstatbr_drawammotype 01";
const char status_player_label[20] = "ghstatbr_render 01";

const char upwind_first_label[24] = "ghdeploy_isdownwind 01";
const char upwind_second_label[24] = "ghdeploy_isdownwind 02";
const char bait_source_label[20] = "ghdeploy_bias 01";
const char bait_pointer_label[20] = "ghdeploy_bias 02";
const char bait_candidate_label[20] = "ghdeploy_bias 03";
const char bait_selected_label[20] = "ghdeploy_bias 04";
const char bait_static_label[20] = "ghdeploy_move 07";
const char bait_static_sector_error[32] = "ghdeploy_move DEPLOYED bad sect";
const char bait_flying_label[20] = "ghdeploy_move 01";
const char bait_flying_sector_error[28] = "ghdeploy_move TOSS bad sect";
const char bait_landing_player_label[20] = "ghdeploy_move 09";
const char bait_throw_player_label[20] = "ghdeploy_drop 01";
const char bait_throw_pointer_label[20] = "ghdeploy_drop 02";
const char bait_throw_sector_error[36] = "ERROR: ghdeploy_drop bad plrsectr";
const char bait_insert_error[36] = "ghdeploy_drop: insertsprite failed";
const char bait_insert_pointer_error[28] = "ghdeploy_drop: null sprptr";
const char bait_pickup_player_label[32] = "ghdeploy_plrtouchedsprite 08";
const char bait_pickup_player_pointer[32] = "ghdeploy_plrtouchedsprite 09";
const char bait_pickup_sprite_label[32] = "ghdeploy_plrtouchedsprite 10";
const char bait_pickup_sprite_pointer[28] = "ghdeploy_plrtouchedsprite 1";

const char invalid_speech_sound[32] = "ghmumble_randomsayit bad sndnum";
const char speech_player_label[24] = "ghmumble_randomsayit 01";
const char idle_speech_notice[20] = "nosightings mumble";

const char cd_failure_notice[12] = "GHEXCEPTION";
const char cd_failure_exit[64] = "There was an error running deer huntin. Please check log file.";
