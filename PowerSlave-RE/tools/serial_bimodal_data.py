"""Typed retained defaults from Rational Systems' bimodal serial example."""
from dataclasses import dataclass
from struct import pack,calcsize
from pointer_bank_data import RELEASES,require

SOURCE='serial_bimodal_defaults.asm'
KIND='serial_bimodal_defaults'
ORIGINS=(44550,44118,45056)
COM1=1
IRQ4_VECTOR=8+4
COM1_BASE=0x3f8
DECLARATIONS=(('_com_id','B',COM1),('_com_int','B',IRQ4_VECTOR),('_com_port','H',COM1_BASE))


@dataclass(frozen=True)
class Group:
    offset:int
    body:bytes


def groups(release):
    require(release in RELEASES,'Unknown serial default release')
    return (Group(ORIGINS[RELEASES.index(release)],b''.join(pack('<'+fmt,value) for name,fmt,value in DECLARATIONS)),)


def selected(variant):
    require(type(variant) is int and 0<=variant<len(RELEASES),'Invalid serial default variant')
    return groups(RELEASES[variant])[0]


def ranges():
    result=[];offset=0
    for name,fmt,value in DECLARATIONS:
        size=calcsize('<'+fmt)
        result.append(dict(offset=offset,size=size,kind=KIND,field=name))
        offset+=size
    return result


def verify_span(span,code=None):
    bindings=span.get('bindings',{})
    require(set(bindings)=={'CODE_ORG','TEXT_VARIANT'},'Serial default bindings differ')
    group=selected(bindings['TEXT_VARIANT']);origin=span.get('object_relative_offset',span.get('offset'))
    expected=ranges()
    require(span.get('source')==SOURCE and span.get('object')==3 and origin==group.offset and
            bindings['CODE_ORG']==origin and span.get('size')==len(group.body) and
            span.get('data_ranges')==expected and span.get('relocations')==[] and
            (code is None or code==group.body),'Serial default origin, extent, fields, body or relocation differs')
    delta=span['offset']-origin
    require(delta>=0 and delta%4096==0,'Invalid serial default physical context')
    return expected
