/* The Apogee task record is shared by the two TASK_MAN instances and
 * TIME_AddTimer. See task_man.c for the original notices and license. */
#ifndef TS_TASK_H
#define TS_TASK_H

typedef struct task {
    struct task *next, *prev;
    void (*TaskService)(struct task *);
    void *data;
    long rate;
    volatile long count;
    int priority, active;
} task;

typedef char task_size_check[sizeof(task) == 32 ? 1 : -1];

task *TS_ScheduleTask(void (*function)(task *), int rate, int priority, void *data);
void TS_Dispatch(void);
void TS_Shutdown(void);
int TS_Terminate(task *node);
void TS_SetTaskRate(task *node, int rate);

#endif
