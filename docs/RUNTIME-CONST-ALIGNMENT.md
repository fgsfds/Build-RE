# Historical runtime constant contribution alignment

Four additional boundaries contribute eight source-generated alignment bytes
per release. `archived_const_alignment.s` uses the same minimal DWORD fill
formula. These bytes earn alignment credit and no instruction credit.

## Archived declarations and complete contents

The Watcom 10.0 GA ZIP is pinned by the
[published media ledger](https://github.com/second-impressions/watcom-compilers/blob/main/scripts/SHA256SUMS):
SHA-256 `8e5869e78cda5c42b1fd5aa0675abe52ed03217b4f835bfe4a9dc133d26158aa`.
Its `LIB386/DOS/clib3r.lib` has SHA-256
`6f250d0e791ba05c6857d57de1ac5e65b6a5db7cb390a7e8f48035e5a4bd4363`.
The archive and library were verified in full. This alignment study used
them for analysis. The [cache, recording and RGB tests](../experiments/conventional/README.md)
also link this library. The three complete builds use no vendor library.

| Preceding member | Segment | Declared bytes | Following member | Fill bytes |
| --- | --- | ---: | --- | ---: |
| strerror | CONST | 317 | abort | 3 |
| abort | CONST | 23 | tzset | 1 |
| tzset | CONST | 3 | noefgfmt | 1 |
| asctime | CONST2 | 57 | bits (retail), istable (September) | 3 |

Every preceding and following contribution declares DWORD-aligned PUBLIC USE32
storage with the same segment name. Every complete preceding body matches its
original contribution, and every complete successor body matches at the next
boundary. No fixup occurs in any of those archived constant contributions.
The original debug ranges agree with the linked origins and declared lengths.
No outgoing LE operand or incoming target intersects any proposed fill byte.

The [linker piece placement and zero-fill rules](WATCOM-DATA-ALIGNMENT.md)
therefore generate the gaps. This evidence concerns these specific constant
contributions, not whole-member identity or a game compiler-version pin.

## Original fill intervals

| Contribution end | US retail | EU retail | September 24 |
| --- | --- | --- | --- |
| strerror | `62bd..62c0` | `60d1..60d4` | `64e9..64ec` |
| abort | `62d7..62d8` | `60eb..60ec` | `6503..6504` |
| tzset | `62db..62dc` | `60ef..60f0` | `6507..6508` |
| asctime | `648d..6490` | `63a9..63ac` | `65b5..65b8` |

Addresses are hexadecimal Object3 offsets; intervals are half-open. The
September asctime successor is genuinely different: it is istable rather than
bits. Its own archived CONST2 declaration and complete matching body establish
the required alignment independently.

The strict source validator lists the nine accepted archived contribution ends
per release (five earlier boundaries plus these four), checks their complete
classification and exact origin bindings, and rejects interior placements,
extended fill, changed bytes, fixups and invalid physical-page context.
The generator reads neither original binaries nor historical libraries.

The separate tzset DATA tails remain excluded. In particular, EU has a changed
158-byte layout versus the archived154-byte layout. No declaration-size
transfer is inferred from that mismatch. Default zero backing in an incomplete
independent candidate does not earn restoration credit.

## Member fingerprints

| Member | SHA-256 |
| --- | --- |
| asctime | `15807b4bd06ccd554302202564a672e0e662373fb8e29325ba83f98b1a6ed72e` |
| tzset | `c090502eedd845e1256be63d503875e0a3ec421128c64242a1f69369600b005c` |
| bits | `fc1356fd7f85b047581bdadf6e940b1b88951ba5791bb5ae2e042fa19d253e25` |
| strerror | `1a5cf8e65811c7482a5b4ad7524bd9bede0ec8dc68bc032a41fe2abac6f58d1f` |
| noefgfmt | `c9db969558c0c417befd310074da13e03352d6a28301eecaa294f110211a7307` |
| abort | `0a09d4e08bd52cf46fff1a736cb3165d842b2ca7c2d85f00637bdc26d501c3ef` |
| istable | `7883eb0c4f1b85dc47cfc633c52f27fb2be3120bee09490c46d9e06b68d4fd9f` |
