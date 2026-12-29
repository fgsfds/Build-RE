/* EPB launcher files and menu resources. The two eight-player rosters
 * in game.dat use unaligned 32-bit fields. Preserve each individual
 * read in file order, including the swapped third and fourth values. */
#pragma pack(push, 1)
struct RosterEntry {
    char name[51];
    long values[5];
};
#pragma pack(pop)

typedef char entry_size[sizeof(struct RosterEntry) == 71 ? 1 : -1];

extern long game_mode, match_data[3];
extern struct RosterEntry home_roster[8], away_roster[8];
extern long results[5];
extern char result_file[], write_mode[], game_file[];

struct File;
extern struct File *fopen(const char *, const char *);
extern unsigned fwrite(const void *, unsigned, unsigned, struct File *);
extern int fclose(struct File *);
extern int krand(void);
extern long kopen4load(char *, char);
extern long kread(long, void *, long);
extern void kclose(long);

/* Watcom DOS ABI. If opening the file succeeds, return the incoming
 * EDI value, even on a short write. The only direct caller ignores EAX.
 * This register declaration emits no instructions. */
extern int incoming_result(void);
#pragma aux incoming_result = value [edi] modify exact [];

/* return.dat receives twenty bytes when all writes succeed.
 * The update applies its bonus before testing the game mode and scales
 * the second match value even if opening the file subsequently fails. */
int save_results(void)
{
    struct File *stream;
    int result = incoming_result();

#ifdef GAME_UPDATE
    results[0] += 250ul;
#endif
    if (game_mode == 0 || game_mode == 1)
        result = 1;
    else {
#ifdef GAME_UPDATE
        match_data[1] /= 20;
#endif
        stream = fopen(result_file, write_mode);
        if (stream == 0)
            result = -1;
        else {
#ifdef GAME_UPDATE
            fwrite(results, 1, 12, stream);
            fwrite(&match_data[1], 1, 4, stream);
            match_data[2] &= krand();
            fwrite(&match_data[2], 1, 4, stream);
#else
            fwrite(results, 1, 20, stream);
#endif
            fclose(stream);
        }
    }
    return result;
}

#define READ_ENTRY(file, p)                                                                        \
    do {                                                                                           \
        kread(file, p->name, 51);                                                                  \
        kread(file, &p->values[0], 4);                                                             \
        kread(file, &p->values[1], 4);                                                             \
        kread(file, &p->values[3], 4);                                                             \
        kread(file, &p->values[2], 4);                                                             \
        kread(file, &p->values[4], 4);                                                             \
    } while (0)

/* A failed open stops the operation. After a short read the rest of
 * the buffer keeps its previous contents. */
int read_game_data(void)
{
    long file, i;
    struct RosterEntry *p;

    file = kopen4load(game_file, 0);
    if (file == -1)
        return -1;
    kread(file, &game_mode, 4);

    i = 0;
    do {
        p = &home_roster[i];
        READ_ENTRY(file, p);
    } while (++i < 8);

    i = 0;
    do {
        p = &away_roster[i];
        READ_ENTRY(file, p);
    } while (++i < 8);

    kread(file, &match_data[0], 4);
    kread(file, &match_data[1], 4);
    kread(file, &match_data[2], 4);
    kclose(file);
#ifdef GAME_UPDATE
    if (match_data[1] < 50)
        match_data[1] *= 20ul;
#endif
    return 1;
}

extern char mtext_file[], mtext_colors[768];
extern char mmain_file[], mmain_colors[768];
extern char mdepot_file[], mdepot_colors[768];
extern char mroster_file[], mroster_colors[768];
extern char cexc68_file[], cexc68_colors[768];
extern char cp86_file[], cp86_colors[768];
extern char cpgp_file[], cpgp_colors[768];
extern char cvm68_file[], cvm68_colors[768];
extern char quit_file[], quit_colors[768];
extern char mpaint_file[], mpaint_colors[768];
extern char mair_file[], mair_colors[768];

/* The destinations of these eleven 256-colour palettes vary by
 * release. Each binding names a distinct 768-byte buffer. */
#define READ_PALETTE(name)                                                                         \
    do {                                                                                           \
        long file = kopen4load(name##_file, 0);                                                    \
        if (file == -1)                                                                            \
            return -1;                                                                             \
        kread(file, name##_colors, 768);                                                           \
        kclose(file);                                                                              \
    } while (0)

int read_menu_palettes(void)
{
    READ_PALETTE(mtext);
    READ_PALETTE(mmain);
    READ_PALETTE(mdepot);
    READ_PALETTE(mroster);
    READ_PALETTE(cexc68);
    READ_PALETTE(cp86);
    READ_PALETTE(cpgp);
    READ_PALETTE(cvm68);
    READ_PALETTE(quit);
    READ_PALETTE(mpaint);
    READ_PALETTE(mair);
    return 1;
}
