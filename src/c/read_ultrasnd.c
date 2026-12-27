/* Adapted from Deer's GF1UTILS and GF1ABI. See LICENSES/README.md.
   ULTRASND has a hexadecimal port, then decimal DMA and IRQ pairs.
   The second DMA byte precedes the first in the configuration record. */
struct gf1_config {
    unsigned short voices;
    unsigned short base;
    unsigned char forced_gf1_irq, midi_irq;
    unsigned char dma2, dma1;
};

typedef char gf1_config_size[sizeof(struct gf1_config) == 8 ? 1 : -1];

extern unsigned char *lot7p_find_environment_value(const unsigned char *);
extern long lot7p_strtol(const char *, char **, int);
extern const unsigned char *lot7p_ultrasnd_name;
extern char *lot7p_ultrasnd_cursor;

int lot7p_read_ultrasnd(struct gf1_config *config)
{
    lot7p_ultrasnd_cursor = (char *)lot7p_find_environment_value(lot7p_ultrasnd_name);
    if (!lot7p_ultrasnd_cursor)
        return 0;

    config->base = lot7p_strtol(lot7p_ultrasnd_cursor, &lot7p_ultrasnd_cursor, 16);
    if (*lot7p_ultrasnd_cursor == ',')
        lot7p_ultrasnd_cursor++;
    config->dma1 = lot7p_strtol(lot7p_ultrasnd_cursor, &lot7p_ultrasnd_cursor, 10);
    if (*lot7p_ultrasnd_cursor == ',')
        lot7p_ultrasnd_cursor++;
    config->dma2 = lot7p_strtol(lot7p_ultrasnd_cursor, &lot7p_ultrasnd_cursor, 10);
    if (*lot7p_ultrasnd_cursor == ',')
        lot7p_ultrasnd_cursor++;
    config->forced_gf1_irq = lot7p_strtol(lot7p_ultrasnd_cursor, &lot7p_ultrasnd_cursor, 10);
    if (*lot7p_ultrasnd_cursor == ',')
        lot7p_ultrasnd_cursor++;
    config->midi_irq = lot7p_strtol(lot7p_ultrasnd_cursor, &lot7p_ultrasnd_cursor, 10);
    if (config->base && config->dma2 && config->dma1 &&
        config->forced_gf1_irq && config->midi_irq)
        return 1;
    return 0;
}
