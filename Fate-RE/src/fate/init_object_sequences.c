/* Object animation, debris and sound presets. Sequence IDs start at one.
 * Write only the specified fields. Reinitializing leaves unlisted slots
 * intact. These block macros expand in the original assignment order. */
#include "objseq.h"

#define ANIMATION(id, first_tile, last_tile, idle_tile, next_id) { \
    object_sequence_definitions[id].start = (first_tile); \
    object_sequence_definitions[id].end = (last_tile); \
    object_sequence_definitions[id].final = (idle_tile); \
    object_sequence_definitions[id].next = (next_id); \
}

#define DEBRIS(id, slot, template_id, radius, velocity, set_mark) { \
    object_sequence_definitions[id].debris[slot].type = (template_id); \
    object_sequence_definitions[id].debris[slot].spread = (radius); \
    object_sequence_definitions[id].debris[slot].speed = (velocity); \
    object_sequence_definitions[id].debris[slot].mark = (set_mark); \
}

#define SOUNDS(id, a, b, c, d, e, f, g, h) { \
    object_sequence_definitions[id].sounds[0] = (a); \
    object_sequence_definitions[id].sounds[1] = (b); \
    object_sequence_definitions[id].sounds[2] = (c); \
    object_sequence_definitions[id].sounds[3] = (d); \
    object_sequence_definitions[id].sounds[4] = (e); \
    object_sequence_definitions[id].sounds[5] = (f); \
    object_sequence_definitions[id].sounds[6] = (g); \
    object_sequence_definitions[id].sounds[7] = (h); \
}

