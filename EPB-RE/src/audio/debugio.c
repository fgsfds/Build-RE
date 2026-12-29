/*
Copyright (C) 1994-1995 Apogee Software, Ltd.

This program is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

*/
/* Modified 2026-12-29 for EPB. See SOURCE.md and COPYING.
 * The monochrome display is memory mapped in the flat DOS address space.
 * Watcom char is unsigned. DB_printf uses its stack-only varargs ABI,
 * with consecutive four-byte slots starting just past the format pointer.
 * EPB supplies terminated strings, matching argument types and radices
 * of 10 or 16. The two numeric conversions work in unsigned magnitude. */
typedef char db_model_check[(char)-1 > 0 && sizeof(int) == 4 &&
                            sizeof(char *) == 4 && sizeof(short) == 2 ? 1 : -1];

#define EOF (-1)
typedef char *va_list[1];
#define va_start(ap, last) ((ap)[0]=(char *)(&(last)+1))
#define va_arg(ap, type) (*(type *)(((ap)[0]+=4)-4))
#define va_end(ap) ((void)0)

/* Keep the promoted 32-bit comparisons used by this AudioLib build. */
extern int as_int(int);
#pragma aux as_int = parm nomemory [eax] value [eax] modify exact nomemory [];

static unsigned short disp_offset = 160 * 24;
static void myutoa( unsigned num, char *string, int radix );
static void myitoa( int num, char *string, int radix );

void DB_SetXY
   (
   int x,
   int y
   )

   {
   disp_offset = (unsigned short)( (unsigned)x * 2u + (unsigned)y * 160u );
   }

void DB_PutChar
   (
   char ch
   )

   {
   int j;
   char *disp_start = (char *)0xb0000;

   if ( as_int( disp_offset ) >= 160 * 24 )
      {
      for ( j = 160; j < 160 * 24; j += 2 )
         {
         *( disp_start + j - 160 ) = *( disp_start + j );
         }

      disp_offset = 160 * 23;

      for ( j = disp_offset; j < ( 160 * 24 ); j += 2 )
         {
         *( disp_start + j ) = ' ';
         }
      }

   if ( as_int( ch ) >= 32 )
      {
      *( disp_start + disp_offset ) = ch;
      disp_offset = disp_offset + 2;
      }

   if ( as_int( ch ) == '\r' )
      {
      disp_offset = disp_offset / 160;
      disp_offset = disp_offset * 160;
      }

   if ( as_int( ch ) == '\n' )
      {
      int pos;
      disp_offset = disp_offset + 160;
      pos = as_int( disp_offset );
      if ( pos < 160 * 24 )
         {
         for ( j = pos; j < ( ( ( disp_offset / 160 ) + 1 ) *
            160 ); j += 2 )
            {
            *( disp_start + j ) = ' ';
            }
         }
      }
   }

int DB_PrintString
   (
   char *string
   )

   {
   unsigned count;
   char *ptr;

   ptr = string;
   count = 0;

   while ( *ptr )
      {
      DB_PutChar( *ptr );
      count++;
      ptr++;
      }

   return( (int)count );
   }

static void myutoa
   (
   unsigned num,
   char *string,
   int radix
   )

   {
   int val;
   int length;
   int pos;
   char temp[ 100 ];

   length = 0;
   do
      {
      val = num % radix;
      if ( val < 10 )
         {
         temp[ length ] = '0' + val;
         }
      else
         {
         temp[ length ] = 'A' + val - 10;
         }
      num /= radix;
      length++;
      }
   while( num > 0 );

   pos = 0;
   while( length > 0 )
      {
      length--;
      string[ length ] = temp[ pos ];
      pos++;
      }
   string[ pos ] = 0;
   }

static void myitoa
   (
   int num,
   char *string,
   int radix
   )

   {
   if ( num < 0 )
      {
      *string++ = '-';
      num = (int)(0u - (unsigned)num);
      }

   myutoa( num, string, radix );
   }

int DB_PrintNum
   (
   int number
   )

   {
   char string[ 100 ];
   unsigned count;

   myitoa( number, &string[ 0 ], 10 );
   count = DB_PrintString( &string[ 0 ] );

   return( (int)count );
   }

int DB_PrintUnsigned
   (
   unsigned long number,
   int radix
   )

   {
   char string[ 100 ];
   unsigned count;

   myutoa( number, &string[ 0 ], radix );
   count = DB_PrintString( &string[ 0 ] );

   return( (int)count );
   }

/* The formatter has already widened the input byte into EAX.
 * The callee consumes AL. Both declarations name the same Watcom entry. */
extern void PutPromotedByte(int);
#pragma aux PutPromotedByte "DB_PutChar_" parm [eax];

int DB_printf
   (
   char *fmt,
   ...
   )

   {
   va_list argptr;
   unsigned count;
   char    *ptr;

   va_start( argptr, fmt );
   ptr = fmt;
   count = 0;

   while( *ptr != 0 )
      {
      int c = as_int( *ptr );
      if ( c == '%' )
         {
         ptr++;
         switch( *ptr )
            {
            case 0 :
               va_end( argptr );
               return( EOF );
            case 'd' :
               count += DB_PrintNum( va_arg( argptr, int ) );
               break;
            case 's' :
               count += DB_PrintString( va_arg( argptr, char * ) );
               break;
            case 'u' :
               count += DB_PrintUnsigned( va_arg( argptr, int ), 10 );
               break;
            case 'x' :
            case 'X' :
               count += DB_PrintUnsigned( va_arg( argptr, int ), 16 );
               break;
            }
         ptr++;
         }
      else
         {
         PutPromotedByte( as_int( c ) );
         count++;
         ptr++;
         }
      }

   va_end( argptr );

   return( (int)count );
   }
