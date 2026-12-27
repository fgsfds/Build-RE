// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "netnodes.h"

extern int node_value(int);
#pragma aux node_value = parm [edx] value [edx] modify exact []

extern unsigned char *lot7p_node_request, *lot7p_node_reply;
extern unsigned char lot7p_node_names[16][50], lot7p_network_addresses[16][12], lot7p_node_addresses[16][6];
extern unsigned lot7p_call_real_mode_interrupt(unsigned char, unsigned, unsigned, unsigned,
                                                unsigned, unsigned, unsigned);
#pragma aux lot7p_call_real_mode_interrupt modify exact [eax edx ebx ecx]
extern void *lot7p_copy_bytes(void *, const void *, unsigned);
#pragma aux lot7p_copy_bytes modify exact [eax edx ebx]
extern int lot7p_return_node(int);
#pragma aux lot7p_return_node aborts parm [eax] modify exact []

int lot7p_register_node(int node)
{
    int slot, linked, id, prev;

    /* Slot links remain in node-number order across all peers. */
    id = lot7p_node_head;
    while (id != -1) {
        if (lot7p_slot_to_node[id] == (short)node_value(node))
            return lot7p_return_node(-1);
        id = lot7p_next_slot[id];
    }
    slot = 0;
    while (lot7p_slot_to_node[slot] >= 0 && slot < 16)
        ++slot;
    if (slot >= 16)
        return lot7p_return_node(-1);
    lot7p_node_to_slot[(short)node] = slot;
    /* Keep a second copy of the slot across the store. The original
       starts its scan at zero by XORing those two copies. */
    id = slot;
    lot7p_slot_to_node[slot] = node;
    id ^= slot;
    linked = 0;
    prev = -1;
    ++lot7p_network_ready;
    while (linked < lot7p_network_ready) {
        if (lot7p_node_to_slot[id] >= 0) {
            if (linked == 0)
                lot7p_node_head = lot7p_node_to_slot[id];
            else
                lot7p_next_slot[lot7p_node_to_slot[prev]] = lot7p_node_to_slot[id];
            prev = id;
            ++linked;
        }
        ++id;
        if (id >= 100)
            return lot7p_return_node(-1);
    }
    lot7p_next_slot[lot7p_node_to_slot[prev]] = -1;
    lot7p_first_node = lot7p_slot_to_node[lot7p_node_head];

    /* Read the name, then the ten-byte network address. */
    lot7p_node_request[0] = 2;
    lot7p_node_request[1] = 0;
    lot7p_node_request[2] = 0x16;
    lot7p_node_request[3] = node;
    lot7p_node_reply[0] = 0x3f;
    lot7p_node_reply[1] = 0;
    lot7p_call_real_mode_interrupt(0x21, 0xe300, 0, 0, 0, (unsigned)lot7p_node_request, (unsigned)lot7p_node_reply);
    lot7p_copy_bytes(lot7p_node_names[slot], lot7p_node_reply + 8, 48);

    lot7p_node_request[0] = 2;
    lot7p_node_request[1] = 0;
    lot7p_node_request[2] = 0x13;
    lot7p_node_request[3] = node;
    lot7p_node_reply[0] = 12;
    lot7p_node_reply[1] = 0;
    lot7p_call_real_mode_interrupt(0x21, 0xe300, 0, 0, 0, (unsigned)lot7p_node_request, (unsigned)lot7p_node_reply);
    lot7p_copy_bytes(lot7p_network_addresses[slot], lot7p_node_reply + 2, 10);
    /* Append the fixed socket and ask IPX for the local target. */
    lot7p_network_addresses[slot][10] = 0x49;
    lot7p_network_addresses[slot][11] = 0x49;
    lot7p_copy_bytes(lot7p_node_request, lot7p_network_addresses[slot], 12);
    lot7p_call_real_mode_interrupt(0x7a, 0, 2, 0, 0, (unsigned)lot7p_node_request, (unsigned)lot7p_node_reply);
    lot7p_copy_bytes(lot7p_node_addresses[slot], lot7p_node_reply, 6);
    return lot7p_return_node(1);
}

int lot7p_unregister_node(short node)
{
    short slot, i;

    slot = lot7p_node_to_slot[node];
    if (slot < 0)
        return -1;
    lot7p_node_to_slot[node] = -1;
    lot7p_slot_to_node[slot] = -1;
    i = lot7p_node_head;
    --lot7p_network_ready;
    if (i == slot)
        lot7p_node_head = lot7p_next_slot[slot];
    else {
        while (i != -1) {
            if (slot == lot7p_next_slot[i]) {
                lot7p_next_slot[i] = lot7p_next_slot[lot7p_next_slot[i]];
                break;
            }
            i = lot7p_next_slot[i];
        }
    }
    lot7p_next_slot[slot] = -1;
    return 0;
}
