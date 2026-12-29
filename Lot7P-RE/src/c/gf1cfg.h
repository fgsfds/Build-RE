#ifndef LOT7P_GF1_CONFIG_H
#define LOT7P_GF1_CONFIG_H

/* ULTRASND and the driver loader share this record. See LICENSES/README.md. */
struct gf1_config {
    unsigned short voices;
    unsigned short base;
    unsigned char forced_gf1_irq, midi_irq;
    unsigned char dma2, dma1;
};

typedef char gf1_config_size[sizeof(struct gf1_config) == 8 ? 1 : -1];

#endif
