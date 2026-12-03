#include <dos.h>
#include <conio.h>

extern void *memset(void *dst, int c, unsigned int n);
extern unsigned int fread(void *ptr, unsigned int size, unsigned int n, void *fp);
extern unsigned int fwrite(const void *ptr, unsigned int size, unsigned int n, void *fp);
extern void Close_Serial(void);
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
