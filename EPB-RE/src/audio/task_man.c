/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment

This file is NOT part of Duke Nukem 3D version 1.5 - Atomic Edition
However, it is either an older version of a file that is, or is
some test code written during the development of Duke Nukem 3D.
This file is provided purely for educational interest.

Duke Nukem 3D is free software; you can redistribute it and/or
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

Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms
*/
//-------------------------------------------------------------------------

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
   module: TASK_MAN.C

   author: James R. Dose
   date:   July 25, 1994

   Low level timer task scheduler.

   (c) Copyright 1994 James R. Dose.  All Rights Reserved.
**********************************************************************/

/* Modified 2026-12-29 for both EPB builds of TASK_MAN.C. Adapted from
 * the Apogee scheduler and the 3D Realms task and linked-list sources.
 * See COPYING for the GPL. The audio member uses user allocation hooks
 * and DPMI locking. MACT uses SafeMalloc and SafeFree. Each keeps its
 * own relocated list head and six-byte vector. Both use the audio
 * instance of TS_InInterrupt. Leave that storage with the original
 * DATA and BSS owners.
 */
#include "ts_task.h"

#define NULL ((void *)0)
#define PIT_RATE 1192030L
#define BIOS_TICKS 0x10000L
enum { TASK_Warning = -2, TASK_Error = -1, TASK_Ok = 0 };

typedef void (__interrupt __far *IRQHandler)(void);
typedef char vector_size_check[sizeof(IRQHandler) == 6 ? 1 : -1];

#ifdef AUDIO_TIMER
extern int USRHOOKS_GetMem(task **slot, unsigned size);
extern int USRHOOKS_FreeMem(void *);
extern int DPMI_LockMemory(void *, unsigned);
extern int DPMI_UnlockMemory(void *, unsigned);
extern int DPMI_LockMemoryRegion(void *, void *);
extern int DPMI_UnlockMemoryRegion(void *, void *);
int TS_LockMemory(void);
void TS_UnlockMemory(void);
#define FreeTask USRHOOKS_FreeMem
#else
extern void *SafeMalloc(long);
extern void SafeFree(void *);
#define FreeTask SafeFree
#endif

extern int outp(unsigned, int);
#pragma intrinsic(outp)
extern IRQHandler _dos_getvect(int);
#pragma aux _dos_getvect value [dx eax] modify exact [eax edx];
extern void _dos_setvect(int, IRQHandler);
#pragma aux _dos_setvect parm [eax] [cx ebx] modify exact [eax ebx ecx];
extern void _chain_intr(IRQHandler);
#pragma aux _chain_intr parm [eax dx];

extern task *TaskList;
extern IRQHandler OldInt8;
extern volatile long TaskServiceRate, TaskServiceCount;
extern char TS_Installed;
extern volatile int TS_InInterrupt;

/* The compiler emits CLI for _disable. Each saved EFLAGS value is
 * restored on both success and failure, including nested timer calls. */
extern void _disable(void);
#pragma intrinsic(_disable)
extern unsigned long SaveFlags(void);
#pragma aux SaveFlags = "pushfd" "pop eax" modify [eax];
extern void RestoreInterrupts(unsigned long);
#pragma aux RestoreInterrupts = "push eax" "popfd" parm [eax];

/* Preserve the x86 divide fault for zero rates. Watcom's signed right
 * shift forms the high word of EDX:EAX. The standalone TS_SetTimer has
 * its divisor in EBX and both inlined calls use ECX. */
extern long divide_by_ebx(long, long, long);
#pragma aux divide_by_ebx = "idiv ebx" \
    parm nomemory [eax] [edx] [ebx] value [eax] modify exact nomemory [eax edx];
extern long divide_by_ecx(long, long, int);
#pragma aux divide_by_ecx = "idiv ecx" \
    parm nomemory [eax] [edx] [ecx] value [eax] modify exact nomemory [eax edx];

/* Register constraints without instructions. */
extern int tick_in_ecx(int);
#pragma aux tick_in_ecx = parm nomemory [ecx] value [ecx] modify exact nomemory [];
extern long in_eax(long);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact nomemory [];
extern long in_edx(long);
#pragma aux in_edx = parm nomemory [edx] value [edx] modify exact nomemory [];
extern task *task_in_edi(task *);
#pragma aux task_in_edi = parm nomemory [edi] value [edi] modify exact nomemory [];
extern task *task_in_ebx(task *);
#pragma aux task_in_ebx = parm nomemory [ebx] value [ebx] modify exact nomemory [];

