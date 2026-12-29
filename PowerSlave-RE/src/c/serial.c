#include <dos.h>
#include <conio.h>

#define UART_BAUD_BASE 115200
#define SERIAL_BUFFER_SIZE 1024
#ifdef RELEASE_SEPT
#define FLUSH_LIMIT 20
#define ChartoBuff CharToBuff
#else
#define FLUSH_LIMIT 100
#endif

extern void *memset(void *dst, int c, unsigned int n);
extern unsigned int fread(void *ptr, unsigned int size, unsigned int n, void *fp);
extern unsigned int fwrite(const void *ptr, unsigned int size, unsigned int n, void *fp);
void Close_Serial(void);
extern void EraseScreen(short color);
extern int Query(int a, int b, ...);
extern int Serial_Read(void);
extern unsigned short set_fifo(unsigned char level);

extern short Open_Port;
extern short Open_Interrupt;
extern short bSlowPort;
extern long chpush;
extern volatile char *Ptrx_lock;
extern unsigned short *Ptrx_size;
extern unsigned char __far *Ptrx_buffer;
extern short bPortOpened;
extern short overscanindex;
extern unsigned char packet[];
extern int nPacketShift;
extern long totalclock;
extern char init_string[25];
extern char szPhoneNumber[25];
extern volatile char *Prec_lock;
extern unsigned short *Prec_end;
extern unsigned char __far *Prec_buffer;
extern short ser_start;
extern short char_ready;
void RaiseDTR(short val);
extern short bSerialPlay;
extern unsigned char old_int_mask;
extern unsigned short Orig_pm_ISR_sel;
extern unsigned long Orig_pm_ISR_off;
extern unsigned short Orig_rm_ISR_seg;
extern unsigned short Orig_rm_ISR_off;
extern unsigned short lowmem_seg;
extern int printf(const char *fmt, ...);
extern int RandomSize(short nBits);
extern int RandomBit(void);
extern void PushPacket(int val, int nBits);
extern int PopPacket(int nBits);
extern void exit(int status);
extern int kbhit(void);

/* One-based port index in the BIOS data area COM table. */
unsigned short port_exist(unsigned short port) {
    unsigned short __far *slot = (unsigned short *)(0x400 + 2 * (port - 1));
    return *slot;
}

void set_configuration(unsigned char val) {
    outp(Open_Port + 3, val);
}

int GetRegisters(void) {
    return (unsigned char)inp(Open_Port + 6);
}

void Unread_Serial(int ch) {
    chpush = ch;
}

void SendBuff(void) {
    *Ptrx_lock = 1;
    outp(Open_Port + 1, 3);
}

void SendHack(void) {
    int i;
    while (*Ptrx_lock) {
    }
    for (i = 0; i < 0xfe; i++) {
        if (i == 0x1b) {
            Ptrx_buffer[i] = 0x1c;
        } else {
            Ptrx_buffer[i] = (unsigned char)i;
        }
    }
    *Ptrx_size = 0xfe;
    *Ptrx_lock = 1;
    outp(Open_Port + 1, 3);
}

void Serial_Write(unsigned char ch) {
    while ((inp(Open_Port + 5) & 0x20) == 0) {
    }
    _disable();
    outp(Open_Port, ch);
    _enable();
}

void ClearSerialInbuf(void) {
    int i = 0;
    while (Serial_Read() > -1) {
        i++;
        if (i > FLUSH_LIMIT) {
            break;
        }
    }
}

void UnInitSerial(void) {
#ifdef RELEASE_SEPT
    Close_Serial();
    set_fifo(0);
#else
    if (bPortOpened != 0) {
        Close_Serial();
        set_fifo(0);
        bPortOpened = 0;
    }
#endif
}

void ModemStatusMessage(const char *msg) {
    EraseScreen(overscanindex);
    Query(1, 0, msg);
}

void ResetPacket(void) {
    memset(packet, 0, 10);
    nPacketShift = 0;
}

void ClearBlock(void) {
    while (Serial_Read() != 0) {
    }
}

int WaitForACK(void) {
    long timeout = totalclock + 0x3c;
    while (1) {
        int ch = Serial_Read();
        if (ch == -1) {
            if (totalclock > timeout) {
                return 1;
            }
        } else if (ch == 0x8f) {
            return 4;
        }
    }
}

void WriteSerialSettings(void *fp) {
    fwrite(init_string, 1, 0x19, fp);
    fwrite(szPhoneNumber, 1, 0x19, fp);
    fwrite(&Open_Port, 1, 2, fp);
    fwrite(&Open_Interrupt, 1, 2, fp);
    fread(&bSlowPort, 1, 2, fp);
}

void InitSerialSettings(void) {
    memset(szPhoneNumber, 0, 0x19);
    memset(init_string, 0, 0x19);
    Open_Port = 0x2f8;
    Open_Interrupt = 3;
    bSlowPort = 1;
}

void ReadSerialSettings(void *fp) {
    int n;
    InitSerialSettings();
    n = fread(init_string, 1, 0x19, fp);
    if (n != 0x19) {
        init_string[0] = 0;
        return;
    }
    fread(szPhoneNumber, 1, n, fp);
    fread(&Open_Port, 1, 2, fp);
    fread(&Open_Interrupt, 1, 2, fp);
    fread(&bSlowPort, 1, 2, fp);
}

