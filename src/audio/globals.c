/* The IRQ and DMA selectors and status share the first declaration page.
 * Watcom allocates mixer_mask on the next page, before the four bytes. */
volatile unsigned char gf1_irq;
volatile unsigned char midi_irq;
unsigned char gf1_channel_out;
unsigned char gf1_channel_in;
short gf1_status;

/* Default GUS I/O ports. gf1_init_ports replaces these at startup. */
/* The unused zero slot has no fixups. Its pointer type is inferred from the name. */
short *gf1_pstatus = 0;
unsigned short gf1_mix_control = 0x220;
unsigned short gf1_status_register = 0x226;
unsigned short gf1_timer_control = 0x228;
unsigned short gf1_timer_data = 0x229;
unsigned short gf1_irqdma_control = 0x22b;
unsigned short gf1_reg_control = 0x22f;
unsigned short gf1_midi_control = 0x320;
unsigned short gf1_midi_data = 0x321;
unsigned short gf1_page_register = 0x322;
unsigned short gf1_register_select = 0x323;
unsigned short gf1_data_low = 0x324;
unsigned short gf1_data_high = 0x325;
unsigned short gf1_dram_io = 0x327;

/* Index by DMA channel. Zero denotes an unavailable channel. */
unsigned char gf1_dma_latch[8] = {0, 1, 0, 2, 0, 3, 4, 5};

volatile unsigned char mixer_mask;
volatile unsigned short gf1_voices;
volatile unsigned short gf1_flags;
volatile unsigned short gf1_semaphore;