static void TS_AddTask(task *node);

static void TS_FreeTaskList(void)
{
    task *node, *next;
    unsigned flags = SaveFlags();
    _disable();

    node = TaskList->next;
    while (node != TaskList) {
        next = node->next;
        FreeTask(node);
        node = next;
    }
    TaskList->next = TaskList;
    TaskList->prev = TaskList;
    RestoreInterrupts(flags);
}

static void TS_SetClockSpeed(long speed)
{
    unsigned flags = SaveFlags();
    _disable();

    if (speed > 0 && speed < BIOS_TICKS)
        TaskServiceRate = speed;
    else
        TaskServiceRate = BIOS_TICKS;
    outp(0x43, 0x36);
    outp(0x40, TaskServiceRate);
    outp(0x40, TaskServiceRate >> 8);
    RestoreInterrupts(flags);
}

static long TS_SetTimer(long tick_base)
{
    long n = in_eax(PIT_RATE);
    long speed = divide_by_ebx(n, in_edx(n) >> 31, tick_base);
    if (speed < TaskServiceRate)
        TS_SetClockSpeed(speed);
    return speed;
}

static void TS_SetTimerToMaxTaskRate(void)
{
    task *ptr;
    long fastest;
    unsigned flags = SaveFlags();
    _disable();

    fastest = BIOS_TICKS;
    ptr = TaskList->next;
    while (ptr != TaskList) {
        if (ptr->rate < fastest)
            fastest = ptr->rate;
        ptr = ptr->next;
    }
    if (TaskServiceRate != fastest)
        TS_SetClockSpeed(fastest);
    RestoreInterrupts(flags);
}

/* Keep the next link across the service callback. Counters wrap in 32 bits,
 * then the original signed comparisons decide when to dispatch and chain. */
static void __interrupt __far TS_ServiceSchedule(void)
{
    task *ptr, *next;

    TS_InInterrupt = 1;
    ptr = TaskList->next;
    while (ptr != TaskList) {
        next = ptr->next;
        if (ptr->active) {
            ptr->count = (long)((unsigned long)ptr->count + (unsigned long)TaskServiceRate);
            if (ptr->count >= ptr->rate) {
                ptr->count = (long)((unsigned long)ptr->count - (unsigned long)ptr->rate);
                ptr->TaskService(ptr);
            }
        }
        ptr = next;
    }
    TaskServiceCount = (long)((unsigned long)TaskServiceCount + (unsigned long)TaskServiceRate);
    if (TaskServiceCount > 0xffffL) {
        TaskServiceCount &= 0xffff;
        _chain_intr(OldInt8);
    }
    outp(0x20, 0x20);
    TS_InInterrupt = 0;
}

static int TS_Startup(void)
{
    if (!TS_Installed) {
#ifdef AUDIO_TIMER
        int status = TS_LockMemory();
        if (status != TASK_Ok) {
            TS_UnlockMemory();
            return status;
        }
#endif
        TaskList->next = TaskList;
        TaskList->prev = TaskList;
        TaskServiceRate = BIOS_TICKS;
        TaskServiceCount = 0;
        OldInt8 = _dos_getvect(8);
        _dos_setvect(8, TS_ServiceSchedule);
        TS_Installed = 1;
    }
    return TASK_Ok;
}

void TS_Shutdown(void)
{
    if (TS_Installed) {
        TS_FreeTaskList();
        TS_SetClockSpeed(0);
        _dos_setvect(8, OldInt8);
#ifdef AUDIO_TIMER
        TS_UnlockMemory();
#endif
        TS_Installed = 0;
    }
}

