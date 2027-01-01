#include <dos.h>
#include <conio.h>
#include <string.h>
#include "net.h"
#include "input.h"

#define UART_BAUD_BASE 115200
#define SERIAL_BUFFER_SIZE 1024
#ifdef RELEASE_SEPT
#define FLUSH_LIMIT 20
#define ChartoBuff CharToBuff
#else
#define FLUSH_LIMIT 100
#endif

extern short feebpackets;
#ifndef RELEASE_SEPT
extern short bSendBye, levelnew;
extern int nNetTime;
extern int DoTimeoutQuery(void);
#else
extern void DoTimeoutQuery(void);
#endif
extern short nComPorts[];
extern unsigned short nCommPort, nIRQ;
extern short bModemPlay, nConnectType;
#ifndef RELEASE_SEPT
extern short nHostNode;
#endif
#ifdef RELEASE_SEPT
extern short nBaud;
#else
extern int nBaud;
#endif
extern int baud_rate, nLocalPlayer;
extern unsigned int nNetMoves;
extern short Open_Serial(short port, short irq);
extern void bail2dos(const char *msg, ...);
extern int KB_KeyWaiting(void);
extern unsigned char KB_Getch(void);
extern int sprintf(char *dest, const char *fmt, ...);
short set_baud(int baud);
extern void MessageBox(const char *msg);
extern void DebugOut(const char *format, ...);
extern volatile unsigned char KB_KeyDown[128];
extern void KB_FlushKeyboardQueue(void);
extern void WaitTicks(int ticks);
void ChartoBuff(unsigned char ch);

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
extern unsigned char packet[10];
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
extern void exit(int status);
extern int kbhit(void);

#ifdef RELEASE_SEPT
void HangUp(void) {
}
#endif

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

/* Send the full command before clearing reply. The dial command uses the
 * same buffer for both arguments. The caller supplies room for each line. */
int SendModemString(const char *p, char *line) {
    char *reply = line;
    const char *command = p;
    int len;
    long timeout;
    int ch;

    for (len = strlen(command); len > 0; len--) {
        ChartoBuff(*p++);
    }
    ChartoBuff('\r');
    SendBuff();

    if (!strcmp(command, "ATS0=1")) {
        ModemStatusMessage("Waiting for call... (ESC to abort)");
        timeout = -1;
    } else if (!strncmp(command, "ATDT", 4)) {
        timeout = (long)((unsigned long)totalclock + 3600);
    } else {
        timeout = (long)((unsigned long)totalclock + 1200);
    }
    *line = 0;
    for (;;) {
        if (timeout > -1 && totalclock > timeout) {
            MessageBox("No response from modem");
            return 0;
        }
        if (KB_KeyDown[1]) {
            KB_KeyDown[1] = 0;
            KB_FlushKeyboardQueue();
            MessageBox("Modem session aborted");
            return -1;
        }
        ch = Serial_Read();
        if (ch > -1) {
            DebugOut("Received 0x%02x ('%c')\n", ch, ch < 32 ? '.' : ch);
            if (ch == '\n' || ch == '\r') {
                if (line == reply)
                    continue;
                if (!strncmp(reply, "AT", 2)) {
                    DebugOut("echo string '%s' received\n", reply);
                    line = reply;
                    continue;
                }
                WaitTicks(15);
                ClearSerialInbuf();
                if (timeout < 0 && strncmp(reply, "CONNECT", 7)) {
                    DebugOut("rejecting non-CONNECT message '%s'\n", reply);
                    line = reply;
                    continue;
                }
                DebugOut("returning string '%s'...\n", reply);
                return 1;
            }
            *line++ = ch;
            *line = 0;
        }
    }
}

/* On the direct connection the initial silence count arrives in ECX. */
int InitSerial(int quiet);
#pragma aux InitSerial parm [ecx] value [eax] modify exact [eax gs];

