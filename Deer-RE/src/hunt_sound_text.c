/* Sound, level preparation and cache diagnostics.
 * Keep the original dword spacing, including separate copies of identical messages. */
#pragma data_seg("_DATA", "DATA")

const char ambient_poll_trace[28] = "ghsound_ambientlooppoll 1";
const char ambient_index_error[36] = "ghsound_ambientlooppoll bad index";
const char ambient_loop_trace[24] = "ghsound_ambientloop 1";
const char sound_check_trace1[24] = "ghsound_pmadesound 31";
const char sound_check_trace2[24] = "ghsound_pmadesound 32";
const char sound_source_trace1[24] = "ghsound_pmadesound 01";
const char sound_source_trace2[24] = "ghsound_pmadesound 02";
const char gun_near_trace1[28] = "ghsound_pfiredgunnear 01";
const char gun_near_trace2[28] = "ghsound_pfiredgunnear 02";
const char footstep_trace1[28] = "ghsound_footstepsound 01";
const char footstep_trace2[28] = "ghsound_footstepsound 02";
const char footstep_trace3[28] = "ghsound_footstepsound 03";
const char touch_sprite_trace1[28] = "ghsound_plrtouchedsprite 01";
const char touch_sprite_trace2[28] = "ghsound_plrtouchedsprite 02";
const char touch_sprite_trace3[28] = "ghsound_plrtouchedsprite 03";
const char touch_sprite_trace4[28] = "ghsound_plrtouchedsprite 04";

const char preload_sound_error[44] = "ERROR: ghsound_preload: sndnum out of range";
const char preload_trace[20] = "ghsound_preload 01";
const char log_text[16] = "sound total ";

const char keep_sprite_trace[24] = "ghprelvl_randkeep 01";
const char section_label[4] = "[]";
const char level_label[8] = "level ";
const char floating_sprite_label[36] = "NOTICE: deleting floating sprite ";
const char x_label[28] = "                        x ";
const char y_label[28] = "                        y ";
const char z_label[28] = "                        z ";
const char sector_label[28] = "                     sect ";
const char sector_count_label[16] = "numsectors: ";
const char wall_count_label[12] = "numwalls: ";
const char sprite_count_label[16] = "spritecount: ";
const char tile_memory_label[12] = "tilemem: ";
const char cached_tiles_label[20] = "num tiles cached: ";
