"""Generate identified alphabetic-header residue, never an observed tail table."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import re,string
from keyboard_data import SOURCES,SOURCE_PINS
from keyboard_names import restored_names,VARIANTS,require
from keyboard_record_retention import derived_bytes as unseeded_bytes,LiteralByte,OMF_RECORD_CAPACITY,OMF_CONST_HEADER_SIZE
from watcom_data_alignment import KEYBOARD_CONST_ORIGINS,KEYBOARD_RECORD_ENDS,KEYBOARD_CONST_SIZE

SOURCE='keyboard_header_retention.asm'
KIND='keyboard_header_retention'

@dataclass(frozen=True)
class HeaderByte:
    value:int
    source_offset:int
    macro:str
    column:int

@dataclass(frozen=True)
class Group:
    offset:int
    body:bytes
    provenance:tuple

def alphabetic_definitions():
    # Values come from the existing independently published keyboard header.
    # Layout is the independently archived MACT macro-record layout, not bytes
    # extracted from an executable or a selected list of observed characters.
    raw=(SOURCES/'duke_keyboard.h').read_bytes()
    require(sha256(raw).hexdigest()==SOURCE_PINS['duke_keyboard.h'],'Keyboard declaration source differs')
    codes={name:int(value,0) for name,value in re.findall(rb'^#define\s+(sc_[A-Z])[ \t]+(0x[0-9A-Fa-f]+|[0-9]+)[ \t]*\r?$',raw,re.MULTILINE)}
    require(set(codes)=={('sc_'+c).encode() for c in string.ascii_uppercase},'Alphabetic declarations incomplete')
    result=''.join(f"#define  {'sc_'+c:<16}0x{codes[('sc_'+c).encode()]:02x}\r\n" for c in string.ascii_uppercase).encode('ascii')
    require(len(result)==26*31,'Header declaration record width differs')
    return result

def derived_bytes(release):
    require(release in VARIANTS,'Unknown keyboard header release')
    base=KEYBOARD_CONST_ORIGINS[release];capacity=OMF_RECORD_CAPACITY-OMF_CONST_HEADER_SIZE
    header=alphabetic_definitions()[:capacity]
    buffer=[HeaderByte(value,i,'sc_'+string.ascii_uppercase[i//31],i%31) for i,value in enumerate(header)]
    known={f.offset-base+i:v for f in restored_names(release).fields for i,v in enumerate(f.body)}
    _,prior,unknown=unseeded_bytes(release);selected=set(unknown);result={}
    starts=(0,*((end+3)&~3 for end in KEYBOARD_RECORD_ENDS));ends=(*KEYBOARD_RECORD_ENDS,KEYBOARD_CONST_SIZE)
    for lo,hi in zip(starts,ends):
        for at,value in known.items():
            if lo<=at<hi:buffer[at-lo]=LiteralByte(value,at,lo)
        for at in range(lo,hi):
            if at in known:continue
            p=buffer[at-lo]
            if at in selected:
                require(isinstance(p,HeaderByte),'Header output overwritten by a semantic literal')
                result[at]=p
            else:
                require(isinstance(p,LiteralByte) and p==prior[at],'Earlier accepted literal retention differs')
    require(len(result)==134 and all(p.value for p in result.values()),'Identified header residue inventory differs')
    return base,result

@lru_cache(maxsize=3)
def groups(release):
    base,derived=derived_bytes(release);result=[];positions=[]
    def append():
        if positions:result.append(Group(base+positions[0],bytes(derived[a].value for a in positions),tuple(derived[a] for a in positions)))
    for a in sorted(derived):
        if positions and a!=positions[-1]+1:append();positions=[]
        positions.append(a)
    append();return tuple(result)

def selected(variant,part):
    require(type(variant) is int and 0<=variant<len(VARIANTS),'Invalid header variant')
    rows=groups(VARIANTS[variant]);require(type(part) is int and 0<=part<len(rows),'Invalid header group')
    return rows[part]

def nasm_source(variant,part):
    return '; Generated alphabetic macro records propagated through the known keyboard records.\n    db '+', '.join(str(v) for v in selected(variant,part).body)+'\n'

def verify_span(span,code=None):
    b=span.get('bindings',{});require(set(b)=={'CODE_ORG','TEXT_VARIANT','HEADER_RETENTION_PART'},'Header bindings differ')
    row=selected(b['TEXT_VARIANT'],b['HEADER_RETENTION_PART']);origin=span.get('object_relative_offset',span.get('offset'))
    expected=[dict(offset=0,size=len(row.body),kind=KIND)]
    require(span.get('source')==SOURCE and span.get('object')==3 and origin==row.offset and b['CODE_ORG']==origin and
            span.get('size')==len(row.body) and span.get('data_ranges')==expected and span.get('relocations')==[] and
            (code is None or code==row.body),'Header origin, body, extent or classification differs')
    delta=span['offset']-origin;require(delta>=0 and delta%4096==0,'Invalid header physical context')
    return expected
