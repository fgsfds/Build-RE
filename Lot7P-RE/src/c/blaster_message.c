/* SPDX-License-Identifier: GPL-2.0-or-later
 * Apogee Sound System, Sound Blaster error dispatch.
 * Copyright (C) 1994-1995 Apogee Software, Ltd.
 * Copyright (C) 1994 James R. Dose. All Rights Reserved.
 * Recovered for Lot7P using the error dispatch pattern in dma_error_message.c.
 * See ../../LICENSES/GPL-2.0.txt and ../../LICENSES/README.md.
 */
extern volatile int lot7p_blaster_error;
extern const char *lot7p_dma_error_message(int);
extern const char lot7p_blaster_ok[];
extern const char lot7p_blaster_missing_env[];
extern const char lot7p_blaster_missing_port[];
extern const char lot7p_blaster_missing_irq[];
extern const char lot7p_blaster_missing_dma[];
extern const char lot7p_blaster_no_type[];
extern const char lot7p_blaster_bad_parameter[];
extern const char lot7p_blaster_not_ready[];
extern const char lot7p_blaster_idle[];
extern const char lot7p_blaster_bad_irq[];
extern const char lot7p_blaster_no_mixer[];
extern const char lot7p_blaster_unknown[];

/* -1 asks for the last driver error. Watcom reuses the same switch
   when reading that slot and tail-calls DMA for its own last error. */
const char *lot7p_blaster_message(int error)
{
    switch (error) {
    case -1: return lot7p_blaster_message(lot7p_blaster_error);
    case 0: return lot7p_blaster_ok;
    case 1: return lot7p_blaster_missing_env;
    case 2: return lot7p_blaster_missing_port;
    case 3: return lot7p_blaster_missing_irq;
    case 4: return lot7p_blaster_missing_dma;
    case 5: return lot7p_blaster_no_type;
    case 6: return lot7p_blaster_bad_parameter;
    case 7: return lot7p_blaster_not_ready;
    case 8: return lot7p_blaster_idle;
    case 9: return lot7p_blaster_bad_irq;
    case 10: return lot7p_dma_error_message(-1);
    case 11: return lot7p_blaster_no_mixer;
    default: return lot7p_blaster_unknown;
    }
}

/* Keep the next public aligned without sharing a switch return. */
int lot7p_blaster_message_end(void) { return 0; }