int InitSerial(int quiet) {
    char reply[200];
    int result;

    /* Configuration stores a one-based port number until the first open. */
    nCommPort = nComPorts[(short)nCommPort - 1];
#ifdef RELEASE_SEPT
    /* Both early register calls use net.h's DOS aliases. MonoOut exits
     * before reading its stack arguments with the original closed flag. */
    DebugOut("Opening serial port...\n");
    NetMono("Opening serial port...\n");
#endif
    if (!Open_Serial((short)nCommPort, (short)nIRQ))
        bail2dos("Can't open serial port!\n");

    baud_rate = nBaud;
    set_baud(baud_rate);
    set_configuration(3);
    if (!set_fifo(14)) {
        if (baud_rate > 9600) {
            EraseScreen(overscanindex);
            MessageBox("This port will not run faster than 9600 baud");
        }
        baud_rate = 9600;
        set_baud(baud_rate);
    }
    if (!bModemPlay) {
        nLocalPlayer = 0;
        RaiseDTR(1);
        WaitTicks(10);
        ModemStatusMessage("Waiting for player - ESC to abort");
        if (GetRegisters() & 16) {
            nLocalPlayer = 1;
        } else {
            nLocalPlayer = 0;
            for (;;) {
                if (KB_KeyWaiting() && (int)(signed char)KB_Getch() == 27) {
#ifdef RELEASE_SEPT
                    DebugOut("InitSerial(): ESC pressed, bailing\n");
#endif
abort:
                    Close_Serial();
                    return 0;
                }
                if (GetRegisters() & 16)
                    break;
            }
        }
    } else {
        WaitTicks(60);
        RaiseDTR(1);
        WaitTicks(30);
        Serial_Write('\r');
        WaitTicks(30);
        ClearSerialInbuf();
        DebugOut("Initializing modem...\n");
        ModemStatusMessage("Initializing modem...");
        quiet = 0;
        if (SendModemString("ATZ", reply) <= 0 || strcmp(reply, "OK"))
            goto abort;
        if (init_string && init_string[0]) {
            DebugOut("Sending init string...\n");
            if (SendModemString(init_string, reply) <= 0)
                goto abort;
        }
        nLocalPlayer = nConnectType;
        if (!nLocalPlayer) {
            sprintf(reply, "Dialing %s...", szPhoneNumber);
            ModemStatusMessage(reply);
            DebugOut(reply);
            sprintf(reply, "ATDT%s", szPhoneNumber);
            result = SendModemString(reply, reply);
            if (!result)
                goto abort;
            if (result < 0)
                goto abort;
            if (strncmp(reply, "CONNECT", 7)) {
                MessageBox(reply);
                goto abort;
            }
        } else if (SendModemString("ATS0=1", reply) <= 0) {
            goto abort;
        }
    }

    do {
        WaitTicks(10);
        if (Serial_Read() > -1) {
            ClearSerialInbuf();
            quiet = 0;
        } else {
            quiet = (int)((unsigned int)quiet + 1);
        }
    } while (quiet < 5);

    WaitTicks(30);
#ifdef RELEASE_SEPT
    DebugOut("InitSerial(): Contact made, I'm player %d\n", nLocalPlayer);
    NetMonoValue("InitSerial(): Contact made, I'm player %d\n", nLocalPlayer);
#endif
    ModemStatusMessage("Connection Established");
    nNetMoves = 0;
#ifndef RELEASE_SEPT
    nHostNode = 0;
#endif
    return 1;
}

#ifdef RELEASE_SEPT
extern void PushPacket(int val, int nBits);
extern int PopPacket(int nBits);
#else
/* Register contracts for Watcom's final partial byte and the descending
 * write index. Each value is returned unchanged without emitting code. */
extern int packetIndex(int);
#pragma aux packetIndex = "" parm nomemory [esi] value [esi] modify exact nomemory [];
extern unsigned char packetByte(unsigned char);
#pragma aux packetByte = "" parm nomemory [dl] value [dl] modify exact nomemory [];
extern unsigned int packetBits(unsigned int);
#pragma aux packetBits = "" parm nomemory [ebx] value [ebx] modify exact nomemory [];
extern int packetOffset(int);
#pragma aux packetOffset = "" parm nomemory [ecx] value [ecx] modify exact nomemory [];

/* Fields start at the low end of packet[9] and advance toward packet[0].
 * nBits is 1..32 and the field must fit in the remaining packet. */
int PopPacket(int nBits) {
    short shift;
    short room;
    short pos;
    unsigned int value = 0;
    short bits = 0;

    shift = nPacketShift & 7;
    room = 8 - shift;
    pos = 9 - (nPacketShift >> 3);
    nPacketShift += nBits;
    if (nBits >= (int)room) {
        value = packet[pos--] >> shift;
        bits = room;
        nBits -= room;
        shift = 0;
    }
    while (nBits >= 8) {
        value |= (unsigned int)packet[pos--] << bits;
        nBits -= 8;
        bits += 8;
    }
    if (nBits) {
        unsigned int byte = packet[packetOffset(pos)] >> shift;
        byte &= (1u << nBits) - 1;
        value |= packetBits(byte) << bits;
        bits += nBits;
    }
    return (int)(value << (32 - bits)) >> (32 - bits);
}

