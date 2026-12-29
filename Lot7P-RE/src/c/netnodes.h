#ifndef LOT7P_NETNODES_H
#define LOT7P_NETNODES_H

/* network_ready is the player count tested by engine shutdown.
   The full-list check probes slot 16 before rejecting a seventeenth peer. */
extern short lot7p_network_ready, lot7p_node_head, lot7p_first_node;
extern short lot7p_slot_to_node[17], lot7p_next_slot[16], lot7p_node_to_slot[100];
extern int lot7p_register_node(int);
#pragma aux lot7p_register_node modify exact [eax]
extern int lot7p_unregister_node(short);
#pragma aux lot7p_unregister_node modify exact [eax]

#endif
