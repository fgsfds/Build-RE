/* Adapted from the Gravis OS module in Deer-RE. See LICENSES/README.md. */
#include "voiceio.h"
#include "gf1irq.h"

typedef void __far *vector_address;

#pragma pack(1)
struct irq_vector {
    unsigned short vector;
    vector_address previous;
};
#pragma pack()
typedef char vector_stride[sizeof(struct irq_vector) == 8 ? 1 : -1];

extern struct irq_vector lot7p_irqs[16];
extern vector_address lot7p_runtime_vector_get(unsigned long);
extern void lot7p_runtime_vector_set(unsigned, vector_address);

void lot7p_install_voice_irq(int irq, vector_address handler)
{
    int vector;
    unsigned char mask;

    lot7p_irq_off();
    vector = lot7p_irqs[irq].vector;
    lot7p_irqs[irq].previous = lot7p_runtime_vector_get(vector);
    lot7p_runtime_vector_set(vector, handler);
    mask = ~(1 << (irq & 7));
    if (irq <= 7)
        lot7p_write_port_byte(0x21, (unsigned char)lot7p_read_port_byte(0x21) & mask);
    else
        lot7p_write_port_byte(0xa1, (unsigned char)lot7p_read_port_byte(0xa1) & mask);
    lot7p_irq_restore();
}

void lot7p_remove_voice_irq(int irq)
{
    int vector;
    unsigned char mask;

    lot7p_irq_off();
    /* Leave the cascade unmasked when restoring IRQ 2. */
    if (irq != 2) {
        mask = 1 << (irq & 7);
        if (irq <= 7)
            lot7p_write_port_byte(0x21, (unsigned char)lot7p_read_port_byte(0x21) | mask);
        else
            lot7p_write_port_byte(0xa1, (unsigned char)lot7p_read_port_byte(0xa1) | mask);
    }
    vector = lot7p_irqs[irq].vector;
    lot7p_runtime_vector_set(vector, lot7p_irqs[irq].previous);
    lot7p_irq_restore();
}

/* Align the removal routine. The companion has no game placement. */
void lot7p_voice_irq_end(void) {}
