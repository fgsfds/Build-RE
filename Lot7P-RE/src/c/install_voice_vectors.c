/* Adapted from Deer-RE GF1INIT. See LICENSES/README.md. */

typedef void __far *vector_address;
extern void __interrupt lot7p_gf1_irq_service(void);
extern void __interrupt lot7p_midi_irq_service(void);
extern void lot7p_install_voice_irq(int, vector_address);

/* A shared IRQ uses only the GF1 handler. Pass each vector with CS. */
void lot7p_install_voice_vectors(int irq, int midi)
{
    lot7p_install_voice_irq(irq, (vector_address)lot7p_gf1_irq_service);
    if (irq != midi)
        lot7p_install_voice_irq(midi, (vector_address)lot7p_midi_irq_service);
}

void lot7p_install_voice_vectors_end(void) {}
