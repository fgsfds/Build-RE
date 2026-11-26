"""Source-backed C tag terminators and their derived record retention."""
from dataclasses import dataclass
from functools import lru_cache
from xmidi_record_retention import semantic_fields,simulate,Field,derived_bytes as partial_bytes,RELEASES,require

SOURCE='xmidi_tag_retention.asm'
KIND='xmidi_tag_retention'
TAGS=('FORM','CAT ','XMID','TIMB','RBRN','EVNT')

@dataclass(frozen=True)
class CTerminator:
    value:int
    tag:str

@dataclass(frozen=True)
class Group:
    offset:int
    body:bytes
    provenance:tuple

def derived_bytes(release):
    base,original=semantic_fields(release)
    require(tuple(f.body.decode('ascii')for f in original if f.kind=='fixed')==TAGS,'C tag identities differ')
    fields=tuple(Field(f.offset,f.body+(b'\0' if f.kind=='fixed' else b''),'asciiz')for f in original)
    records,outputs,erased=simulate(fields)
    require(records==((0,181),(181,368),(368,523)) and not erased,'C tag record schedule differs')
    _,previous,_,_=partial_bytes(release)
    require(all(outputs[a]==p for a,p in previous.items()),'Earlier partial retention changed')
    additions={a:p for a,p in outputs.items() if p is not None and a not in previous}
    terminators={f.offset+len(f.body):CTerminator(0,f.body.decode('ascii'))for f in original if f.kind=='fixed'}
    require(set(additions).isdisjoint(terminators),'Overlapping C tag outputs')
    result={**additions,**terminators}
    require(len(additions)==8 and len(terminators)==6 and sum(bool(p.value)for p in result.values())==7 and
            sum(p is None for p in outputs.values())==19,'C tag derived inventory differs')
    return base,result

@lru_cache(maxsize=3)
def groups(release):
    base,derived=derived_bytes(release);result=[];positions=[]
    def append():
        if positions:result.append(Group(base+positions[0],bytes(derived[a].value for a in positions),tuple(derived[a]for a in positions)))
    for a in sorted(derived):
        if positions and a!=positions[-1]+1:append();positions=[]
        positions.append(a)
    append();return tuple(result)

def selected(variant,part):
    require(type(variant)is int and 0<=variant<len(RELEASES),'Invalid C tag variant')
    rows=groups(RELEASES[variant]);require(type(part)is int and 0<=part<len(rows),'Invalid C tag group')
    return rows[part]

def nasm_source(variant,part):
    return '; Generated C literal terminators and proven prior writes.\n    db '+', '.join(str(v)for v in selected(variant,part).body)+'\n'

def verify_span(span,code=None):
    b=span.get('bindings',{});require(set(b)=={'CODE_ORG','TEXT_VARIANT','TAG_RETENTION_PART'},'C tag bindings differ')
    row=selected(b['TEXT_VARIANT'],b['TAG_RETENTION_PART']);origin=span.get('object_relative_offset',span.get('offset'))
    expected=[dict(offset=0,size=len(row.body),kind=KIND)]
    require(span.get('source')==SOURCE and span.get('object')==3 and origin==row.offset and b['CODE_ORG']==origin and
            span.get('size')==len(row.body) and span.get('data_ranges')==expected and span.get('relocations')==[] and
            (code is None or code==row.body),'C tag origin, extent, body, classification or relocation differs')
    delta=span['offset']-origin;require(delta>=0 and delta%4096==0,'Invalid C tag physical context')
    return expected
