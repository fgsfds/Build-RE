/*
 * Adapted from NBlood/Redneck-Rampage-RE gamedef1.c, CON command parser.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/gamedef1.c
 */

#include "LEXER.H"
#include "SOUNDTBL.H"
#include "USERDEFS.H"

#define NUMOFFIRSTTIMEACTIVE 192
#define RA13_WEAPON 13
#define RA14_WEAPON 14
#define RA16_WEAPON 16

extern unsigned char warning, loadfromgrouponly, checking_ifelse;
extern short total_lines, num_squigilly_brackets;
extern int *parsing_actor, parsing_state, last_used_size;
extern char *last_used_text;
extern char betaname[], music_fn[4][11][13], env_music_fn[11][13];
extern char volume_names[5][33], skill_names[5][33], level_names[35][33],
    level_file_names[35][128];
extern int partime[35], designertime[35];
extern char fta_quotes[192][64];
extern unsigned char actortype[4096];
extern int *actorscrptr[4096];
extern int impact_damage, max_player_health, max_armour_amount, respawnactortime,
    respawnitemtime, rdnkfriction, gc;
extern int rpgblastradius, pipebombblastradius, shrinkerblastradius, powderkegblastradius,
    morterblastradius, bouncemineblastradius, seenineblastradius;
extern int max_ammo_amount[17], numfreezebounces;
extern unsigned char camerashitable, freezerhurtowner, lasermode;
extern short spriteqamount;
extern const char source_name[];

int toupper(int);
#pragma aux toupper modify exact [eax]
int puts(const char *);
#pragma aux puts modify exact [eax]
int kopen4load(const char *,int);
#pragma aux kopen4load modify exact [eax]
int kfilelength(int);
#pragma aux kfilelength modify exact [eax]
int kread(int,void *,int);
#pragma aux kread modify exact [eax ebx edx]
void kclose(int);
#pragma aux kclose modify exact [eax]
char parsecommand(void);
#pragma aux parsecommand modify exact [eax]
void __pascal debug_line(unsigned,unsigned);
#pragma aux (__pascal) debug_line modify exact [eax ebx ecx edx]
int __cdecl printf(const char *,...);
/* The 0x5ac04 wrapper preserves EBX/EDX; its 0x62aa0 callee preserves
 * ECX/ESI/EDI/EBP. Only EAX changes across this cdecl wrapper. */
#pragma aux (__cdecl) printf modify exact [eax]
extern const char text_1fd8[];
extern const char text_2004[];
extern const char text_2034[];
extern const char text_205c[];
extern const char text_208c[];
extern const char text_20c8[];
extern const char text_2104[];
extern const char text_2134[];
extern const char text_216c[];
extern const char text_219c[];
extern const char text_21d0[];
extern const char text_21f8[];
extern const char text_220c[];
extern const char text_223c[];
extern const char text_226c[];
extern const char text_229c[];
extern const char text_22d0[];
extern const char text_2300[];
extern const char text_2330[];
extern const char text_2364[];
extern const char text_2398[];
extern const char text_23d0[];
extern const char text_23fc[];
extern const char text_2440[];
extern const char text_2484[];
extern const char text_24cc[];
extern const char text_2510[];
extern const char text_2550[];
extern const char text_258c[];
extern const char text_25bc[];
extern const char text_2600[];
extern const char text_263c[];
/* Deer command parser: 147 keywords, include/state/actor definitions,
 * conditional fixups, metadata declarations and 34 startup settings.
 * The two compiler dispatch tables occupy the preceding 728 bytes.
 * translate_word returns an int. Only the low byte selects a case.
 */
