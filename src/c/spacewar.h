#ifndef LOT7P_SPACEWAR_H
#define LOT7P_SPACEWAR_H

/* SpaceWare uses a conventional memory packet. The DPMI allocation
   returns a real-mode paragraph number in AX and a selector in DX. */
#define DRIVER_PACKET_SIZE 28
extern int lot7p_driver_interrupt;
extern unsigned short lot7p_driver_buffer_segment;

extern unsigned char __far *lot7p_get_real_mode_vector(int);
extern int lot7p_detect_spaceware(int);
extern int lot7p_allocate_driver_buffer(void);
extern void lot7p_copy_to_driver(const unsigned char *, unsigned);
extern void lot7p_copy_from_driver(unsigned char *, unsigned);
extern void lot7p_mark_driver_buffer(void);
extern int lot7p_call_real_mode_driver(int, void *);
extern int lot7p_query_driver_fields(int *, int *, int *, int *);
extern int lot7p_initialize_spaceware(void);
extern void lot7p_start_input(void);
extern void lot7p_shutdown_input(void);

#endif
