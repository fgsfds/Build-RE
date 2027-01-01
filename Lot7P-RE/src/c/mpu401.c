/* SPDX-License-Identifier: GPL-2.0-or-later
 * Adapted from Apogee MPU401.C, James R. Dose, January 1, 1994.
 * Copyright (C) 1994-1995 Apogee Software, Ltd.
 * Copyright (C) 1994 James R. Dose. All Rights Reserved.
 * Modified 2027-01-01 for Lot7P's port state, callback ABI and source order.
 * Free software under GPL version 2 or any later version, WITHOUT ANY WARRANTY.
 * See ../../LICENSES/GPL-2.0.txt and ../../LICENSES/README.md.
 */
extern unsigned inp(unsigned);
extern unsigned outp(unsigned, unsigned);
#pragma intrinsic(inp, outp)
extern unsigned lot7p_mpu_port;
extern unsigned lot7p_mpu_delay;
extern const char lot7p_mpu_delay_option[];
extern const char *lot7p_command_line_option_value(const char *);
extern int lot7p_ascii_to_integer(const unsigned char *);

void lot7p_mpu_command(int data)
{
    unsigned port = lot7p_mpu_port + 1;
    unsigned count = 0xffff;
    while (count > 0) {
        if (!(inp(port) & 0x40))
            break;
        --count;
    }
    outp(port, data);
}

int lot7p_mpu_reset(void)
{
    unsigned port = lot7p_mpu_port + 1;
    unsigned count;

    lot7p_mpu_command(0xff);
    count = 0xffff;
    while (count > 0) {
        if (!(inp(port) & 0x80)) {
            --port;
            if (inp(port) == 0xfe)
                return 0;
            ++port;
        }
        --count;
    }
    return -1;
}

int lot7p_mpu_uart(void)
{
    unsigned port = lot7p_mpu_port + 1;
    unsigned count;

    lot7p_mpu_command(0x3f);
    count = 0xffff;
    while (count > 0) {
        if (!(inp(port) & 0x80)) {
            --port;
            if (inp(port) == 0xfe)
                return 0;
            ++port;
        }
        --count;
    }
    return -2;
}

int lot7p_probe_music_backend_1(int address)
{
    int status;
    int attempts;
    const char *delay = lot7p_command_line_option_value(lot7p_mpu_delay_option);
    if (delay)
        lot7p_mpu_delay = (unsigned)lot7p_ascii_to_integer((const unsigned char *)delay);
    lot7p_mpu_port = address;
    attempts = 4;
    while (attempts > 0) {
        status = lot7p_mpu_reset();
        if (status == 0)
            return lot7p_mpu_uart();
        --attempts;
    }
    return status;
}

void lot7p_mpu_send(int);

/* The first four three-byte callbacks preserve the final data argument
   in EBX across both writes. Keeping the register visible here prevents
   Watcom from sharing those tails with the pitch bend fall-through. */
int mpu_bx(int);
#pragma aux mpu_bx = parm [ebx] value [ebx] modify exact []

/* Note off, note on, poly pressure, control, program, channel pressure and pitch. */
void lot7p_music1_slot0(int channel, int key, int velocity)
{
    lot7p_mpu_send(0x80 | channel);
    lot7p_mpu_send(key);
    lot7p_mpu_send(mpu_bx(velocity));
}

void lot7p_music1_slot1(int channel, int key, int velocity)
{
    lot7p_mpu_send(0x90 | channel);
    lot7p_mpu_send(key);
    lot7p_mpu_send(mpu_bx(velocity));
}

void lot7p_music1_slot2(int channel, int key, int pressure)
{
    lot7p_mpu_send(0xa0 | channel);
    lot7p_mpu_send(key);
    lot7p_mpu_send(mpu_bx(pressure));
}

void lot7p_music1_slot3(int channel, int number, int value)
{
    lot7p_mpu_send(0xb0 | channel);
    lot7p_mpu_send(number);
    lot7p_mpu_send(mpu_bx(value));
}

void lot7p_music1_slot4(int channel, int program)
{
    lot7p_mpu_send(0xc0 | channel);
    lot7p_mpu_send(program);
}

void lot7p_music1_slot5(int channel, int pressure)
{
    lot7p_mpu_send(0xd0 | channel);
    lot7p_mpu_send(pressure);
}

void lot7p_music1_slot6(int channel, int low, int high)
{
    lot7p_mpu_send(0xe0 | channel);
    lot7p_mpu_send(low);
    lot7p_mpu_send(high);
}

void lot7p_mpu_send(int data)
{
    unsigned port = lot7p_mpu_port + 1;
    unsigned count = lot7p_mpu_delay;
    while (count > 0) {
        if (!(inp(port) & 0x40))
            break;
        --count;
    }
    /* The original writes the byte even after a busy timeout. */
    outp(port - 1, data);
}
