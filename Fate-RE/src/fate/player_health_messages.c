/* The network handoff copies all 18 bytes of the local message. */
typedef struct { char bytes[18]; } LeadMessage;

#pragma data_seg("_DATA", "DATA")
const char active_status_format[] = "Health: %3d";
const char depleted_status_message[14] = "YOU STINK!!";
char door_close_sound[16] = "closdoor.wav";
const char slime_sound[] = "slime.wav";
const char impact_sound[] = "ouch.wav";
const char water_sound[] = "water.wav";
const char switch_sound[] = "switch.wav";

const char listener_view_format[] = "(Player %ld's view)";
const char frame_out_of_sync_text[] = "OUT OF SYNC!";
const char frame_missed_packet_text[] = "Missed Network packet!";
const char teleport_sound_name[12] = "warp.wav";
const LeadMessage rotate_local_lead_message = {"Player 1 (Master)"};
const char rotate_remote_lead_format[22] = "Player %ld (Slave)";
#pragma data_seg()
