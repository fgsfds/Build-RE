#ifndef RDH_TROPHIES_H
#define RDH_TROPHIES_H

#include "HUNT.H"

/* Restored from the original Deer RDH.EXE instructions. See docs/RDH.md. */
/* Watcom 10.5, /zp1. Scores and initials are stored in one 91-byte file. */
struct score_record {
    unsigned score;
    unsigned char initials[3], reserved[8];
};

struct score_table {
    unsigned best_5635, best_4945, best_6658, best_4260;
    struct score_record rank_one, rank_two, rank_three, rank_four, rank_five;
};

struct hit_record {
    short sprite, tile;
    long value, spare[3];
};

typedef char score_stride_check[sizeof(struct score_record) == 15 ? 1 : -1];
typedef char score_table_check[sizeof(struct score_table) == 91 ? 1 : -1];
typedef char hit_stride_check[sizeof(struct hit_record) == 20 ? 1 : -1];

extern struct score_table high_scores;
extern struct hit_record hits[20];

extern unsigned current_5635, current_4945, current_6658, current_4260, current_score;
extern unsigned count_5635, count_4945, new_rank, hit_count;
extern int rank_cursor, rank_clock, summary_tile;
extern unsigned char initials[3];

void copy_score_record(struct score_record *, struct score_record *);
#pragma aux copy_score_record modify exact [eax]
int has_trophy_hit(short);
#pragma aux has_trophy_hit modify exact [eax]
int is_trophy_eligible(unsigned, int);
#pragma aux is_trophy_eligible modify exact [eax]
int random_score_fraction(int, int);
#pragma aux random_score_fraction modify exact [eax edx]
void load_best_scores(void);
#pragma aux load_best_scores modify exact [eax]
void insert_high_score(void);
#pragma aux insert_high_score modify exact [eax]
void edit_score_initials(void);
#pragma aux edit_score_initials modify exact [eax]

extern const char score_file[], save_open_error[], save_write_error[], load_open_error[],
    load_read_error[];
int __cdecl open_scores(const char *, int, ...);
#pragma aux (__cdecl) open_scores modify exact [eax]
long seek_scores(int, long, int);
#pragma aux seek_scores modify exact [eax ebx edx]
int write_scores(int, void *, unsigned);
#pragma aux write_scores modify exact [eax ebx edx]
int read_scores(int, void *, unsigned);
#pragma aux read_scores modify exact [eax ebx edx]
int close_scores(int);
#pragma aux close_scores modify exact [eax]

extern char score_scratch[44], *score_text_buffer;
extern const char trophy_source[];
void __pascal debug_line(unsigned, unsigned);
#pragma aux (__pascal) debug_line modify exact [eax ebx ecx edx]
int __cdecl format_text(char *, const char *, ...);
#pragma aux (__cdecl) format_text modify exact [eax]
void draw_text(int, int, const char *, int);
#pragma aux draw_text modify exact [eax ebx ecx edx]

#endif