void PushPacket(int val, int nBits) {
    short shift = nPacketShift & 7;
    short room = 8 - shift;
    short pos = 9 - (nPacketShift >> 3);

    nPacketShift += nBits;
    if (nBits >= (int)room) {
        packet[pos--] |= (unsigned int)val << shift;
        val >>= room;
        nBits -= room;
        shift = 0;
    }
    while (nBits >= 8) {
        packet[packetIndex(pos--)] = val;
        val >>= 8;
        nBits -= 8;
    }
    if (nBits) {
        int index = packetIndex(pos);
        unsigned char byte = packet[index] | ((unsigned int)val << shift);
        packet[index] = packetByte(byte & ((1u << (shift + nBits)) - 1));
    }
}

#endif

void ResetPacket(void) {
    memset(packet, 0, 10);
    nPacketShift = 0;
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

#ifndef RELEASE_SEPT
unsigned char TweakChecksum(unsigned char value);
#define REMOTE sPlayerInput[!nLocalPlayer]

/* The original receive loop also shares PacketTest's return. This draft
 * preserves that owner for PopPacket. GetSerialMove stays uncounted. */
int GetSerialMove(void) {
    unsigned char *p;
    unsigned short sum;
    unsigned int n;
    int ch;
    int next;
    long timeout;
    unsigned short checksum;
    short fe, ff;

    memset(&REMOTE, 0, sizeof(REMOTE));
    ResetPacket();
    p = packet;
    n = 0;
    timeout = (long)((unsigned long)totalclock + 60);
    for (;;) {
        if (KB_KeyDown[1] && (!nNetMoves || (int)feebpackets >= 5)) {
            KB_KeyDown[1] = 0;
            AbortNetworkPlay();
            return -1;
        }
        ch = Serial_Read();
        if (ch == -1) {
            if (totalclock > timeout) {
                if ((int)++feebpackets >= 5 && !DoTimeoutQuery())
                    return -1;
                return 1;
            }
            continue;
        }
        if (!n && !ch)
            continue;
        timeout = (long)((unsigned long)totalclock + 60);
        *p++ = ch;
        if (++n >= 10)
            break;
    }

    checksum = packet[0];
    REMOTE.xvel = (int)((unsigned int)PopPacket(9) << 14);
    REMOTE.yvel = (int)((unsigned int)PopPacket(9) << 14);
    REMOTE.moveNumber = PopPacket(2) & 3;
    REMOTE.angle = PopPacket(5);
    REMOTE.buttonWord = PopPacket(16);
    REMOTE.nTarget = PopPacket(12);
    REMOTE.horizon = (unsigned int)PopPacket(6) << 2;
    REMOTE.nItem = PopPacket(3) - 1;
    REMOTE.frames = PopPacket(3) + 1;
    if (bSendBye)
        return 4;
    if ((int)checksum == 255) {
        p = packet;
        ff = 0;
        fe = 0;
        for (n = 0; n < 10; n++) {
            next = *p;
            if (next == 255)
                ff++;
            else if (next == 254)
                fe++;
            p++;
        }
        if ((int)ff > 5u)
            return 0;
        if ((int)fe > 5u) {
            LogoffPlayer((short)!nLocalPlayer);
            return -1;
        }
        WaitTicks(4);
        ClearSerialInbuf();
        return 2;
    }
    sum = GetChecksum(packet + 1, 9);
    sum &= 255;
    sum = TweakChecksum(sum);
    if (sum != checksum) {
        WaitTicks(3);
        ClearSerialInbuf();
        return 2;
    }
    if ((nNetMoves & 3) != REMOTE.moveNumber)
        return 3;
    if (!nNetMoves && nLocalPlayer) {
        levelnew = (short)(REMOTE.xvel >> 14);
        nNetTime = (REMOTE.yvel >> 14) * 1800;
        if (!nNetTime)
            nNetTime = -1;
    }
    return 4;
}
#endif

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

#ifdef RELEASE_SEPT
void IncreaseFeebCount(void) {
    if ((int)++feebpackets == 5)
        DoTimeoutQuery();
}
#endif
