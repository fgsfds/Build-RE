// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "netnodes.h"

extern unsigned char lot7p_network_mode;
extern short lot7p_local_node, lot7p_local_slot;
extern void lot7p_send_game_packet(short, unsigned char *, short);
#pragma aux lot7p_send_game_packet modify exact [eax edx ebx]

void lot7p_handle_control_packet(short length, unsigned char *message, short sender)
{
    int slot, count, first;

    /* Mode 5 starts IPX. */
    switch (message[0]) {
    case 253:
        if (lot7p_network_mode < 5) {
            message[0] = 254;
            lot7p_send_game_packet(-1, message, 1);
            lot7p_local_node = 0;
            lot7p_local_slot = 0;
            lot7p_first_node = 0;
            lot7p_network_ready = 2;
        } else if (lot7p_network_mode >= 5) {
            /* The old head decides who replies, even if insertion
               puts the new peer first. */
            first = lot7p_first_node;
            lot7p_register_node(sender);
            if (first == lot7p_local_node) {
                message[0] = 254;
                slot = lot7p_node_head;
                count = 1;
                while (slot != -1) {
                    if (lot7p_slot_to_node[slot] != lot7p_local_node &&
                        lot7p_slot_to_node[slot] != sender)
                        message[count++] = (unsigned char)lot7p_slot_to_node[slot];
                    slot = lot7p_next_slot[slot];
                }
                lot7p_send_game_packet(sender, message, count);
            }
        }
        break;
    case 254:  /* The reply carries one byte per other node. */
        if (lot7p_network_mode < 5) {
            lot7p_local_node = 1;
            lot7p_local_slot = 1;
            lot7p_first_node = 0;
            lot7p_network_ready = 2;
        } else if (lot7p_network_mode >= 5) {
            lot7p_register_node(sender);
            for (slot = 1; slot < length; ++slot)
                lot7p_register_node((short)message[slot]);
        }
        break;
    case 255:
        lot7p_unregister_node(sender);
        break;
    }
}

void lot7p_send_join(void)
{
    unsigned char type = 253;
    lot7p_send_game_packet(-1, &type, 1);
}

void lot7p_send_leave(void)
{
    unsigned char type = 255;
    lot7p_send_game_packet(-1, &type, 1);
}
