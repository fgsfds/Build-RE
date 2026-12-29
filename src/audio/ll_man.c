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
/**********************************************************************
   module: LL_MAN.C

   author: James R. Dose
   date:   January 1, 1994

   Linked list management routines.

   (c) Copyright 1994 James R. Dose.  All Rights Reserved.
**********************************************************************/

/* Modified 2026-12-29 for EPB. See SOURCE.md and COPYING.
 * Callers pass a live node and the byte offsets of two distinct,
 * pointer-aligned links within each node. Next and prev have the same
 * layout for the entire list. Head and tail name separate slots.
 * Watcom takes prev on the stack and pops it on return. */
typedef char link_size_check[sizeof(char *) == 4 && sizeof(int) == 4 ? 1 : -1];

#define NULL ((void *)0)
enum { LL_Error = -1, LL_Ok = 0, DPMI_Ok = 0 };
extern int DPMI_LockMemoryRegion(void *, void *);
extern int DPMI_UnlockMemoryRegion(void *, void *);

#define OFFSET( structure, offset ) \
   ( *( ( char ** )&( structure )[ offset ] ) )

/**********************************************************************

   Memory locked functions:

**********************************************************************/

#define LL_LockStart LL_AddNode

void LL_AddNode
   (
   char *item,
   char **head,
   char **tail,
   int next,
   int prev
   )

   {
   OFFSET( item, prev ) = NULL;
   OFFSET( item, next ) = *head;

   if ( *head )
      {
      OFFSET( *head, prev ) = item;
      }
   else
      {
      *tail = item;
      }

   *head = item;
   }

void LL_RemoveNode
   (
   char *item,
   char **head,
   char **tail,
   int next,
   int prev
   )

   {
   if ( OFFSET( item, prev ) == NULL )
      {
      *head = OFFSET( item, next );
      }
   else
      {
      OFFSET( OFFSET( item, prev ), next ) = OFFSET( item, next );
      }

   if ( OFFSET( item, next ) == NULL )
      {
      *tail = OFFSET( item, prev );
      }
   else
      {
      OFFSET( OFFSET( item, next ), prev ) = OFFSET( item, prev );
      }

   OFFSET( item, next ) = NULL;
   OFFSET( item, prev ) = NULL;
   }

/*---------------------------------------------------------------------
   Function: LL_LockEnd

   Used for determining the length of the functions to lock in memory.
---------------------------------------------------------------------*/

static void LL_LockEnd
   (
   void
   )

   {
   }

/*---------------------------------------------------------------------
   Function: LL_UnlockMemory

   Unlocks all necessary data.
---------------------------------------------------------------------*/

void LL_UnlockMemory
   (
   void
   )
   {

   DPMI_UnlockMemoryRegion( (void *)LL_LockStart, (void *)LL_LockEnd );
   }

/*---------------------------------------------------------------------
   Function: LL_LockMemory

   Locks all necessary data.
---------------------------------------------------------------------*/

int LL_LockMemory
   (
   void
   )
   {

   int status;

   status = DPMI_LockMemoryRegion( (void *)LL_LockStart, (void *)LL_LockEnd );
   if ( status != DPMI_Ok )
      {
      return( LL_Error );
      }

return( LL_Ok );
   }
