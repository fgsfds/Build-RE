"""Derive WAD literal retention, including the historical IWAD string terminator."""
from dataclasses import dataclass
from functools import lru_cache
from plain_text_data import restored_blocks
from diagnostics_state_data import diagnostics
from remaining_literal_data import literals
from pointer_bank_data import RELEASES,require
from script_record_retention import PriorWrite,record_schedule,PAYLOAD

SOURCE='wad_record_retention.asm'
RETENTION_KIND='wad_record_retention'
TERMINATOR_KIND='wad_literal_terminator'
ALIGNMENT_KIND='zero_alignment'

@dataclass(frozen=True)
class Group:
    offset:int
    body:bytes
    kind:str
    provenance:tuple

def semantic_fields(release):
    require(release in RELEASES,'Unknown WAD release')
    fields=[]
    for block in restored_blocks(release):
        if block.module!='wad.c':continue
        at=block.offset
        for _,text in block.strings:
            body=text.encode('ascii')+b'\0';fields.append((at,body));at+=len(body)
    fields += [(f.origin,f.body) for f in diagnostics(release) if 14<=f.selector<28]
    [magic]=[f for f in literals(release,'fixed') if f.selector==0]
    require(magic.body==b'IWAD','WAD comparison prefix differs')
    # The historical quoted C literal supplies one implicit terminator only.
    fields.append((magic.origin,magic.body+b'\0'))
    fields=sorted(fields);base=fields[0][0]
    relative=tuple((a-base,b) for a,b in fields)
    require(len(relative)==20 and sum(len(b) for _,b in relative)==677 and
            relative[-1][0]+len(relative[-1][1])==707,'WAD semantic stream differs')
    return base,relative,magic.origin+len(magic.body)

def derived_bytes(release):
    base,fields,terminator=semantic_fields(release);records=record_schedule(fields)
    known={a+i:v for a,b in fields for i,v in enumerate(b)}
    require(len(known)==677,'WAD semantic fields overlap')
    buffer=[None]*PAYLOAD;derived={};unknown=[]
    for lo,hi in records:
        require(0<hi-lo<=PAYLOAD,'WAD record exceeds payload')
        for a in range(lo,hi):
            if a in known:buffer[a-lo]=PriorWrite(known[a],a,lo)
        for a in range(lo,hi):
            if a in known:continue
            p=buffer[a-lo]
            if p is None:unknown.append(a);continue
            require(p.record_start<lo,'WAD byte has no prior semantic write')
            derived[a]=p
    require(len(records)==4 and len(derived)==18 and len(unknown)==8 and
            all(p.value for p in derived.values()),'WAD derived inventory differs')
    return base,derived,tuple(unknown),terminator

def record_alignments(release):
    base,fields,_=semantic_fields(release);records=record_schedule(fields);result=[]
    for (_,end),(following,_) in zip(records,records[1:]):
        if end==following:continue
        require(following==(end+3)&~3 and 0<following-end<=3,
                'WAD omitted range is not minimal DWORD alignment')
        result.append((base+end,following-end))
    require(len(result)==2 and sum(size for _,size in result)==4,'WAD record alignment inventory differs')
    return tuple(result)

@lru_cache(maxsize=3)
def groups(release):
    base,derived,_,terminator=derived_bytes(release)
    result=[Group(terminator,b'\0',TERMINATOR_KIND,())];positions=[]
    def append():
        if positions:result.append(Group(base+positions[0],bytes(derived[a].value for a in positions),RETENTION_KIND,tuple(derived[a] for a in positions)))
    for a in sorted(derived):
        if positions and a!=positions[-1]+1:append();positions=[]
        positions.append(a)
    append()
    result += [Group(at,bytes(size),ALIGNMENT_KIND,()) for at,size in record_alignments(release)]
    require(sum(len(g.body) for g in result)==23,'WAD generated total differs')
    return tuple(sorted(result,key=lambda g:g.offset))

def selected(variant,part):
    require(type(variant) is int and 0<=variant<len(RELEASES),'Invalid WAD variant')
    rows=groups(RELEASES[variant])
    require(type(part) is int and 0<=part<len(rows),'Invalid WAD part')
    return rows[part]

def nasm_source(variant,part):
    if selected(variant,part).kind==ALIGNMENT_KIND:
        return '; Minimal DWORD fill in computed omitted record range.\n    times ((-CODE_ORG) & 3) db 0\n'
    return '; Generated semantic WAD terminator or prior-write retention.\n    db '+', '.join(str(v) for v in selected(variant,part).body)+'\n'

def verify_span(span,code=None):
    b=span.get('bindings',{})
    require(set(b)=={'CODE_ORG','TEXT_VARIANT','WAD_RETENTION_PART'},'WAD bindings differ')
    row=selected(b['TEXT_VARIANT'],b['WAD_RETENTION_PART'])
    origin=span.get('object_relative_offset',span.get('offset'))
    expected=[dict(offset=0,size=len(row.body),kind=row.kind)]
    if row.kind==ALIGNMENT_KIND:expected[0]['boundary']=4
    require(span.get('source')==SOURCE and span.get('object')==3 and origin==row.offset and b['CODE_ORG']==origin and
            span.get('size')==len(row.body) and span.get('data_ranges')==expected and span.get('relocations')==[] and
            (code is None or code==row.body),'WAD origin, body, size or classification differs')
    delta=span['offset']-origin
    require(delta>=0 and delta%4096==0,'Invalid WAD physical context')
    return expected
