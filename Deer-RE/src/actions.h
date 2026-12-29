/* The action order is shared by the setup file and CONTROL_DefineFlag. */
#ifndef DEER_ACTIONS_H
#define DEER_ACTIONS_H

#define GAME_ACTIONS(X) \
    X(Move_Forward) \
    X(Move_Backward) \
    X(Turn_Left) \
    X(Turn_Right) \
    X(Strafe) \
    X(Fire) \
    X(Open) \
    X(Run) \
    X(AutoRun) \
    X(Jump) \
    X(Crouch) \
    X(Look_Up) \
    X(Look_Down) \
    X(Look_Left) \
    X(Look_Right) \
    X(Strafe_Left) \
    X(Strafe_Right) \
    X(Aim_Up) \
    X(Aim_Down) \
    X(Weapon_1) \
    X(Weapon_2) \
    X(Weapon_3) \
    X(Weapon_4) \
    X(Weapon_5) \
    X(Weapon_6) \
    X(Weapon_7) \
    X(Weapon_8) \
    X(Weapon_9) \
    X(Weapon_10) \
    X(Inventory) \
    X(Inventory_Left) \
    X(Inventory_Right) \
    X(Beer) \
    X(CowPie) \
    X(Yeehaa) \
    X(Whiskey) \
    X(TurnAround) \
    X(SendMessage) \
    X(Map) \
    X(Shrink_Screen) \
    X(Enlarge_Screen) \
    X(Center_View) \
    X(Holster_Weapon) \
    X(Show_Opponents_Weapon) \
    X(Map_Follow_Mode) \
    X(See_Coop_View) \
    X(Mouse_Aiming) \
    X(Toggle_Crosshair) \
    X(Moonshine) \
    X(LockView) \
    X(Next_Weapon) \
    X(Previous_Weapon)

#define ACTION_ID(name) gamefunc_##name,
enum game_action {
    GAME_ACTIONS(ACTION_ID)
    ACTION_COUNT
};
#undef ACTION_ID

/* The Watcom register-library stricmp advances EDX and returns in EAX.
 * It saves EBX and ECX and never changes a segment register. */
int stricmp(const char *, const char *);
#pragma aux stricmp modify exact [eax edx];

extern const char *action_names[ACTION_COUNT];
const char *action_name(int index);
int action_lookup(const char *name);
#pragma aux action_lookup parm [eax] value [eax] modify exact [eax];
int analog_lookup(const char *name);
#pragma aux analog_lookup parm [eax] value [eax] modify exact [eax];

#endif