void init_object_sequences(void)
{
    ANIMATION(1, 807, 810, 0, 0);
    SOUNDS(1, 28, 29, 30, 28, 29, 30, 28, 29);

    ANIMATION(2, 1184, 1185, 1183, 2);

    ANIMATION(3, 341, 345, 346, 0);
    DEBRIS(3, 0, 4, 1, 3, 1);
    DEBRIS(3, 1, 5, 1, 3, 1);
    DEBRIS(3, 2, 6, 1, 3, 1);
    DEBRIS(3, 3, 7, 1, 3, 1);
    DEBRIS(3, 4, 8, 1, 3, 1);
    DEBRIS(3, 5, 9, 1, 3, 1);
    DEBRIS(3, 6, 10, 1, 3, 1);
    DEBRIS(3, 7, 11, 1, 3, 1);
    DEBRIS(3, 8, 7, 1, 3, 1);
    DEBRIS(3, 9, 8, 1, 3, 1);
    DEBRIS(3, 10, 9, 1, 3, 1);
    DEBRIS(3, 11, 10, 1, 3, 1);
    SOUNDS(3, 100, 101, 102, 100, 101, 102, 100, 101);

    ANIMATION(4, 827, 832, 0, 0);
    DEBRIS(4, 0, 31, 0, 5, 1);
    DEBRIS(4, 1, 32, 0, 5, 1);
    DEBRIS(4, 2, 33, 0, 5, 1);
    DEBRIS(4, 3, 34, 0, 5, 1);
    DEBRIS(4, 4, 31, 0, 5, 1);
    DEBRIS(4, 5, 32, 0, 5, 1);
    DEBRIS(4, 6, 33, 0, 5, 1);
    DEBRIS(4, 7, 34, 0, 5, 1);
    DEBRIS(4, 8, 31, 0, 5, 1);
    DEBRIS(4, 9, 32, 0, 5, 1);
    DEBRIS(4, 10, 33, 0, 5, 1);
    DEBRIS(4, 11, 34, 0, 5, 1);
    SOUNDS(4, 93, 94, 93, 93, 94, 96, 97, 94);

    ANIMATION(5, 2477, 2485, 2486, 11);
    DEBRIS(5, 0, 71, 0, 3, 0);
    DEBRIS(5, 1, 71, 1, 3, 0);
    DEBRIS(5, 2, 71, 1, 4, 0);
    DEBRIS(5, 3, 71, 1, 5, 0);
    DEBRIS(5, 4, 71, 1, 4, 0);
    DEBRIS(5, 5, 71, 1, 4, 0);
    DEBRIS(5, 6, 71, 1, 5, 0);
    DEBRIS(5, 7, 71, 1, 5, 0);
    SOUNDS(5, 40, 41, 42, 43, 44, 45, 42, 40);

    ANIMATION(6, 2552, 2560, 2561, 6);

    ANIMATION(7, 2552, 2560, 2561, 6);
    DEBRIS(7, 0, 25, 1, 5, 0);
    DEBRIS(7, 1, 37, 1, 5, 0);
    DEBRIS(7, 2, 88, 1, 4, 0);
    DEBRIS(7, 3, 88, 1, 5, 0);
    DEBRIS(7, 4, 88, 1, 4, 0);
    DEBRIS(7, 5, 88, 1, 4, 0);
    DEBRIS(7, 6, 88, 1, 5, 0);
    DEBRIS(7, 7, 88, 1, 5, 0);
    SOUNDS(7, 60, 61, 62, 63, 60, 61, 62, 63);

    ANIMATION(8, 2552, 2560, 2561, 6);
    DEBRIS(8, 0, 24, 1, 5, 0);
    DEBRIS(8, 1, 37, 1, 5, 0);
    DEBRIS(8, 2, 88, 1, 4, 0);
    DEBRIS(8, 3, 88, 1, 5, 0);
    DEBRIS(8, 4, 88, 1, 4, 0);
    DEBRIS(8, 5, 88, 1, 4, 0);
    DEBRIS(8, 6, 88, 1, 5, 0);
    DEBRIS(8, 7, 88, 1, 5, 0);
    SOUNDS(8, 60, 61, 62, 63, 60, 61, 62, 63);

    ANIMATION(9, 2552, 2560, 2561, 6);
    DEBRIS(9, 0, 26, 1, 5, 0);
    DEBRIS(9, 1, 37, 1, 5, 0);
    DEBRIS(9, 2, 88, 1, 4, 0);
    DEBRIS(9, 3, 88, 1, 5, 0);
    DEBRIS(9, 4, 88, 1, 4, 0);
    DEBRIS(9, 5, 88, 1, 4, 0);
    DEBRIS(9, 6, 88, 1, 5, 0);
    DEBRIS(9, 7, 88, 1, 5, 0);
    SOUNDS(9, 60, 61, 62, 63, 60, 61, 62, 63);

    ANIMATION(10, 803, 806, 0, 0);
    SOUNDS(10, 47, 48, 49, 47, 48, 49, 47, 48);

    ANIMATION(11, 2396, 2404, 2405, 11);

    ANIMATION(12, 1386, 1386, 1386, 0);

    ANIMATION(13, 910, 915, 0, 0);
    DEBRIS(13, 0, 41, 1, 3, 1);
    DEBRIS(13, 1, 41, 1, 3, 1);
    DEBRIS(13, 2, 41, 1, 3, 1);
    DEBRIS(13, 3, 41, 1, 3, 1);
    DEBRIS(13, 4, 41, 1, 3, 1);
    DEBRIS(13, 5, 41, 1, 3, 1);
    DEBRIS(13, 6, 41, 1, 3, 1);
    DEBRIS(13, 7, 41, 1, 3, 1);
    DEBRIS(13, 8, 41, 1, 3, 1);
    DEBRIS(13, 9, 41, 1, 3, 1);
    DEBRIS(13, 10, 41, 1, 3, 1);
    DEBRIS(13, 11, 41, 1, 3, 1);
    SOUNDS(13, 95, 96, 97, 98, 95, 96, 97, 98);

    ANIMATION(14, 859, 861, 858, 14);

    ANIMATION(15, 910, 915, 0, 0);
    DEBRIS(15, 0, 42, 0, 5, 1);
    DEBRIS(15, 1, 42, 0, 5, 1);
    DEBRIS(15, 2, 42, 0, 5, 1);
    DEBRIS(15, 3, 42, 0, 5, 1);
    DEBRIS(15, 4, 42, 0, 5, 1);
    DEBRIS(15, 5, 42, 0, 5, 1);
    DEBRIS(15, 6, 42, 0, 5, 1);
    DEBRIS(15, 7, 42, 0, 5, 1);
    DEBRIS(15, 8, 42, 0, 5, 1);
    DEBRIS(15, 9, 42, 0, 5, 1);
    DEBRIS(15, 10, 42, 0, 5, 1);
    DEBRIS(15, 11, 42, 0, 5, 1);
    SOUNDS(15, 99, 99, 99, 99, 99, 99, 99, 99);

    ANIMATION(16, 910, 915, 0, 0);
    DEBRIS(16, 0, 31, 0, 5, 1);
    DEBRIS(16, 1, 32, 0, 5, 1);
    SOUNDS(16, 95, 96, 97, 98, 95, 96, 97, 98);

    ANIMATION(17, 2477, 2485, 2486, 11);
    DEBRIS(17, 0, 44, 1, 5, 0);
    DEBRIS(17, 1, 71, 1, 3, 0);
    DEBRIS(17, 2, 71, 1, 4, 0);
    DEBRIS(17, 3, 71, 1, 5, 0);
    DEBRIS(17, 4, 71, 1, 4, 0);
    DEBRIS(17, 5, 71, 1, 4, 0);
    DEBRIS(17, 6, 71, 1, 5, 0);
    SOUNDS(17, 40, 41, 42, 43, 44, 45, 40, 41);

    ANIMATION(18, 2477, 2485, 2486, 11);
    DEBRIS(18, 0, 45, 1, 5, 0);
    DEBRIS(18, 1, 71, 1, 3, 0);
    DEBRIS(18, 2, 71, 1, 4, 0);
    DEBRIS(18, 3, 71, 1, 5, 0);
    DEBRIS(18, 4, 71, 1, 4, 0);
    DEBRIS(18, 5, 71, 1, 4, 0);
    DEBRIS(18, 6, 71, 1, 5, 0);
    SOUNDS(18, 40, 41, 42, 43, 44, 45, 40, 41);

    ANIMATION(19, 2477, 2485, 2486, 11);
    DEBRIS(19, 0, 46, 1, 5, 0);
    DEBRIS(19, 1, 71, 1, 3, 0);
    DEBRIS(19, 2, 71, 1, 4, 0);
    DEBRIS(19, 3, 71, 1, 5, 0);
    DEBRIS(19, 4, 71, 1, 4, 0);
    DEBRIS(19, 5, 71, 1, 4, 0);
    DEBRIS(19, 6, 71, 1, 5, 0);
    SOUNDS(19, 40, 41, 42, 43, 44, 45, 40, 41);

    ANIMATION(20, 2477, 2485, 2486, 11);
    DEBRIS(20, 0, 47, 1, 5, 0);
    DEBRIS(20, 1, 71, 1, 3, 0);
    DEBRIS(20, 2, 71, 1, 4, 0);
    DEBRIS(20, 3, 71, 1, 5, 0);
    DEBRIS(20, 4, 71, 1, 4, 0);
    DEBRIS(20, 5, 71, 1, 4, 0);
    DEBRIS(20, 6, 71, 1, 5, 0);
    SOUNDS(20, 40, 41, 42, 43, 44, 45, 40, 41);

    ANIMATION(21, 2477, 2485, 2486, 11);
    DEBRIS(21, 0, 48, 1, 5, 0);
    DEBRIS(21, 1, 71, 1, 3, 0);
    DEBRIS(21, 2, 71, 1, 4, 0);
    DEBRIS(21, 3, 71, 1, 5, 0);
    DEBRIS(21, 4, 71, 1, 4, 0);
    DEBRIS(21, 5, 71, 1, 4, 0);
    DEBRIS(21, 6, 71, 1, 5, 0);
    SOUNDS(21, 40, 41, 42, 43, 44, 45, 40, 41);

    ANIMATION(22, 2477, 2485, 2486, 11);
    DEBRIS(22, 0, 49, 1, 5, 0);
    DEBRIS(22, 1, 71, 1, 3, 0);
    DEBRIS(22, 2, 71, 1, 4, 0);
    DEBRIS(22, 3, 71, 1, 5, 0);
    DEBRIS(22, 4, 71, 1, 4, 0);
    DEBRIS(22, 5, 71, 1, 4, 0);
    DEBRIS(22, 6, 71, 1, 5, 0);
    SOUNDS(22, 40, 41, 42, 43, 44, 45, 40, 41);

    ANIMATION(23, 2477, 2485, 2486, 11);
    DEBRIS(23, 0, 50, 1, 5, 0);
    DEBRIS(23, 1, 71, 1, 3, 0);
    DEBRIS(23, 2, 71, 1, 4, 0);
    DEBRIS(23, 3, 71, 1, 5, 0);
    DEBRIS(23, 4, 71, 1, 4, 0);
    DEBRIS(23, 5, 71, 1, 4, 0);
    DEBRIS(23, 6, 71, 1, 5, 0);
    SOUNDS(23, 40, 41, 42, 43, 44, 45, 40, 41);

    ANIMATION(24, 2477, 2485, 2486, 11);
    DEBRIS(24, 0, 51, 1, 5, 0);
    DEBRIS(24, 1, 71, 1, 3, 0);
    DEBRIS(24, 2, 71, 1, 4, 0);
    DEBRIS(24, 3, 71, 1, 5, 0);
    DEBRIS(24, 4, 71, 1, 4, 0);
    DEBRIS(24, 5, 71, 1, 4, 0);
    DEBRIS(24, 6, 71, 1, 5, 0);
    SOUNDS(24, 40, 41, 42, 43, 44, 45, 40, 41);

    ANIMATION(25, 1362, 1363, 1363, 0);
    SOUNDS(25, 103, 104, 103, 104, 103, 104, 103, 104);

    ANIMATION(26, 2772, 2780, 2781, 27);
    DEBRIS(26, 1, 71, 1, 3, 0);
    DEBRIS(26, 2, 71, 1, 4, 0);
    DEBRIS(26, 3, 71, 1, 5, 0);
    DEBRIS(26, 4, 71, 1, 4, 0);
    DEBRIS(26, 5, 71, 1, 4, 0);
    DEBRIS(26, 6, 71, 1, 5, 0);
    SOUNDS(26, 75, 76, 77, 78, 75, 76, 77, 78);

    ANIMATION(27, 2772, 2780, 2781, 27);

    ANIMATION(28, 1516, 1516, 1516, 29);
    SOUNDS(28, 103, 104, 103, 104, 103, 104, 103, 104);

    ANIMATION(29, 1517, 1521, 1521, 0);
    DEBRIS(29, 0, 59, 1, 4, 0);
    DEBRIS(29, 1, 60, 2, 3, 0);
    DEBRIS(29, 2, 61, 2, 5, 0);
    DEBRIS(29, 3, 62, 2, 3, 0);
    DEBRIS(29, 4, 63, 2, 2, 0);
    DEBRIS(29, 5, 64, 2, 4, 0);
    DEBRIS(29, 6, 65, 2, 4, 0);
    DEBRIS(29, 7, 62, 2, 3, 0);
    DEBRIS(29, 8, 63, 2, 2, 0);
    DEBRIS(29, 9, 64, 2, 4, 0);
    DEBRIS(29, 10, 65, 1, 2, 0);
    SOUNDS(29, 103, 104, 103, 104, 103, 104, 103, 104);

    ANIMATION(30, 1524, 1524, 1524, 0);

    ANIMATION(31, 1525, 1525, 1525, 0);
    DEBRIS(31, 0, 4, 1, 5, 1);
    DEBRIS(31, 1, 5, 1, 4, 1);
    DEBRIS(31, 2, 6, 1, 6, 1);
    DEBRIS(31, 3, 7, 1, 5, 1);
    DEBRIS(31, 4, 8, 1, 5, 1);
    DEBRIS(31, 5, 9, 1, 6, 1);
    DEBRIS(31, 6, 10, 1, 5, 1);
    DEBRIS(31, 7, 11, 1, 4, 1);
    DEBRIS(31, 8, 7, 1, 4, 1);
    DEBRIS(31, 9, 8, 1, 5, 1);
    DEBRIS(31, 10, 9, 1, 4, 1);
    DEBRIS(31, 11, 10, 1, 3, 1);
    SOUNDS(31, 100, 101, 102, 100, 101, 102, 100, 101);

    ANIMATION(32, 1402, 1402, 1402, 0);

    ANIMATION(33, 1400, 1400, 1400, 0);

    ANIMATION(34, 1392, 1392, 1392, 35);

    ANIMATION(35, 1393, 1393, 1393, 36);

    ANIMATION(36, 1393, 1393, 1393, 0);

    ANIMATION(37, 1398, 1398, 1398, 42);

    ANIMATION(38, 1291, 1291, 1291, 0);
    DEBRIS(38, 0, 3, 1, 6, 0);
    DEBRIS(38, 1, 3, 1, 5, 0);
    DEBRIS(38, 2, 3, 1, 5, 0);
    DEBRIS(38, 3, 3, 1, 5, 0);
    DEBRIS(38, 4, 3, 1, 5, 0);
    DEBRIS(38, 5, 3, 1, 5, 0);
    DEBRIS(38, 6, 4, 1, 6, 1);
    DEBRIS(38, 7, 5, 1, 4, 1);
    DEBRIS(38, 8, 6, 1, 4, 1);
    DEBRIS(38, 9, 7, 1, 4, 1);
    DEBRIS(38, 10, 8, 1, 5, 1);
    DEBRIS(38, 11, 9, 1, 5, 1);
    SOUNDS(38, 95, 96, 97, 98, 95, 96, 97, 98);

    ANIMATION(39, 957, 966, 0, 0);
    SOUNDS(39, 95, 96, 97, 98, 95, 96, 97, 98);

    ANIMATION(40, 917, 926, 0, 0);
    DEBRIS(40, 0, 53, 1, 5, 0);
    DEBRIS(40, 1, 54, 1, 6, 1);
    DEBRIS(40, 2, 55, 1, 6, 0);
    DEBRIS(40, 3, 56, 1, 5, 1);
    DEBRIS(40, 4, 57, 1, 4, 0);
    DEBRIS(40, 5, 56, 1, 5, 0);
    DEBRIS(40, 6, 55, 1, 6, 1);
    DEBRIS(40, 7, 58, 1, 5, 0);
    DEBRIS(40, 8, 53, 1, 5, 1);
    DEBRIS(40, 9, 57, 1, 4, 0);
    DEBRIS(40, 10, 55, 1, 5, 0);
    DEBRIS(40, 11, 56, 1, 5, 0);
    SOUNDS(40, 95, 96, 97, 98, 95, 96, 97, 98);

    ANIMATION(41, 910, 916, 0, 0);
    DEBRIS(41, 0, 53, 1, 5, 1);
    DEBRIS(41, 1, 54, 1, 4, 1);
    DEBRIS(41, 2, 55, 1, 4, 1);
    DEBRIS(41, 3, 56, 1, 5, 1);
    DEBRIS(41, 4, 57, 1, 4, 1);
    DEBRIS(41, 5, 58, 1, 4, 1);
    DEBRIS(41, 6, 56, 1, 5, 1);
    DEBRIS(41, 7, 55, 1, 4, 1);
    DEBRIS(41, 8, 32, 1, 4, 1);
    DEBRIS(41, 9, 33, 1, 4, 1);
    DEBRIS(41, 10, 34, 1, 4, 1);
    DEBRIS(41, 11, 31, 1, 5, 1);
    SOUNDS(41, 95, 96, 97, 98, 95, 96, 97, 98);

    ANIMATION(42, 827, 832, 0, 0);
    DEBRIS(42, 0, 52, 1, 4, 0);
    DEBRIS(42, 1, 53, 0, 6, 0);
    DEBRIS(42, 2, 54, 0, 4, 0);
    DEBRIS(42, 3, 55, 0, 4, 0);
    DEBRIS(42, 4, 56, 0, 3, 0);
    DEBRIS(42, 5, 57, 0, 2, 0);
    DEBRIS(42, 6, 58, 0, 3, 0);
    DEBRIS(42, 7, 52, 1, 4, 0);
    DEBRIS(42, 8, 52, 1, 6, 0);
    DEBRIS(42, 9, 52, 1, 5, 0);
    SOUNDS(42, 95, 96, 97, 98, 95, 96, 97, 98);

    ANIMATION(43, 886, 890, 890, 43);

    ANIMATION(44, 942, 944, 944, 44);

    ANIMATION(45, 945, 947, 947, 45);

    ANIMATION(46, 2662, 2670, 2671, 47);
    SOUNDS(46, 89, 90, 91, 92, 89, 90, 91, 92);

    ANIMATION(47, 2662, 2670, 2671, 47);

    ANIMATION(48, 866, 869, 0, 0);
    SOUNDS(48, 80, 80, 80, 80, 80, 80, 80, 80);

    ANIMATION(49, 1200, 1205, 1206, 0);
    DEBRIS(49, 0, 75, 1, 4, 0);
    DEBRIS(49, 1, 76, 1, 3, 0);
    DEBRIS(49, 2, 77, 1, 3, 0);
    DEBRIS(49, 3, 78, 1, 3, 0);
    DEBRIS(49, 4, 75, 1, 3, 0);
    DEBRIS(49, 5, 76, 1, 3, 0);
    DEBRIS(49, 6, 77, 1, 3, 0);
    DEBRIS(49, 7, 78, 1, 3, 0);
    DEBRIS(49, 8, 75, 1, 3, 0);
    DEBRIS(49, 9, 76, 1, 3, 0);
    DEBRIS(49, 10, 77, 1, 3, 0);
    DEBRIS(49, 11, 78, 1, 3, 0);
    SOUNDS(49, 95, 96, 97, 98, 95, 96, 97, 98);

    ANIMATION(50, 1014, 1019, 0, 0);
    DEBRIS(50, 0, 59, 1, 4, 0);
    DEBRIS(50, 1, 60, 2, 3, 0);
    DEBRIS(50, 2, 61, 2, 5, 0);
    DEBRIS(50, 3, 62, 2, 3, 0);
    DEBRIS(50, 4, 63, 2, 2, 0);
    DEBRIS(50, 5, 64, 2, 4, 0);
    DEBRIS(50, 6, 65, 2, 4, 0);
    DEBRIS(50, 7, 62, 2, 3, 0);
    DEBRIS(50, 8, 63, 2, 2, 0);
    DEBRIS(50, 9, 64, 2, 4, 0);
    DEBRIS(50, 10, 72, 0, 2, 0);
    DEBRIS(50, 11, 73, 0, 2, 0);
    SOUNDS(50, 103, 104, 103, 104, 103, 104, 103, 104);

    ANIMATION(51, 1008, 1013, 1013, 51);

    ANIMATION(52, 358, 361, 361, 0);

    ANIMATION(53, 1014, 1019, 0, 0);
    DEBRIS(53, 0, 59, 1, 4, 0);
    DEBRIS(53, 1, 60, 2, 3, 0);
    DEBRIS(53, 2, 61, 2, 5, 0);
    DEBRIS(53, 3, 62, 2, 3, 0);
    DEBRIS(53, 4, 63, 2, 2, 0);
    DEBRIS(53, 5, 64, 2, 4, 0);
    DEBRIS(53, 6, 65, 2, 4, 0);
    DEBRIS(53, 7, 62, 2, 3, 0);
    DEBRIS(53, 8, 63, 2, 2, 0);
    DEBRIS(53, 9, 64, 2, 4, 0);
    DEBRIS(53, 10, 65, 1, 2, 0);
    DEBRIS(53, 11, 74, 0, 2, 0);
    SOUNDS(53, 103, 104, 103, 104, 103, 104, 103, 104);

    ANIMATION(54, 2552, 2560, 2561, 6);
    DEBRIS(54, 0, 37, 1, 5, 0);
    DEBRIS(54, 1, 88, 0, 3, 0);
    DEBRIS(54, 2, 88, 1, 4, 0);
    DEBRIS(54, 3, 88, 1, 5, 0);
    DEBRIS(54, 4, 88, 1, 4, 0);
    DEBRIS(54, 5, 88, 1, 4, 0);
    DEBRIS(54, 6, 88, 1, 5, 0);
    DEBRIS(54, 7, 88, 1, 5, 0);
    DEBRIS(54, 8, 88, 1, 3, 0);
    SOUNDS(54, 60, 61, 62, 63, 60, 61, 62, 63);

    ANIMATION(55, 1014, 1019, 0, 0);
    DEBRIS(55, 0, 59, 1, 4, 0);
    DEBRIS(55, 1, 60, 2, 3, 0);
    DEBRIS(55, 2, 61, 2, 5, 0);
    DEBRIS(55, 3, 62, 2, 3, 0);
    DEBRIS(55, 4, 63, 2, 2, 0);
    DEBRIS(55, 5, 64, 2, 4, 0);
    DEBRIS(55, 6, 65, 2, 4, 0);
    DEBRIS(55, 7, 62, 2, 3, 0);
    DEBRIS(55, 8, 63, 2, 2, 0);
    DEBRIS(55, 9, 64, 2, 4, 0);
    DEBRIS(55, 10, 65, 1, 2, 0);
    DEBRIS(55, 11, 62, 1, 3, 0);
    SOUNDS(55, 103, 104, 103, 104, 103, 104, 103, 104);

    ANIMATION(56, 1213, 1218, 863, 0);
    DEBRIS(56, 0, 75, 1, 4, 0);
    DEBRIS(56, 1, 76, 1, 3, 0);
    DEBRIS(56, 2, 77, 1, 3, 0);
    DEBRIS(56, 3, 78, 1, 3, 0);
    DEBRIS(56, 4, 75, 1, 3, 0);
    DEBRIS(56, 5, 76, 1, 3, 0);
    DEBRIS(56, 6, 77, 1, 3, 0);
    DEBRIS(56, 7, 78, 1, 3, 0);
    DEBRIS(56, 8, 75, 1, 3, 0);
    DEBRIS(56, 9, 76, 1, 3, 0);
    DEBRIS(56, 10, 77, 1, 3, 0);
    DEBRIS(56, 11, 78, 1, 3, 0);
    SOUNDS(56, 95, 96, 97, 98, 95, 96, 97, 98);

    ANIMATION(57, 1219, 1219, 1219, 59);
    DEBRIS(57, 0, 79, 3, 6, 0);
    DEBRIS(57, 1, 80, 2, 5, 0);
    DEBRIS(57, 2, 81, 3, 5, 1);
    DEBRIS(57, 3, 79, 2, 5, 1);
    DEBRIS(57, 4, 80, 4, 6, 0);
    DEBRIS(57, 5, 81, 3, 5, 1);
    DEBRIS(57, 6, 79, 3, 6, 0);
    DEBRIS(57, 7, 80, 4, 5, 1);
    DEBRIS(57, 8, 81, 2, 6, 0);
    DEBRIS(57, 9, 80, 3, 5, 1);
    SOUNDS(57, 100, 101, 102, 100, 101, 102, 100, 101);

    ANIMATION(58, 1233, 1236, 1236, 58);

    ANIMATION(59, 1220, 1220, 1220, 0);
    SOUNDS(59, 100, 101, 102, 100, 101, 102, 100, 101);

    ANIMATION(60, 974, 977, 977, 0);

    ANIMATION(61, 1408, 1408, 0, 0);
    DEBRIS(61, 0, 62, 1, 3, 0);
    DEBRIS(61, 1, 63, 1, 3, 0);
    DEBRIS(61, 2, 64, 1, 3, 0);
    DEBRIS(61, 3, 65, 1, 3, 0);
    DEBRIS(61, 4, 62, 1, 3, 0);
    DEBRIS(61, 5, 63, 1, 3, 0);
    SOUNDS(61, 103, 104, 103, 104, 103, 104, 103, 104);

    ANIMATION(62, 1426, 1431, 187, 62);

    ANIMATION(63, 1419, 1422, 1387, 63);

    ANIMATION(64, 1237, 1237, 1237, 0);
    DEBRIS(64, 0, 82, 1, 3, 1);
    DEBRIS(64, 1, 82, 1, 3, 1);
    DEBRIS(64, 2, 82, 1, 3, 1);
    SOUNDS(64, 103, 104, 103, 104, 103, 104, 103, 104);

    ANIMATION(65, 364, 364, 364, 0);
    DEBRIS(65, 0, 84, 1, 4, 0);
    DEBRIS(65, 1, 85, 1, 4, 0);
    DEBRIS(65, 2, 86, 1, 4, 0);
    DEBRIS(65, 3, 87, 1, 4, 0);
    DEBRIS(65, 4, 71, 1, 3, 0);
    DEBRIS(65, 5, 71, 1, 3, 0);
    DEBRIS(65, 6, 71, 1, 4, 0);
    DEBRIS(65, 7, 71, 2, 5, 0);
    DEBRIS(65, 8, 71, 1, 4, 0);

    ANIMATION(66, 807, 810, 0, 0);
    SOUNDS(66, 163, 163, 163, 163, 163, 163, 163, 163);

    ANIMATION(67, 1509, 1509, 1509, 67);
    DEBRIS(67, 0, 42, 0, 5, 1);
    DEBRIS(67, 1, 42, 0, 5, 1);
    DEBRIS(67, 2, 42, 0, 5, 1);
    DEBRIS(67, 3, 42, 0, 5, 1);
    DEBRIS(67, 4, 42, 0, 5, 1);
    DEBRIS(67, 5, 42, 0, 5, 1);
    DEBRIS(67, 6, 42, 0, 5, 1);
    DEBRIS(67, 7, 42, 0, 5, 1);
    DEBRIS(67, 8, 42, 0, 5, 1);
    DEBRIS(67, 9, 42, 0, 5, 1);

    ANIMATION(68, 1255, 1259, 0, 0);
    SOUNDS(68, 119, 119, 119, 119, 123, 123, 123, 123);

    ANIMATION(69, 2288, 2292, 2292, 69);

    ANIMATION(70, 2552, 2560, 2561, 6);
    DEBRIS(70, 0, 88, 0, 3, 0);
    DEBRIS(70, 1, 88, 1, 3, 0);
    DEBRIS(70, 2, 88, 1, 4, 0);
    DEBRIS(70, 3, 88, 1, 5, 0);
    DEBRIS(70, 4, 88, 1, 4, 0);
    DEBRIS(70, 5, 88, 1, 4, 0);
    DEBRIS(70, 6, 88, 1, 5, 0);
    DEBRIS(70, 7, 88, 1, 5, 0);
    SOUNDS(70, 60, 61, 62, 63, 60, 61, 62, 63);

    ANIMATION(71, 1450, 1450, 1450, 0);

    ANIMATION(72, 1449, 1449, 1449, 0);

    ANIMATION(73, 1437, 1437, 1437, 0);
}