task *TS_ScheduleTask(void (*function)(task *), int rate, int priority, void *data)
{
    task *ptr;
    int status;
#ifdef AUDIO_TIMER

    /* EPB's allocation hook writes the result before returning 0 on
     * success or -1 on a null pointer. The four arguments stay live
     * across the lock and vector setup. */
    ptr = NULL;
    status = USRHOOKS_GetMem(&ptr, sizeof(task));
    if (status == 0) {
#else
    /* The three arguments survive both SafeMalloc and vector installation. */
    volatile struct { int priority; void *data; int rate; } args;

    args.rate = rate;
    args.priority = priority;
    args.data = data;
    ptr = SafeMalloc(sizeof(task));
    if (ptr != NULL) {
#endif
        if (!TS_Installed) {
            status = TS_Startup();
            if (status != TASK_Ok) {
                FreeTask(ptr);
                return NULL;
            }
        }
#ifdef AUDIO_TIMER
        ptr->TaskService = function;
        ptr->data = data;
        {
            /* All six calls in both releases pass a nonzero rate. Game
             * timing passes 120, SNDSRC passes 510 and 140, MUSIC passes
             * 40 and MIDI passes 100. TIME_AddTimer forwards 100 from its
             * only caller. Neither entry has its address taken in the LE
             * records. The separate rate-change API still uses IDIV. */
            long speed = PIT_RATE / rate;
            if (speed < TaskServiceRate)
                TS_SetClockSpeed(speed);
            ptr->rate = speed;
        }
        ptr->count = 0;
        ptr->priority = priority;
#else
        ptr = task_in_edi(ptr);
        ptr->data = args.data;
        {
            long speed;
            task *head = TaskList;
            long n = in_eax(PIT_RATE);
            long high = in_edx(n);

            /* At the faulting IDIV only data has been installed. Publish
             * the head and callback before saving the quotient in EDX. */
            speed = in_eax(divide_by_ecx(n, high >> 31, args.rate));
            TaskList = head;
            ((volatile task *)ptr)->TaskService = function;
            speed = in_eax(speed);
            if (speed < TaskServiceRate)
                TS_SetClockSpeed(speed);
            ptr->rate = speed;
        }
        ptr->count = 0;
        ptr->priority = args.priority;
#endif
        ptr->active = 0;
        TS_AddTask(ptr);
    }
    return ptr;
}

static void TS_AddTask(task *node)
{
    task *at = TaskList->next;
    while (at != TaskList && node->priority > at->priority)
        at = at->next;
    node->next = at;
    node->prev = at->prev;
    at->prev->next = node;
    at->prev = node;
}

int TS_Terminate(task *node)
{
    task *ptr, *next;
    unsigned flags = SaveFlags();
    _disable();

    ptr = TaskList->next;
    while (ptr != TaskList) {
        next = ptr->next;
        if (ptr == node) {
            node->prev->next = node->next;
            node->next->prev = node->prev;
            /* The list removal first leaves an isolated, self-linked node. */
            node->next = node;
            node->prev = node;
            node->next = NULL;
            node->prev = NULL;
            FreeTask(node);
            TS_SetTimerToMaxTaskRate();
            RestoreInterrupts(flags);
            return TASK_Ok;
        }
        ptr = next;
    }
    RestoreInterrupts(flags);
    return TASK_Warning;
}

void TS_Dispatch(void)
{
    task *ptr;
    unsigned flags = SaveFlags();
    _disable();

    ptr = TaskList->next;
    while (ptr != TaskList) {
        ptr->active = 1;
        ptr = ptr->next;
    }
    RestoreInterrupts(flags);
}

void TS_SetTaskRate(task *node, int rate)
{
    unsigned flags;
    long speed;

    node = task_in_ebx(node);
    rate = tick_in_ecx(rate);
    flags = SaveFlags();
    _disable();
    /* Keep EAX live through CLI before moving the saved flags to ESI. */
    flags = in_eax(flags);
    {
        long n = in_eax(PIT_RATE);
        speed = divide_by_ecx(n, in_edx(n) >> 31, rate);
    }
    if (speed < TaskServiceRate)
        TS_SetClockSpeed(speed);
    node->rate = in_edx(speed);
    TS_SetTimerToMaxTaskRate();
    RestoreInterrupts(flags);
}

#ifdef AUDIO_TIMER
static void TS_LockEnd(void)
{
}

#define LOCK(field) DPMI_LockMemory((void *)&(field), sizeof(field))
#define UNLOCK(field) DPMI_UnlockMemory((void *)&(field), sizeof(field))

void TS_UnlockMemory(void)
{
    DPMI_UnlockMemoryRegion((void *)TS_FreeTaskList, (void *)TS_LockEnd);
    UNLOCK(TaskList);
    UNLOCK(OldInt8);
    UNLOCK(TaskServiceRate);
    UNLOCK(TaskServiceCount);
    UNLOCK(TS_Installed);
}

int TS_LockMemory(void)
{
    int status;
    status = DPMI_LockMemoryRegion((void *)TS_FreeTaskList, (void *)TS_LockEnd);
    status |= LOCK(TaskList);
    status |= LOCK(OldInt8);
    status |= LOCK(TaskServiceRate);
    status |= LOCK(TaskServiceCount);
    status |= LOCK(TS_Installed);
    if (status != 0) {
        TS_UnlockMemory();
        return TASK_Error;
    }
    return TASK_Ok;
}
#endif