char parsecommand(void)
{
    long i, j, k, *tempscrptr;
    char done, *origtptr, temp_ifelse_check, tw;
    short temp_line_number;
    int fp;

    if( script_error > 12 || ( *text_cursor == '\0' ) || ( *(text_cursor+1) == '\0' ) ) return 1;

    tw = (char)translate_word();

    switch(tw)
    {
        default:
        case -1:
            return 0; //End
        case 39:      //Rem endrem
            script_cursor--;
            j = line_number;
            do
            {
                text_cursor++;
                if(*text_cursor == 0x0a) line_number++;
                if( *text_cursor == 0 )
                {
                    debug_line((unsigned)source_name,0x1e6);printf(text_1fd8,j,labels+(label_count<<6));
                    script_error++;
                    return 0;
                }
            }
            while( *text_cursor != '*' || *(text_cursor+1) != '/' );
            text_cursor+=2;
            return 0;
        case 17:
            if( parsing_actor == 0 && parsing_state == 0 )
            {
                get_label();
                script_cursor--;
                label_codes[label_count] = (long) script_cursor;
                label_count++;

                parsing_state = 1;

                return 0;
            }

            get_label();

            for(i=0;i<NUMKEYWORDS;i++)
                if( compare_text( labels+(label_count<<6),con_keywords[i]) == 0 )
                {
                    script_error++;
                    debug_line((unsigned)source_name,0x201);printf(text_2004,line_number,labels+(label_count<<6));
                    return 0;
                }

            for(j=0;j<label_count;j++)
            {
                if( compare_text(labels+(j<<6),labels+(label_count<<6)) == 0 )
                {
                    *script_cursor = label_codes[j];
                    break;
                }
            }

            if(j==label_count)
            {
                debug_line((unsigned)source_name,0x210);printf(text_2034,line_number,labels+(label_count<<6));
                script_error++;
            }
            script_cursor++;
            return 0;

        case 15:
        case 92:
        case 87:
        case 89:
        case 93:
            translate_number();
            return 0;

        case 18:
            if( parsing_state == 0 )
            {
                debug_line((unsigned)source_name,0x221);printf(text_205c,line_number);
                script_error++;
            }
//            else
            {
                if( num_squigilly_brackets > 0 )
                {
                    debug_line((unsigned)source_name,0x228);printf(text_208c,line_number);
                    script_error++;
                }
                if( num_squigilly_brackets < 0 )
                {
                    debug_line((unsigned)source_name,0x22d);printf(text_20c8,line_number);
                    script_error++;
                }
                parsing_state = 0;
            }
            return 0;
        case 19:
            get_label();
            // Check to see it's already defined

            for(i=0;i<NUMKEYWORDS;i++)
                if( compare_text( labels+(label_count<<6),con_keywords[i]) == 0 )
                {
                    script_error++;
                    debug_line((unsigned)source_name,0x23b);printf(text_2104,line_number,labels+(label_count<<6));
                    return 0;
                }

            for(i=0;i<label_count;i++)
            {
                if( compare_text(labels+(label_count<<6),labels+(i<<6)) == 0 )
                {
                    warning++;
                    debug_line((unsigned)source_name,0x244);printf(text_2134,line_number,labels+(label_count<<6));
                    break;
                }
            }

            translate_number();
            if(i == label_count)
                label_codes[label_count++] = *(script_cursor-1);
            script_cursor -= 2;
            return 0;
        case 14:

            for(j = 0;j < 4;j++)
            {
                if( keyword() == -1 )
                    translate_number();
                else break;
            }

            while(j < 4)
            {
                *script_cursor = 0;
                script_cursor++;
                j++;
            }
            return 0;

        case 32:
            if( parsing_actor || parsing_state )
            {
                translate_number();

                j = 0;
                while(keyword() == -1)
                {
                    translate_number();
                    script_cursor--;
                    j |= *script_cursor;
                }
                *script_cursor = j;
                script_cursor++;
            }
            else
            {
                script_cursor--;
                get_label();
                // Check to see it's already defined

                for(i=0;i<NUMKEYWORDS;i++)
                    if( compare_text( labels+(label_count<<6),con_keywords[i]) == 0 )
                {
                    script_error++;
                    debug_line((unsigned)source_name,0x278);printf(text_216c,line_number,labels+(label_count<<6));
                    return 0;
                }

                for(i=0;i<label_count;i++)
                    if( compare_text(labels+(label_count<<6),labels+(i<<6)) == 0 )
                    {
                        warning++;
                        debug_line((unsigned)source_name,0x280);printf(text_219c,line_number,labels+(label_count<<6));
                        break;
                    }
                if(i == label_count)
                    label_codes[label_count++] = (long) script_cursor;
                for(j=0;j<2;j++)
                {
                    if(keyword() >= 0) break;
                    translate_number();
                }
                for(k=j;k<2;k++)
                {
                    *script_cursor = 0;
                    script_cursor++;
                }
            }
            return 0;

        case 54:
            {
                script_cursor--;
                translate_number(); // Volume Number (0/4)
                script_cursor--;

                k = *script_cursor-1;

                if(k >= 0) // if it's background music
                {
                    i = 0;
                    while(keyword() == -1)
                    {
                        while( is_alt_token(*text_cursor) == 0 )
                        {
                            if(*text_cursor == 0x0a) line_number++;
                            text_cursor++;
                            if( *text_cursor == 0 ) break;
                        }
                        j = 0;
                        while( is_alt_token(*(text_cursor+j)) )
                        {
                            music_fn[k][i][j] = text_cursor[j];
                            j++;
                        }
                        music_fn[k][i][j] = '\0';
                        text_cursor += j;
                        if(i > 9) break;
                        i++;
                    }
                }
                else
                {
                    i = 0;
                    while(keyword() == -1)
                    {
                        while( is_alt_token(*text_cursor) == 0 )
                        {
                            if(*text_cursor == 0x0a) line_number++;
                            text_cursor++;
                            if( *text_cursor == 0 ) break;
                        }
                        j = 0;
                        while( is_alt_token(*(text_cursor+j)) )
                        {
                            env_music_fn[i][j] = text_cursor[j];
                            j++;
                        }
                        env_music_fn[i][j] = '\0';

                        text_cursor += j;
                        if(i > 9) break;
                        i++;
                    }
                }
            }
            return 0;
        case 55:
            script_cursor--;
            while( is_alt_token(*text_cursor) == 0 )
            {
                if(*text_cursor == 0x0a) line_number++;
                text_cursor++;
                if( *text_cursor == 0 ) break;
            }
            j = 0;
            while( is_alt_token(*text_cursor) )
            {
                token_buffer[j] = *(text_cursor++);
                j++;
            }
            token_buffer[j] = '\0';

            fp = kopen4load(token_buffer,loadfromgrouponly);
            if(fp == 0)
            {
                script_error++;
                debug_line((unsigned)source_name,0x2e0);printf(text_21d0,line_number,labels+(label_count<<6));
                return 0;
            }

            j = kfilelength(fp);

            debug_line((unsigned)source_name,0x2e6);printf(text_21f8,token_buffer);

            temp_line_number = line_number;
            line_number = 1;
            temp_ifelse_check = checking_ifelse;
            checking_ifelse = 0;
            origtptr = text_cursor;
            text_cursor = last_used_text+last_used_size;

            *(text_cursor+j) = 0;

            kread(fp,(char *)text_cursor,j);
            kclose(fp);

            do
                done = parsecommand();
            while( done == 0 );

            text_cursor = origtptr;
            total_lines += line_number;
            line_number = temp_line_number;
            checking_ifelse = temp_ifelse_check;

            return 0;
        case 24:
            if( parsing_actor || parsing_state )
                translate_number();
            else
            {
                script_cursor--;
                get_label();

                for(i=0;i<NUMKEYWORDS;i++)
                    if( compare_text( labels+(label_count<<6),con_keywords[i]) == 0 )
                    {
                        script_error++;
                        debug_line((unsigned)source_name,0x30b);printf(text_220c,line_number,labels+(label_count<<6));
                        return 0;
                    }

                for(i=0;i<label_count;i++)
                    if( compare_text(labels+(label_count<<6),labels+(i<<6)) == 0 )
                    {
                        warning++;
                        debug_line((unsigned)source_name,0x313);printf(text_223c,line_number,labels+(label_count<<6));
                        break;
                    }

                if(i == label_count)
                    label_codes[label_count++] = (long) script_cursor;

                for(j=0;j<3;j++)
                {
                    if(keyword() >= 0) break;
                    if(j == 2)
                    {
                        k = 0;
                        while(keyword() == -1)
                        {
                            translate_number();
                            script_cursor--;
                            k |= *script_cursor;
                        }
                        *script_cursor = k;
                        script_cursor++;
                        return 0;
                    }
                    else translate_number();
                }
                for(k=j;k<3;k++)
                {
                    *script_cursor = 0;
                    script_cursor++;
                }
            }
            return 0;

        case 7:
            if( parsing_actor || parsing_state )
                translate_number();
            else
            {
                script_cursor--;
                get_label();
                // Check to see it's already defined

                for(i=0;i<NUMKEYWORDS;i++)
                    if( compare_text( labels+(label_count<<6),con_keywords[i]) == 0 )
                    {
                        script_error++;
                        debug_line((unsigned)source_name,0x341);printf(text_226c,line_number,labels+(label_count<<6));
                        return 0;
                    }

                for(i=0;i<label_count;i++)
                    if( compare_text(labels+(label_count<<6),labels+(i<<6)) == 0 )
                    {
                        warning++;
                        debug_line((unsigned)source_name,0x349);printf(text_229c,line_number,labels+(label_count<<6));
                        break;
                    }

                if(i == label_count)
                    label_codes[label_count++] = (long) script_cursor;

                for(j=0;j<5;j++)
                {
                    if(keyword() >= 0) break;
                    translate_number();
                }
                for(k=j;k<5;k++)
                {
                    *script_cursor = 0;
                    script_cursor++;
                }
            }
            return 0;

        case 1:
            if( parsing_state )
            {
                debug_line((unsigned)source_name,0x360);printf(text_22d0,line_number);
                script_error++;
            }

            if( parsing_actor )
            {
                debug_line((unsigned)source_name,0x366);printf(text_2300,line_number);
                script_error++;
            }

            num_squigilly_brackets = 0;
            script_cursor--;
            parsing_actor = script_cursor;

            translate_number();
            script_cursor--;
            actorscrptr[*script_cursor] = parsing_actor;

            for(j=0;j<4;j++)
            {
                *(parsing_actor+j) = 0;
                if(j == 3)
                {
                    j = 0;
                    while(keyword() == -1)
                    {
                        translate_number();
                        script_cursor--;
                        j |= *script_cursor;
                    }
                    *script_cursor = j;
                    script_cursor++;
                    break;
                }
                else
                {
                    if(keyword() >= 0)
                    {
                        script_cursor += (4-j);
                        break;
                    }
                    translate_number();

                    *(parsing_actor+j) = *(script_cursor-1);
                }
            }

            checking_ifelse = 0;

            return 0;

        case 98:

            if( parsing_state )
            {
                debug_line((unsigned)source_name,0x397);printf(text_2330,line_number);
                script_error++;
            }

            if( parsing_actor )
            {
                debug_line((unsigned)source_name,0x39d);printf(text_2364,line_number);
                script_error++;
            }

            num_squigilly_brackets = 0;
            script_cursor--;
            parsing_actor = script_cursor;

            translate_number();
            script_cursor--;
            j = *script_cursor;

            translate_number();
            script_cursor--;
            actorscrptr[*script_cursor] = parsing_actor;
            actortype[*script_cursor] = j;

            for(j=0;j<4;j++)
            {
                *(parsing_actor+j) = 0;
                if(j == 3)
                {
                    j = 0;
                    while(keyword() == -1)
                    {
                        translate_number();
                        script_cursor--;
                        j |= *script_cursor;
                    }
                    *script_cursor = j;
                    script_cursor++;
                    break;
                }
                else
                {
                    if(keyword() >= 0)
                    {
                        script_cursor += (4-j);
                        break;
                    }
                    translate_number();

                    *(parsing_actor+j) = *(script_cursor-1);
                }
            }

            checking_ifelse = 0;

            return 0;



        case 11:
        case 13:
        case 25:
        case 31:
        case 40:
        case 52:
        case 69:
        case 74:
        case 77:
        case 80:
        case 86:
        case 88:
        case 68:
        case 100:
        case 101:
        case 102:
        case 103:
        case 105:
        case 113:
        case 114:
        case 140:
        case 142:
            translate_number();
            return 0;

        case 2:
        case 23:
        case 28:
        case 99:
        case 37:
        case 48:
        case 58:
            translate_number();
            translate_number();
            break;
        case 50:
            translate_number();
            translate_number();
            translate_number();
            translate_number();
            translate_number();
            break;
        case 10:
            if( checking_ifelse )
            {
                checking_ifelse--;
                tempscrptr = script_cursor;
                script_cursor++; //Leave a spot for the fail location
                parsecommand();
                *tempscrptr = (long) script_cursor;
            }
            else
            {
                script_cursor--;
                warning++;
                debug_line((unsigned)source_name,0x407);printf(text_2398,line_number);
            }

            return 0;

        case 75:
            translate_number();
        case 3:
        case 8:
        case 9:
        case 21:
        case 33:
        case 34:
        case 35:
        case 41:
        case 46:
        case 53:
        case 56:
        case 59:
        case 62:
        case 72:
        case 73:
//        case 74:
        case 78:
        case 85:
        case 94:
        case 119:
        case 120:
        case 127:
        case 128:
            translate_number();
        case 43:
        case 44:
        case 49:
        case 5:
        case 6:
        case 27:
        case 26:
        case 45:
        case 51:
        case 63:
        case 64:
        case 65:
        case 67:
        case 70:
        case 71:
        case 81:
        case 82:
        case 90:
        case 91:
        case 109:
        case 110:
        case 111:
        case 112:
        case 129:
        case 130:
        case 131:
        case 132:
        case 134:
        case 135:
        case 145:

            if(tw == 51)
            {
                j = 0;
                do
                {
                    translate_number();
                    script_cursor--;
                    j |= *script_cursor;
                }
                while(keyword() == -1);
                *script_cursor = j;
                script_cursor++;
            }

            tempscrptr = script_cursor;
            script_cursor++; //Leave a spot for the fail location

            do
            {
                j = keyword();
                if(j == 20 || j == 39)
                    parsecommand();
            } while(j == 20 || j == 39);

            parsecommand();

            *tempscrptr = (long) script_cursor;

            checking_ifelse++;
            return 0;
        case 29:
            num_squigilly_brackets++;
            do
                done = parsecommand();
            while( done == 0 );
            return 0;
        case 30:
            num_squigilly_brackets--;
            if( num_squigilly_brackets < 0 )
            {
                debug_line((unsigned)source_name,0x46a);printf(text_23d0,line_number);
                script_error++;
            }
            return 1;
        case 76:
            script_cursor--;
            j = 0;
            while( *text_cursor != 0x0a )
            {
                betaname[j] = *text_cursor;
                j++; text_cursor++;
            }
            betaname[j] = 0;
            return 0;
        case 20:
            script_cursor--; //Negate the rem
            while( *text_cursor != 0x0a )
                text_cursor++;

            // line_number++;
            return 0;

        case 107:
            script_cursor--;
            translate_number();
            script_cursor--;
            j = *script_cursor;
            while( *text_cursor == ' ' ) text_cursor++;

            i = 0;

            while( *text_cursor != 0x0a )
            {
                volume_names[j][i] = toupper(*text_cursor);
                text_cursor++,i++;
                if(i >= 32)
                {
                    debug_line((unsigned)source_name,0x48f);printf(text_23fc,line_number);
                    script_error++;
                    while( *text_cursor != 0x0a ) text_cursor++;
                    break;
                }
            }
            volume_names[j][i-1] = '\0';
            return 0;
        case 108:
            script_cursor--;
            translate_number();
            script_cursor--;
            j = *script_cursor;
            while( *text_cursor == ' ' ) text_cursor++;

            i = 0;

            while( *text_cursor != 0x0a )
            {
                skill_names[j][i] = toupper(*text_cursor);
                text_cursor++,i++;
                if(i >= 32)
                {
                    debug_line((unsigned)source_name,0x4a6);printf(text_2440,line_number);
                    script_error++;
                    while( *text_cursor != 0x0a ) text_cursor++;
                    break;
                }
            }
            skill_names[j][i-1] = '\0';
            return 0;

        case 0:
            script_cursor--;
            translate_number();
            script_cursor--;
            j = *script_cursor;
            translate_number();
            script_cursor--;
            k = *script_cursor;
            while( *text_cursor == ' ' ) text_cursor++;

            i = 0;
            while( *text_cursor != ' ' && *text_cursor != 0x0a )
            {
                level_file_names[j*7+k][i] = *text_cursor;
                text_cursor++,i++;
                if(i > 127)
                {
                    debug_line((unsigned)source_name,0x4c2);printf(text_2484,line_number);
                    script_error++;
                    while( *text_cursor != ' ') text_cursor++;
                    break;
                }
            }
            level_names[j*7+k][i-1] = '\0';

            while( *text_cursor == ' ' ) text_cursor++;

            partime[j*7+k] =
                (((*(text_cursor+0)-'0')*10+(*(text_cursor+1)-'0'))*26*60)+
                (((*(text_cursor+3)-'0')*10+(*(text_cursor+4)-'0'))*26);

            text_cursor += 5;
            while( *text_cursor == ' ' ) text_cursor++;

            designertime[j*7+k] =
                (((*(text_cursor+0)-'0')*10+(*(text_cursor+1)-'0'))*26*60)+
                (((*(text_cursor+3)-'0')*10+(*(text_cursor+4)-'0'))*26);

            text_cursor += 5;
            while( *text_cursor == ' ' ) text_cursor++;

            i = 0;

            while( *text_cursor != 0x0a )
            {
                level_names[j*7+k][i] = toupper(*text_cursor);
                text_cursor++,i++;
                if(i >= 32)
                {
                    debug_line((unsigned)source_name,0x4ea);printf(text_24cc,line_number);
                    script_error++;
                    while( *text_cursor != 0x0a ) text_cursor++;
                    break;
                }
            }
            level_names[j*7+k][i-1] = '\0';
            return 0;

        case 79:
            script_cursor--;
            translate_number();
            k = *(script_cursor-1);
            if(k >= NUMOFFIRSTTIMEACTIVE)
            {
                debug_line((unsigned)source_name,0x4fb);printf(text_2510,line_number,NUMOFFIRSTTIMEACTIVE);
                script_error++;
            }
            script_cursor--;
            i = 0;
            while( *text_cursor == ' ' )
                text_cursor++;

            while( *text_cursor != 0x0a )
            {
                fta_quotes[k][i] = *text_cursor;
                text_cursor++,i++;
                if(i >= 64)
                {
                    debug_line((unsigned)source_name,0x509);printf(text_2550,line_number);
                    script_error++;
                    while( *text_cursor != 0x0a ) text_cursor++;
                    break;
                }
            }
            fta_quotes[k][i] = '\0';
            return 0;
        case 57:
            script_cursor--;
            translate_number();
            k = *(script_cursor-1);
            if(k >= SOUND_COUNT)
            {
                debug_line((unsigned)source_name,0x517);printf(text_258c,line_number,SOUND_COUNT);
                script_error++;
            }
            script_cursor--;
            i = 0;
            while( *text_cursor == ' ')
                text_cursor++;

            while( *text_cursor != ' ' )
            {
                sound_names[k][i] = *text_cursor;
                text_cursor++,i++;
                if(i >= 13)
                {
                    puts(sound_names[k]);
                    debug_line((unsigned)source_name,0x526);printf(text_25bc,line_number);
                    script_error++;
                    while( *text_cursor != ' ' ) text_cursor++;
                    break;
                }
            }
            sound_names[k][i] = '\0';

            translate_number();
            pitch_start[k] = *(script_cursor-1);
            script_cursor--;
            translate_number();
            pitch_end[k] = *(script_cursor-1);
            script_cursor--;
            translate_number();
            sound_priority[k] = *(script_cursor-1);
            script_cursor--;
            translate_number();
            sound_flags[k] = *(script_cursor-1);
            script_cursor--;
            translate_number();
            sound_distance[k] = *(script_cursor-1);
            script_cursor--;
            return 0;
        
        case 4:
            if( parsing_actor == 0 )
            {
                debug_line((unsigned)source_name,0x542);printf(text_2600,line_number);
                script_error++;
            }
//            else
            {
                if( num_squigilly_brackets > 0 )
                {
                    debug_line((unsigned)source_name,0x549);printf(text_263c,line_number);
                    script_error++;
                }
                parsing_actor = 0;
            }

            return 0;
        case 12:
        case 16:
        case 84:
//        case 21:
        case 22:    //KILLIT
        case 36:
        case 38:
        case 42:
        case 47:
        case 61:
        case 66:
        case 83:
        case 95:
        case 96:
        case 97:
        case 104:
        case 106:
        case 115:
        case 116:
        case 117:
        case 118:
        case 121:
        case 122:
        case 123:
        case 124:
        case 125:
        case 126:
        case 133:
        case 136:
        case 137:
        case 138:
        case 139:
        case 141:
        case 143:
        case 144:
        case 146:
            return 0;
        case 60:
            j = 0;
            while(j < 34)
            {
                translate_number();
                script_cursor--;

                switch(j)
                {
                    case 0:
                        ud.const_visibility = *script_cursor;
                        break;
                    case 1:
                        impact_damage = *script_cursor;
                        break;
                    case 2:
                        max_player_health = *script_cursor;
                        break;
                    case 3:
                        max_armour_amount = *script_cursor;
                        break;
                    case 4:
                        respawnactortime = *script_cursor;break;
                    case 5:
                        respawnitemtime = *script_cursor;break;
                    case 6:
                        rdnkfriction = *script_cursor;break;
                    case 7:
                        gc = *script_cursor;break;
                    case 8:rpgblastradius = *script_cursor;break;
                    case 9:pipebombblastradius = *script_cursor;break;
                    case 10:shrinkerblastradius = *script_cursor; break;
                    case 11:powderkegblastradius = *script_cursor; break;
                    case 12:morterblastradius = *script_cursor;break;
                    case 13:bouncemineblastradius = *script_cursor;break;
                    case 14:seenineblastradius = *script_cursor;break;

                    case 15:
                    case 16:
                    case 17:
                    case 18:
                    case 19:
                    case 20:
                    case 21:
                    case 22:
                    case 23:
                    case 24:
                    case 25:
                        if(j == 24)
                            max_ammo_amount[11] = *script_cursor;
                        else if(j == 25)
                            max_ammo_amount[12] = *script_cursor;
                        else max_ammo_amount[j-14] = *script_cursor;
                        break;
                    case 26:
                        camerashitable = *script_cursor;
                        break;
                    case 27:
                        numfreezebounces = *script_cursor;
                        break;
                    case 28:
                        freezerhurtowner = *script_cursor;
                        break;
                    case 29:
                        spriteqamount = *script_cursor;
                        if(spriteqamount > 1024) spriteqamount = 1024;
                        else if(spriteqamount < 0) spriteqamount = 0;
                        break;
                    case 30:
                        lasermode = *script_cursor;
                        break;
                    case 31:
                        max_ammo_amount[RA13_WEAPON] = *script_cursor;
                        break;
                    case 32:
                        max_ammo_amount[RA14_WEAPON] = *script_cursor;
                        break;
                    case 33:
                        max_ammo_amount[RA16_WEAPON] = *script_cursor;
                        break;
                }
                j++;
            }
            script_cursor++;
            return 0;
    }
    return 0;
}


