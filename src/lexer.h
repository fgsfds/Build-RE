#ifndef RDH_LEXER_H
#define RDH_LEXER_H

/* The three CON filenames follow the searchable words in the same table. */
#define NUMKEYWORDS 147
extern const char *con_keywords[NUMKEYWORDS + 3];
extern const unsigned char character_class[257];
extern char *text_cursor, *labels, token_buffer[2048];
extern int label_count;
extern short line_number;

unsigned char is_alt_token(unsigned char);
#pragma aux is_alt_token parm [eax] value [al] modify exact [eax]
unsigned char is_special(unsigned char);
#pragma aux is_special parm [eax] value [al] modify exact [eax]
int compare_text(const char *, const char *);
#pragma aux compare_text modify exact [eax]

#endif