/* Both paths include the last byte in the nonempty ring. */
int CharsInBuffer(void) {
    unsigned short end = *Prec_end;
    if (end != ser_start) {
        if (end < ser_start)
            return SERIAL_BUFFER_SIZE - ser_start + end + 1;
        return end - ser_start + 1;
    }
    return 0;
}

int Serial_Peek(void) {
    int pos;
    while (*Prec_lock) {
    }
    if (*Prec_end != ser_start) {
        pos = ser_start + 1;
        if (pos > SERIAL_BUFFER_SIZE - 1) {
            pos = 0;
        }
        return Prec_buffer[pos];
    }
    return 0;
}

void PacketTest(void) {
    int i;
    int count = 0;
    int vals[15];

    do {
        printf("testing... (%d)\n", count++);
        ResetPacket();
        for (i = 1; i <= 10; i++) {
            vals[i] = RandomSize((short)i);
            if (RandomBit()) {
                vals[i] = -vals[i];
            }
            PushPacket(vals[i], i + 1);
        }
        nPacketShift = 0;
        for (i = 1; i < 10; i++) {
            if (PopPacket(i + 1) != vals[i]) {
                exit(0);
            }
        }
    } while (!kbhit());
}

int Serial_Read(void) {
    unsigned char ch;
    if (chpush != -1) {
        ch = chpush;
        chpush = -1;
        return ch;
    }
    while (*Prec_lock) {
    }
    if ((int)*Prec_end != (int)ser_start) {
        if ((int)++ser_start > SERIAL_BUFFER_SIZE - 1) {
            ser_start = 0;
        }
        ch = Prec_buffer[ser_start];
        if (char_ready > 0) {
            --char_ready;
        }
        return ch;
    }
    return -1;
}

void ChartoBuff(unsigned char ch) {
    while (*Ptrx_lock) {
    }
    Ptrx_buffer[*Ptrx_size] = ch;
    (*Ptrx_size)++;
    if ((int)*Ptrx_size == SERIAL_BUFFER_SIZE) {
        SendBuff();
    }
}

/* The UART divisor latch is a word. Arithmetic uses signed int. */
short set_baud(int baud) {
    int div;
    unsigned char old;
    if (baud == 0) {
        return 0;
    }
    div = (unsigned short)(UART_BAUD_BASE / baud);
    _disable();
    old = inp(Open_Port + 3);
    outp(Open_Port + 3, old | 0x80);
    outp(Open_Port, div & 0xff);
    outp(Open_Port + 1, (div >> 8) & 0xff);
    outp(Open_Port + 3, old);
    _enable();
    return 1;
}

int get_baud(void) {
    unsigned char old;
    int div;
    _disable();
    old = inp(Open_Port + 3);
    outp(Open_Port + 3, old | 0x80);
    div = (inp(Open_Port + 1) << 8) | inp(Open_Port);
    outp(Open_Port + 3, old);
    _enable();
    return UART_BAUD_BASE / div;
}

void Close_Serial(void) {
    union REGS regs;
    if (bSerialPlay) {
        RaiseDTR(0);
    }
    outp(Open_Port + 4, 0);
    outp(Open_Port + 1, 0);
    outp(0x21, old_int_mask);
    regs.x.eax = 0x205;
    regs.x.ebx = Open_Interrupt + 8;
    regs.x.ecx = Orig_pm_ISR_sel;
    regs.x.edx = Orig_pm_ISR_off;
    int386(0x31, &regs, &regs);
    regs.x.eax = 0x201;
    regs.x.ebx = Open_Interrupt + 8;
    regs.x.ecx = Orig_rm_ISR_seg;
    regs.x.edx = Orig_rm_ISR_off;
    int386(0x31, &regs, &regs);
    regs.x.eax = 0x101;
    regs.x.edx = lowmem_seg;
    int386(0x31, &regs, &regs);
}

/* Probe FIFO support before selecting a receive trigger level. */
unsigned short set_fifo(unsigned char level) {
    int control;
    unsigned short status;

    switch (level) {
    case 1:  control = 1;    break;
    case 4:  control = 0x41; break;
    case 8:  control = 0x81; break;
    case 14: control = 0xc1; break;
    default: control = 0;    break;
    }
    outp(Open_Port + 2, 0xc1);
    status = inp(Open_Port + 2) & 0xc0;
    if ((int)status != 0) {
        outp(Open_Port + 2, control);
        return level;
    }
    outp(Open_Port + 2, 0);
    return 0;
}

unsigned char TweakChecksum(unsigned char value) {
    if ((int)value == 255) {
        return value - 1;
    }
    if ((int)value < 2) {
        value += 2;
    }
    return value;
}

void RaiseDTR(short val) {
#ifndef RELEASE_SEPT
    if (!bPortOpened)
        return;
#endif
    if (val) {
        outp(Open_Port + 4, inp(Open_Port + 4) | 1);
        outp(Open_Port + 4, inp(Open_Port + 4) | 2);
    } else {
        outp(Open_Port + 4, inp(Open_Port + 4) & ~1);
        outp(Open_Port + 4, inp(Open_Port + 4) & ~2);
    }
}
