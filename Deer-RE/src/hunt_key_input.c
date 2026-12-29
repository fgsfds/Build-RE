/* Restored from the original Deer RDH.EXE instructions; see docs/RDH.md. */
struct control_info {int dx,dy,dz,dyaw,dpitch,droll;};
struct player {char prefix[0x2d4];short newowner;char gap2d6[0x266];unsigned char gm;char gap53d[0xe2];int mode;};
extern struct player players[16];
extern volatile unsigned char KB_KeyDown[128];
extern unsigned char input_blocked,menu_blocked,ready_to_send;
extern int multimode,record_state,hunt_request,level;
extern int hunt_request_value;
extern short myconnectindex,view_player;
void get_control_input(struct control_info *);
#pragma aux get_control_input modify exact [eax]
void handle_hunt_keys(void);
#pragma aux handle_hunt_keys modify exact [eax]
void flush_keyboard(void);
#pragma aux flush_keyboard modify exact [eax]
void stop_all_sounds(void);
#pragma aux stop_all_sounds modify exact [eax]
void change_menu(short);
#pragma aux change_menu modify exact [eax]
void select_hunt_weapon(short,int);
#pragma aux select_hunt_weapon modify exact [eax]
void hunt_player_sound(unsigned short);
#pragma aux hunt_player_sound modify exact [eax]
void hunt_action0_0(void);
#pragma aux hunt_action0_0 modify exact [eax]
void hunt_action0_1(void);
#pragma aux hunt_action0_1 modify exact [eax]
void hunt_action0_2(void);
#pragma aux hunt_action0_2 modify exact [eax]
void hunt_action0_3(void);
#pragma aux hunt_action0_3 modify exact [eax]
void hunt_action1_0(void);
#pragma aux hunt_action1_0 modify exact [eax]
void hunt_action1_1(void);
#pragma aux hunt_action1_1 modify exact [eax]
void hunt_action1_2(void);
#pragma aux hunt_action1_2 modify exact [eax]
void hunt_action1_3(void);
#pragma aux hunt_action1_3 modify exact [eax]
void hunt_action2_0(void);
#pragma aux hunt_action2_0 modify exact [eax]
void hunt_action2_1(void);
#pragma aux hunt_action2_1 modify exact [eax]
void hunt_action2_2(void);
#pragma aux hunt_action2_2 modify exact [eax]
void hunt_action2_3(void);
#pragma aux hunt_action2_3 modify exact [eax]
/* Reads and resets retain the original key order, menu gates and action calls. */
void hunt_key_input(void) {
    struct control_info info;
    get_control_input(&info);
    if(KB_KeyDown[101] || KB_KeyDown[56] || KB_KeyDown[54] || KB_KeyDown[42]) return;
    handle_hunt_keys();
    if((KB_KeyDown[1] || hunt_request) && !input_blocked && !menu_blocked && players[myconnectindex].newowner==-1 && (players[myconnectindex].gm&1)!=1 && !(players[myconnectindex].gm&16)) {
        flush_keyboard();
        stop_all_sounds();
        if(multimode<2 && record_state!=2) ready_to_send=0;
        if(players[myconnectindex].gm&4) {
            if(hunt_request) {
                hunt_request=0;
                change_menu((short)hunt_request_value);
            }
            else change_menu(50);
        }
        view_player=myconnectindex;
        players[myconnectindex].gm|=1;
        KB_KeyDown[1]=0;
    }
    if(KB_KeyDown[59]) {
        KB_KeyDown[59]=0;
        switch(players[myconnectindex].mode) {
            case 0:
            hunt_action0_0();
            break;
            case 1:
            case 2:
            hunt_action0_1();
            break;
            case 3:
            hunt_action0_2();
            break;
            case 4:
            hunt_action0_3();
            break;
        }
    }
    if(KB_KeyDown[60]) {
        KB_KeyDown[60]=0;
        switch(players[myconnectindex].mode) {
            case 0:
            hunt_action1_0();
            break;
            case 1:
            case 2:
            hunt_action1_1();
            break;
            case 3:
            hunt_action1_2();
            break;
            case 4:
            hunt_action1_3();
            break;
        }
    }
    if(KB_KeyDown[61]) {
        KB_KeyDown[61]=0;
        switch(players[myconnectindex].mode) {
            case 0:
            hunt_action2_0();
            break;
            case 1:
            case 2:
            hunt_action2_1();
            break;
            case 3:
            hunt_action2_2();
            break;
            case 4:
            hunt_action2_3();
            break;
        }
    }
    if(KB_KeyDown[62]) {
        KB_KeyDown[62]=0;
        select_hunt_weapon(myconnectindex,level);
    }
    if(KB_KeyDown[63]) {
        KB_KeyDown[63]=0;
        hunt_player_sound(40);
    }
    if(KB_KeyDown[64]) {
        KB_KeyDown[64]=0;
        hunt_player_sound(42);
    }
    if(KB_KeyDown[65]) {
        KB_KeyDown[65]=0;
        hunt_player_sound(41);
    }
    if(KB_KeyDown[66]) {
        KB_KeyDown[66]=0;
        hunt_player_sound(43);
    }
    if(KB_KeyDown[31]) KB_KeyDown[31]=0;
}
