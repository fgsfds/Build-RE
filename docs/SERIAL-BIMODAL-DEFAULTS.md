# Retained bimodal serial defaults

Three retained serial variables restore four data bytes per release. Their
declarations come from Dan Teven's Rational Systems DOS/4GW bimodal-interrupt
example, dated March 26, 1992, preserved as
[BIMODAL.C](https://github.com/btb/watcom/blob/e68e6c1b262c619a8043194c30cd314c0d6a457c/SRC/GOODIES/BIMODAL.C).
The complete 7,076-byte source has Git blob
`e879eefd422ae476240f749717138d90f59c6526` and SHA-256
`e05d386c93ee965c8a54a7adcb9dfba34224190f37cf09013e491f2a42e5704b`.

| Original declaration | Initial value | Stored bytes |
| --- | --- | ---: |
| unsigned char com_id | COM1 = 1 | 1 |
| unsigned char com_int | IRQ4 vector = 0x0C | 1 |
| unsigned short com_port | COM1 base = 0x3F8 | 2 |

These exact three Watcom names occur consecutively in each target's serial.c
DATA contribution. The complete four-byte initializer and each named origin
match the published declarations. This supplies the widths that the earlier
consumer census could not establish. No width is inferred from the distance
to the next debug symbol.

The sample also declares `pmhandler`, `rmhandler` and `com_port_low`. Its setup
allocates DOS memory with DPMI service 0x0100, patches the real-mode port word,
copies the handler, saves protected/real vectors with 0x0204/0x0200, installs
them with 0x0205/0x0201 and locks protected storage with 0x0600. The game's
restored serial setup preserves this distinctive split-handler structure and
the same port-patch name. It selects the active port through `_Open_Port`,
leaving the original default declarations unreferenced.

The game has adapted the sample: it allocates 4,096 DOS bytes and copies a
512-byte handler instead of the sample's 128 bytes, and its handlers operate
receive/transmit buffers. This establishes a narrow transfer of the three
retained declarations, not complete sample or compiler identity. Other unused
network globals, serial fields and neighboring padding remain excluded.

| Release | com_id | com_int | com_port |
| --- | ---: | ---: | ---: |
| US retail | 44550 | 44551 | 44552 |
| EU retail | 44118 | 44119 | 44120 |
| September 24 | 45056 | 45057 | 45058 |

Offsets are decimal Object 3 addresses. All original files are independently
pinned. The restored fields lie entirely in previously unregistered storage;
no LE source operand intersects them and no incoming LE target lands inside.
Their lack of consumers is preserved. The assembly declares the two bytes
and one word symbolically, and the verifier checks each named field separately.
The independent constructor reads no historical sample, binary, or research
packet to produce them.
