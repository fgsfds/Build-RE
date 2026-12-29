/* The actor-frame debug path passes the signed player number in AX.
 * Each field has its own relocation in both releases. Successive
 * player records are 1,014 bytes apart, sector records are 40. */
#pragma pack(2)
typedef struct LongField { long value; unsigned char rest[1010]; } LongField;
typedef struct ShortField { short value; unsigned char rest[1012]; } ShortField;
typedef struct ByteField { unsigned char value; unsigned char rest[1013]; } ByteField;
#pragma pack()
typedef char LongStrideCheck[sizeof(LongField) == 1014 ? 1 : -1];
typedef char ShortStrideCheck[sizeof(ShortField) == 1014 ? 1 : -1];
typedef char ByteStrideCheck[sizeof(ByteField) == 1014 ? 1 : -1];
typedef struct SectorTag { short lotag; unsigned char tail[38]; } SectorTag;
typedef char SectorStrideCheck[sizeof(SectorTag) == 40 ? 1 : -1];

extern LongField player_x[], player_y[], player_z[], player_z_velocity[];
extern ShortField player_angle[], player_sector[], player_aim_mode[], player_lfw[], player_thold[];
extern ByteField player_on_ground[];
extern SectorTag sector_lotag[];
extern int hud_mode, participant_count;
extern unsigned random_seed;
extern char debug_text[];
extern const char fmt_x[], fmt_y[], fmt_z[], fmt_a[], fmt_zv[], fmt_og[];
extern const char fmt_am[], fmt_lfw[], fmt_sectl[], fmt_seed[], fmt_thold[];

extern int format_text(char *, const char *, ...);
#pragma aux format_text parm caller [] modify exact [eax];
extern void draw_text(int, int, int, int, const char *, char);
#pragma aux draw_text parm [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx];

/* These identities and argument constraints emit no instructions.
 * At the first format call, keep the sign-extended index in EAX and
 * the row origin in DX through the X load. Watcom then uses EBP for
 * the X vararg. Each draw gets explicit color and shade values. */
extern short finish_index(int, short);
#pragma aux finish_index = parm [eax] [dx] value [dx] modify exact [ebx ecx esi];
extern long in_eax(long);
#pragma aux in_eax = parm [eax] value [eax] modify exact [];
extern long in_ebx(long);
#pragma aux in_ebx = parm [ebx] value [ebx] modify exact [];
extern long in_ecx(long);
#pragma aux in_ecx = parm [ecx] value [ecx] modify exact [];
extern long in_edx(long);
#pragma aux in_edx = parm [edx] value [edx] modify exact [];

#define draw_row(y) \
    draw_text(250, (y), 31, -1, (in_ecx(-1), in_ebx(31), debug_text), 1)

void display_player_debug(short player)
{
    int mode = in_ebx(hud_mode);
    short offset = 0;
    long x;
    int index, row;

    if (mode != 1) {
        int count = in_ecx(participant_count);
        if (count > 1 && count < 5) offset = 8;
        else if (participant_count > 4) offset = 16;
    }

    index = (int)in_eax((long)player);
    x = player_x[index].value;
    offset = finish_index(index, offset);
    format_text(debug_text, fmt_x, x);
    in_ecx(-1);
    in_ebx(31);
    draw_text(250, (int)offset, 31, -1,
              (row = (int)offset, debug_text), 1);

    format_text(debug_text, fmt_y, in_eax(player_y[index].value));
    draw_row(row + 7);
    format_text(debug_text, fmt_z, in_edx(player_z[index].value));
    draw_row(row + 14);
    format_text(debug_text, fmt_a, (long)player_angle[index].value);
    draw_text(250, (in_eax(250), in_edx(row + 21)), 31, -1,
              (in_ecx(-1), in_ebx(31), debug_text), 1);
    format_text(debug_text, fmt_zv, in_ebx(player_z_velocity[index].value));
    draw_text(250, row + 28, in_ebx(31), -1,
              (in_ecx(-1), in_edx(row + 28), debug_text), 1);

    format_text(debug_text, fmt_og, (long)player_on_ground[index].value);
    draw_row(row + 35);
    format_text(debug_text, fmt_am, (long)player_aim_mode[index].value);
    draw_row(row + 43);
    format_text(debug_text, fmt_lfw, (long)player_lfw[index].value);
    draw_row(row + 50);
    /* SECTL is the signed tag at sector + 34. Preserve the flat
     * address calculation even for a negative sector number. */
    format_text(debug_text, fmt_sectl,
                (long)*(short *)((unsigned)sector_lotag +
                    (unsigned)player_sector[index].value * sizeof(SectorTag)));
    draw_row(row + 57);
    format_text(debug_text, fmt_seed, in_ecx((long)random_seed));
    draw_text(250, row + 64, 31, in_ecx(-1),
              (in_ebx(31), in_edx(row + 64), debug_text), 1);
    format_text(debug_text, fmt_thold, (long)player_thold[index].value);
    draw_row(row + 71);
}
