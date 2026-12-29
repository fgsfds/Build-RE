; Reflected CRC-16 lookup, polynomial x^16 + x^15 + x^2 + 1.
bits 32
org CODE_ORG
_crc16tab:
%assign crc_index 0
%rep 256
    %assign crc_remainder crc_index
    %rep 8
        %if crc_remainder & 1
            %assign crc_remainder (crc_remainder >> 1) ^ 0xa001
        %else
            %assign crc_remainder crc_remainder >> 1
        %endif
    %endrep
    dw crc_remainder
    %assign crc_index crc_index + 1
%endrep
