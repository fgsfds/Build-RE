# September-only network diagnostic ASCIIZ literals referenced by Object 1 code.
# SEPTEMBER_NET_DIAGNOSTIC_FIELD selects one verified diagnostic string.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if SEPTEMBER_NET_DIAGNOSTIC_FIELD == 0
net_syncing_msg:
    .asciz "Syncing...\n"
.elseif SEPTEMBER_NET_DIAGNOSTIC_FIELD == 1
net_sending_sync_msg:
    .asciz "Sending NET_SYNC to node %d\n"
.elseif SEPTEMBER_NET_DIAGNOSTIC_FIELD == 2
net_waiting_sync_msg:
    .asciz "Waiting for NET_SYNC signal from %d nodes...\n"
.elseif SEPTEMBER_NET_DIAGNOSTIC_FIELD == 3
net_received_sync_msg:
    .asciz "Received NET_SYNC from node %d\n"
.elseif SEPTEMBER_NET_DIAGNOSTIC_FIELD == 4
net_weird_packet_msg:
    .asciz "Weird net packet type %d received...\n"
.elseif SEPTEMBER_NET_DIAGNOSTIC_FIELD == 5
net_locate_nodes_msg:
    .asciz "\nAttempting to Locate %d Nodes.\n"
.else
    .error "Unknown September net diagnostic field"
.endif
ps_module_end:
