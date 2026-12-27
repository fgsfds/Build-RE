#include <dos.h>
#include <conio.h>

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
extern void RaiseDTR(int val);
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
        if (i > 0x64) {
            break;
        }
    }
}

void UnInitSerial(void) {
    if (bPortOpened != 0) {
        Close_Serial();
        set_fifo(0);
        bPortOpened = 0;
    }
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

int CharsInBuffer(void) {
    unsigned short end = *Prec_end;
    if (end == ser_start) {
        return 0;
    }
    if (end < ser_start) {
        return (1024 - ser_start + end) + 1;
    }
    return (end - ser_start) + 1;
}

int Serial_Peek(void) {
    int pos;
    while (*Prec_lock) {
    }
    if (*Prec_end != ser_start) {
        pos = ser_start + 1;
        if (pos > 0x3ff) {
            pos = 0;
        }
        return Prec_buffer[pos];
    }
    return 0;
}

void ChartoBuff(unsigned char ch) {
    while (*Ptrx_lock) {
    }
    Ptrx_buffer[*Ptrx_size] = ch;
    (*Ptrx_size)++;
    if (*Ptrx_size == 0x400) {
        SendBuff();
    }
}

int set_baud(int baud) {
    unsigned short div;
    unsigned char old;
    if (baud == 0) {
        return 0;
    }
    div = (unsigned short)(0x1c200 / baud);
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
    unsigned int div;
    _disable();
    old = inp(Open_Port + 3);
    outp(Open_Port + 3, old | 0x80);
    div = (inp(Open_Port + 1) << 8) | inp(Open_Port);
    outp(Open_Port + 3, old);
    _enable();
    return 0x1c200 / div;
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
