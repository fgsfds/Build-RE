/* Restored from the original Deer RDH.EXE instructions; see docs/RDH.md. */
int game_random(void);
#pragma aux game_random modify exact [eax]
int ambient_ready(int);
#pragma aux ambient_ready modify exact [eax]
void play_sound(short);
#pragma aux play_sound modify exact [eax]
/* Keep the zone selector in ECX and end the EDX remainder's lifetime
 * before dispatch. This constraint emits no instructions. */
int zone_ecx(int);
#pragma aux zone_ecx = parm nomemory [ecx] value [ecx] modify exact [edx];

void ambient_loop_poll(int zone)
{
    int number;
    number = game_random() & 63;
    if (number == 32 && ambient_ready(20)) {
        number = game_random() % 5;
        switch (zone_ecx(zone)) {
            case 0:
            case 4:
                number += 60;
                break;
            case 1:
            case 5:
                number += 65;
                break;
            case 2:
                number += 70;
                break;
            case 3:
                number += 75;
                break;
            default:
                return;
        }
        play_sound((short)number);
    }
}
