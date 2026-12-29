/* MACT's DOS stopwatch uses signed milliseconds since midnight.
 * Preserve the negative difference for an interval crossing midnight. */
struct dos_time {
    unsigned char hour, minute, second, hundredth;
};
extern void _dos_gettime(struct dos_time *);

long starttics, stoptics;

long I_Time(void)
{
    struct dos_time t;
    long ms;

    _dos_gettime(&t);
    ms = 0;
    ms += t.hour * 3600000L;
    ms += t.minute * 60000L;
    ms += t.second * 1000L;
    ms += t.hundredth * 10L;
    return ms;
}

void TIMELIB_StartTiming(void)
{
    starttics = I_Time();
}

long TIMELIB_StopTiming(void)
{
    stoptics = I_Time();
    return stoptics - starttics;
}
