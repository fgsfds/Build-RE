#ifndef LOT7P_SERIAL_H
#define LOT7P_SERIAL_H

extern volatile unsigned char *lot7p_receive_buffer, *lot7p_send_buffer;
extern volatile short *lot7p_receive_head, *lot7p_receive_tail, *lot7p_send_head, *lot7p_send_tail, *lot7p_uart;
extern volatile unsigned char *lot7p_fifo_depth, *lot7p_serial_status, *lot7p_control_byte;

/* These dwords start at odd offsets in the DOS handler's prefix. */
#pragma pack(1)
struct serial_time { unsigned long ticks; };
#pragma pack()
extern struct serial_time *lot7p_last_receive, *lot7p_serial_tick;

#endif
