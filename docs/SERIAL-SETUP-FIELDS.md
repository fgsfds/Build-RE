# Setup-selected serial hardware-address words

The original setup producer establishes supported COM2 and COM4 configuration
inputs. The game's original indexed word consumer identifies two additional
hardware I/O base fields, four bytes per release. Source emits named short
initializers 0x2f8/0x2e8. No executable or archived binary payload is a build input.

## Original package and producer

The [December demo package](https://dukeworld.duke4.net/2001-current/rtcm/powerslave-shareware/pwrslavesw.zip)
is listed by the [binary inventory](https://github.com/fgsfds/dos-build-exe-archive/blob/main/reference/binary-inventory.md#powerslave--exhumed).
Its size is 12,370,418 and SHA-256 is
`2aecbd67c62ca72ec80fe283a3ec00fa53dbf379dbd4a40d39693cbbbb9da692`.
The embedded 784,019-byte PS.EXE matches the archived demo pin
`9ad34c278dfd777dfd80d388e67e39dc640163637d9695a51e4da056871fe728`.
Selected ZIP members were CRC-checked during extraction. They were analyzed
statically; no setup or game executable was run.

| Original member | Size | SHA-256 |
| --- | ---: | --- |
| SETUP.EXE | 404744 | `e83aa058a322c0ed7a0794ecd28fbbc5b4ea0c24a7b982b53d1a19748a9c3688` |
| MENU.EXE | 406173 | `9b1bca475d4423e6c0d4e8e69ed7b7b96069f0a77374c5f1589c7f24661f6048` |

SETUP.BAT calls MENU.EXE. Both two-object LEs retain local and type records for
`C:\PS\SETUP\menu_lib.c`, `menus.c` and `config.c`. They declare EnterValueType
as 26 bytes, with ptr at 10, minimum at 18 and maximum at 22; bounds are int32.
The first entry in PortSetupSection2 is labeled "Change COM Port", points to
ComPort, and sets valuetype 0, minimum 1 and maximum 4. PortSetupMenu contains the
section pointer and is referenced from the modem and serial game sections.

ChooseEntry dispatch 6 reads the two bounds and passes the variable's pointer
to MenuInputValue. Its signed comparisons accept values between the bounds
before storing the parsed dword. Thus 2 and 4 are supported inputs. Blank input
has a separate -1 sentinel path; this evidence does not describe every possible
configuration value or the maximum allocation of the game's table.

WriteSetup loads that exact ComPort dword and passes it to WriteScriptNumber
with key "ComPort", immediately after WriteScriptSectionHeader("Comm Setup").
Both producers and all three target games initialize their configuration
filename to SETUP.CFG.

| Producer location | SETUP.EXE | MENU.EXE |
| --- | --- | --- |
| ComPort | DS8d48 | DS8eb0 |
| Change COM Port entry | DS5e0c | DS5e86 |
| PortSetupMenu | DS5ea4 | DS5f1e |

These addresses are hexadecimal object-relative offsets. The original Watcom
types and relocated menu pointers establish field interpretation; labels alone
are not used as proof.

## The three target consumers

In each target, config.c passes the same key and section to ReadScriptNumber,
then stores the low word to nCommPort. InitSerial loads that signed word and
reads a word at nComPorts+2*(port-1). It passes the selected I/O base to
Open_Serial, whose receiver stores the hardware base in Open_Port. The biased
LE operand nComPorts-2 remains unchanged. The values 2/4 therefore identify the
two individual word reads at table offsets 2/6.

| Target | COM2 origin | COM4 origin |
| --- | --- | --- |
| US retail | ae17 | ae1b |
| EU retail | ac67 | ac6b |
| September | b00f | b013 |

All are hexadecimal Object 3 offsets. The words are 0x02f8 and 0x02e8 respectively.
Their SHA-256 pins are
`c5e25216381c2c9f5d08b3712324d30d42f8b87f8f0b0a8fadec33431a250071` and
`180654ed10bf124903ccf90d4a3b6851404b89c45bd430732578dc470f773ce1`.
Every field lies inside its original serial.c contribution and has no outgoing
LE operand or direct incoming target. The indirect lookup keeps its original
descriptor, value and target.

The existing COM1/COM3 fields remain separate. These additions establish two
more word cells, without declaring a table maximum or merging the following
retry counter into it. The typed model checks exact selectors 36/37, origin
bindings, widths, values, classification and absence of fixups. Source checks
need neither historical setup binaries nor the game originals.
