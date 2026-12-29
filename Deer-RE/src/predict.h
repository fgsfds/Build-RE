#ifndef DEER_PREDICT_H
#define DEER_PREDICT_H

/* The simulation, prediction and network sender each have a cursor. */
extern int move_fifo_plc, fake_move_fifo_plc, move_fifo_send_plc;
extern int move_fifo_end[16];

extern int myx, omyx, myxvel, myy, omyy, myyvel, myz, omyz, myzvel;
extern short myang, omyang, mycursectnum, myhoriz, omyhoriz, myhorizoff, omyhorizoff;
extern short myjumpingcounter;
extern char myjumpingtoggle, myonground, myhardlanding, myreturntocenter;

/* Backups are indexed by the low eight bits of the prediction cursor. */
extern int myxbak[256], myybak[256], myzbak[256], myhorizbak[256];
extern short myangbak[256];

#endif
