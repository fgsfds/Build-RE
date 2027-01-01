"""Qualify complete C routines/constant arrays and their pinned LE tuples.

This is an analysis command. The source-only production build does not import it.
"""

import argparse
import hashlib
import json
import struct
from contextvars import ContextVar
from functools import lru_cache
from pathlib import Path

from build_c import REPLACEMENTS, compile_replacements, bind_replacement, Rel32Fragment, Abs32Fragment, Mixed32Fragment
from le import parse as parse_le
from omf_leaf import (FLI_UNITS, fli_bindings, Abs32Binding, Mixed32Binding, FADE_TICK_TEMPLATE, FORMAT_PARSER_MODULE_TEMPLATE,
                      FX_DISPATCH_UNITS, AUDIO_SERVICES, AUDIO_SERVICE_SWITCHES, AUDIO_SERVICE_FRAGMENTS,
                      DMA_PAIR, GAME_AUDIO)
from verify import (ART_RUNTIME_OFFSETS, COMMUNICATIONS_COPY_OFFSETS, ENGINE_DATA_LAYOUT,
                    ENGINE_HELPER_LAYOUTS, IPX_INIT_LAYOUT, RESTORE_DS_OFFSETS,
                    MAIN_RESOURCES, MAP_LOAD_LAYOUT, RESOURCE_SYMBOLS, RUNTIME_GLOBALS, TARGETS,
                    TILE_OPEN_OFFSETS, compare_fixups)


# One snapshot per qualification. Helpers called on their own still read
# fresh inputs. Never retain the manifest across builds or failed runs.
_inputs = ContextVar("qualification_inputs", default=None)


def game_manifest():
    inputs = _inputs.get()
    if inputs is not None and "manifest" in inputs:
        return inputs["manifest"]
    result = json.loads(Path(__file__).with_name("game_build_manifest.json").read_text(encoding="utf-8"))
    if inputs is not None:
        inputs["manifest"] = result
    return result


def reference_bytes(reference, version, name):
    inputs = _inputs.get()
    path = Path(reference) / version / name
    if inputs is None:
        return path.read_bytes()
    if path not in inputs:
        inputs[path] = path.read_bytes()
    return inputs[path]


class _LocalPages(tuple):
    """Frozen pages whose dword writes all touch the page that names them."""
    __slots__ = ()


def intersecting_pages(pages, start, size):
    if not isinstance(pages, _LocalPages):
        # Preserve full scans for fixtures and out-of-page records.
        return enumerate(pages)
    # Include both projections of a write straddling either boundary.
    first = max(0, (start - 3) // 4096)
    stop = max(first, (start + size + 2) // 4096 + 1)
    return enumerate(pages[first:stop], first)


@lru_cache(maxsize=4)
def _decoded_image(blob):
    """One immutable relocation table per complete LE input in this process."""
    layout, pages, data_at = parse_le(blob)
    frozen = tuple(tuple(page) for page in pages)
    if all(-3 <= record[0] < 4096 for page in frozen for record in page):
        frozen = _LocalPages(frozen)
    return layout, frozen, data_at


def parse(blob):
    return _decoded_image(bytes(blob))


def require_no_intersecting_fixups(pages, start, size):
    # le.parse accepts only source kind 7: each relocation writes a dword.
    # Target-record width (2/4) does not change that source operand width.
    for page_index, page in intersecting_pages(pages, start, size):
        for source, _, _, _ in page:
            address = page_index * 4096 + source
            if address < start+size and address+4 > start:
                raise ValueError(f"LE relocation intersects C leaf at {address:#x}")


def qualify_data_object(reference, assembly, fragment, manifest):
    """Check complete manifest placements in the stored part of LE object 2."""
    entry = REPLACEMENTS[assembly]
    if entry.get("kind") != "data" or not isinstance(fragment, bytes) or not fragment:
        raise ValueError("LE data-object qualification requires a complete plain C data leaf")
    if manifest.get("format") != 1:
        raise ValueError("Unsupported source-build manifest format")
    results, seen = [], set()
    for image in manifest["images"]:
        placements = [(piece, manifest["assemblies"][piece["assembly"]])
                      for piece in image["pieces"]
                      if manifest["assemblies"][piece["assembly"]]["source"] == assembly]
        if not placements:
            continue
        version, name = image["version"], image["program"]
        expected = TARGETS[version, name]
        blob = reference_bytes(reference, version, name)
        if (hashlib.sha256(blob).hexdigest() != expected or
                image["sha256"] != expected or image["size"] != len(blob)):
            raise ValueError(f"Unpinned reference or manifest: {version}/{name}")
        layout, pages, data_at = parse(blob)
        data_start = data_at + layout.code_pages * 4096
        if layout.data_pages < 1 or not 1 <= layout.final_page_size <= 4096:
            raise ValueError("Unsupported stored LE data pages")
        stored_end = data_start + (layout.data_pages-1)*4096 + layout.final_page_size
        for piece, invocation in placements:
            if (invocation["size"] != len(fragment) or piece["start"] != 0 or
                    piece["size"] != len(fragment)):
                raise ValueError("C data qualification requires complete unsliced placements")
            offset = piece["offset"]
            if (type(offset) is not int or offset < data_start or
                    offset+len(fragment) > min(len(blob), data_start+layout.data_size, stored_end)):
                raise ValueError("C data placement lies outside the stored LE data object")
            key = version, name, offset
            if key in seen:
                raise ValueError("Duplicate C data placement")
            seen.add(key)
            if blob[offset:offset+len(fragment)] != fragment:
                raise ValueError(f"{version}/{name}: C data differs at {offset:#x}")
            start = offset-data_at
            compare_fixups(pages, start, len(fragment), {}, f"{version}/{name} C data")
            require_no_intersecting_fixups(pages, start, len(fragment))
            results.append(dict(source=assembly, version=version, program=name,
                                le_object=2, object_offset=offset-data_start,
                                page_offset=start, file_offset=offset,
                                size=len(fragment), kind="data",
                                sha256=hashlib.sha256(fragment).hexdigest(),
                                omf_rel32_targets=[], le_fixups=[]))
    if not results:
        raise ValueError("C data leaf has no complete manifest placements")
    return results


ERRNO_RUNTIME_ANCHORS={
    ('retail-1.00','LAART000.DAT'):'3567c1d25122e5e895bba0727d9cf809e5c2e060d67fc46de3563ebf833ceded',
    ('retail-1.00','LTART000.DAT'):'aa379d0fc5c068c0f9c5ffc25885fd60a285b0f9ec09d8f29821f743c94c325a',
    ('patched-1994-11-04','LAART000.DAT'):'ec1f64c156ac0a51dcb159f8f0bb24e21ca81e50354c7780a95ce16d28050991',
    ('patched-1994-11-04','LTART000.DAT'):'a72dda59bc3f541e4496dd5f72c8acf1159de3e10ac9eeb4a7a338955b0e6085'}


def runtime_errno_target(blob,manifest,version,name):
    """Resolve the BSS errno word from the independent complete startup constructor."""
    identity=TARGETS.get((version,name))
    if blob is None or identity is None or hashlib.sha256(blob).hexdigest()!=identity:
        raise ValueError('Errno anchor requires a pinned reference')
    layout,pages,data_at=parse(blob)
    images=[im for im in manifest['images'] if (im['version'],im['program'])==(version,name)]
    if manifest.get('format')!=1 or len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('Errno startup manifest identity differs')
    start = layout.entry
    entry = complete_placement(images[0], manifest, "src/game/runtime_entry.asm", 690)
    wrapper = complete_placement(images[0], manifest, "src/game/open_handle.asm", 31)
    if (entry != data_at + start or wrapper != entry + 690
            or not 0 <= start <= min(layout.code_size, len(blob) - data_at) - 721):
        raise ValueError("Errno startup is sliced or outside CODE")
    # Keep the original full startup and adjacent open wrapper fingerprint.
    raw=blob[data_at+start:data_at+start+721]
    if hashlib.sha256(raw).hexdigest()!=ERRNO_RUNTIME_ANCHORS.get((version,name)):
        raise ValueError('Complete errno startup anchor differs')
    if raw[494]!=0xb9 or raw[499]!=0xbf or raw[504:522]!=bytes.fromhex('2bcf8ad1c1e9022bc0f3ab8aca80e103f3aa'):
        raise ValueError('Errno BSS zeroing constructor differs')
    end=int.from_bytes(raw[495:499],'little');begin=int.from_bytes(raw[500:504],'little')
    expected={1:(2,end,4),6:(2,begin,2)}
    compare_fixups(pages,start+494,28,expected,'errno startup BSS constructor')
    require_expected_intersecting_fixups(pages,start+494,28,expected,unique=True)
    slot=end-39192
    if layout.data_pages<1 or not 1<=layout.final_page_size<=4096:raise ValueError('Invalid errno DATA pages')
    stored=(layout.data_pages-1)*4096+layout.final_page_size
    if (data_at+layout.code_pages*4096+stored>len(blob) or not 0<=stored<=begin<=slot<=end-4
            or end>layout.data_size or slot%4):raise ValueError('Errno word outside aligned zeroed BSS')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+slot,4)
    return slot


HEAP_TAIL_DATA_ANCHORS = {('patched-1994-11-04', 'LAART000.DAT'): {'src/game/engine_data.asm': [14576,
                                                                       976,
                                                                       'c1f9beaead654a0f8345b3eda6c56b4e846bb30ae10aa2b19e9d3460a1db4623'],
                                          'src/game/runtime_initialized_state.asm': [15552,
                                                                                     864,
                                                                                     '3783db1941bd1d1059b9323a5e8a4b7b00d40bee18029a25dd64c5f0bfa3d320'],
                                          'src/game/sound_driver_data.asm': [16416,
                                                                             2044,
                                                                             'ddf9657bd43482f26565c5d105adfcc2a1bc883d053117bb330ab1a6011d3258']},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/engine_data.asm': [14808,
                                                                       976,
                                                                       'c1f9beaead654a0f8345b3eda6c56b4e846bb30ae10aa2b19e9d3460a1db4623'],
                                          'src/game/runtime_initialized_state.asm': [15784,
                                                                                     864,
                                                                                     '7ff969c1ac11b3f78c8ac6baf0fa676e718fa7623fe2f3c8c3ce9b1dbc3848df'],
                                          'src/game/sound_driver_data.asm': [16648,
                                                                             2044,
                                                                             'ddf9657bd43482f26565c5d105adfcc2a1bc883d053117bb330ab1a6011d3258']},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/engine_data.asm': [6208,
                                                                976,
                                                                'c1f9beaead654a0f8345b3eda6c56b4e846bb30ae10aa2b19e9d3460a1db4623'],
                                   'src/game/runtime_initialized_state.asm': [7184,
                                                                              864,
                                                                              '085ce1e40a8424c216ab01bb1c33fe951e1cbb783e4903eea6b5aa0962284905'],
                                   'src/game/sound_driver_data.asm': [8048,
                                                                      2044,
                                                                      'ddf9657bd43482f26565c5d105adfcc2a1bc883d053117bb330ab1a6011d3258']},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/engine_data.asm': [6108,
                                                                976,
                                                                'c1f9beaead654a0f8345b3eda6c56b4e846bb30ae10aa2b19e9d3460a1db4623'],
                                   'src/game/runtime_initialized_state.asm': [7084,
                                                                              864,
                                                                              '1923cdbb58a814713828c1487f1c6930b09524a79cec0520916c7ebbae347af3'],
                                   'src/game/sound_driver_data.asm': [7948,
                                                                      2044,
                                                                      'ddf9657bd43482f26565c5d105adfcc2a1bc883d053117bb330ab1a6011d3258']}}

def heap_tail_targets(blob,manifest,version,name):
    """Resolve heap globals from three complete independent initialized DATA parents."""
    identity=TARGETS.get((version,name))
    anchors=HEAP_TAIL_DATA_ANCHORS.get((version,name))
    if blob is None or identity is None or anchors is None or hashlib.sha256(blob).hexdigest()!=identity:
        raise ValueError('Heap tail requires a pinned reference and DATA anchors')
    layout,pages,data_at=parse(blob)
    images=[im for im in manifest['images'] if (im['version'],im['program'])==(version,name)]
    if (manifest.get('format')!=1 or len(images)!=1 or images[0]['sha256']!=identity
            or images[0]['size']!=len(blob)):
        raise ValueError('Heap-tail manifest identity differs')
    if layout.data_pages<1 or not 1<=layout.final_page_size<=4096:
        raise ValueError('Heap-tail stored DATA pages differ')
    stored=(layout.data_pages-1)*4096+layout.final_page_size
    data_start=data_at+layout.code_pages*4096
    if stored>layout.data_size or data_start+stored>len(blob):
        raise ValueError('Heap-tail DATA extent exceeds image')
    for source,(begin,size,digest) in anchors.items():
        rows=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces']
              if manifest['assemblies'][p['assembly']]['source']==source]
        if len(rows)!=1:raise ValueError('Missing unique complete heap DATA anchor')
        piece,entry=rows[0]
        if (piece['start']!=0 or piece['size']!=size or entry['size']!=size
                or not 0<=begin<=stored-size or piece['offset']!=data_start+begin
                or hashlib.sha256(blob[piece['offset']:piece['offset']+size]).hexdigest()!=digest):
            raise ValueError('Complete heap DATA parent differs')
    engine,engine_size,_=anchors['src/game/engine_data.asm']
    initialized,initialized_size,_=anchors['src/game/runtime_initialized_state.asm']
    sound,sound_size,_=anchors['src/game/sound_driver_data.asm']
    if (engine_size,initialized_size,sound_size)!=(976,864,2044) or engine+engine_size!=initialized or initialized+initialized_size!=sound:
        raise ValueError('Heap DATA parents or adjacency differ')
    head=engine+engine_size-16;last=initialized+24;program_break=sound+1988
    sentinel=initialized+20
    initial=b''.join(n.to_bytes(4,'little') for n in (sentinel,0,0xffffffff,0,0,0,sentinel,sentinel))
    if blob[data_start+initialized:data_start+initialized+32]!=initial:
        raise ValueError('Heap cursor/sentinel initialization differs')
    expected={offset:(2,sentinel,2) for offset in (0,24,28)}
    require_canonical_page_fixups(pages,layout.code_pages*4096+initialized,32,expected)
    for target in (head,last,program_break):
        if target%4 or not 0<=target<=min(stored,layout.data_size)-4:
            raise ValueError('Heap global is not an aligned stored DATA dword')
    for target in (head,program_break):
        if blob[data_start+target:data_start+target+4]!=bytes(4):
            raise ValueError('Heap head/program break initial value differs')
        require_no_intersecting_fixups(pages,layout.code_pages*4096+target,4)
    return {'HEAP_BLOCK_HEAD':head,'HEAP_LAST_REGION':last,'PROGRAM_BREAK':program_break}



RUNTIME_CALLBACK_CODE_ANCHORS = {('retail-1.00', 'LAART000.DAT'): {'format_floating_argument': [227460, 215, '727caa2e643d6cc1aeb34bf35795f6915bdb0d2439a230db5c333f61f0334325'], 'scan_floating_argument': [227743, 14, 'f9f4195ecd4e81e27f8111f709ff4e79a34b0a875b804413cc82017124082ce0']}, ('retail-1.00', 'LTART000.DAT'): {'format_floating_argument': [195428, 215, '727caa2e643d6cc1aeb34bf35795f6915bdb0d2439a230db5c333f61f0334325'], 'scan_floating_argument': [195711, 14, 'f9f4195ecd4e81e27f8111f709ff4e79a34b0a875b804413cc82017124082ce0']}, ('patched-1994-11-04', 'LAART000.DAT'): {'format_floating_argument': [227156, 215, '727caa2e643d6cc1aeb34bf35795f6915bdb0d2439a230db5c333f61f0334325'], 'scan_floating_argument': [227439, 14, 'f9f4195ecd4e81e27f8111f709ff4e79a34b0a875b804413cc82017124082ce0']}, ('patched-1994-11-04', 'LTART000.DAT'): {'format_floating_argument': [195396, 215, '727caa2e643d6cc1aeb34bf35795f6915bdb0d2439a230db5c333f61f0334325'], 'scan_floating_argument': [195679, 14, 'f9f4195ecd4e81e27f8111f709ff4e79a34b0a875b804413cc82017124082ce0']}}


def runtime_callback_init_targets(blob,manifest,version,name):
    """Anchor the two DATA slots and both complete CODE handlers independently."""
    identity=TARGETS.get((version,name))
    if blob is None or identity is None or hashlib.sha256(blob).hexdigest()!=identity:
        raise ValueError('Runtime callbacks require a pinned reference')
    layout,pages,data_at=parse(blob)
    images=[im for im in manifest['images'] if (im['version'],im['program'])==(version,name)]
    if manifest.get('format')!=1 or len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('Runtime callback manifest identity differs')
    def locate(source,size):
        rows=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(rows)!=1:raise ValueError('Runtime callback anchor must have one placement')
        piece,entry=rows[0]
        if piece['start']!=0 or piece['size']!=size or entry['size']!=size:
            raise ValueError('Runtime callback anchor must be complete and unsliced')
        return piece['offset']
    begin,size,digest=VOICE_INIT_DATA_ANCHORS[version,name]
    parent=locate('src/game/runtime_voice_music_fpu_data.asm',size)
    if layout.data_pages<1 or not 1<=layout.final_page_size<=4096:raise ValueError('Invalid callback DATA pages')
    stored=(layout.data_pages-1)*4096+layout.final_page_size
    data_start=data_at+layout.code_pages*4096
    if (stored>layout.data_size or data_start+stored>len(blob) or begin<0 or begin+size>stored
            or parent!=data_start+begin or hashlib.sha256(blob[parent:parent+size]).hexdigest()!=digest):
        raise ValueError('Complete callback DATA parent differs or exceeds stored DATA')
    if (begin+24)%4 or begin+32>0x10000:raise ValueError('Callback pointer slots are unaligned or exceed target width')
    old={i:(1,int.from_bytes(blob[parent+24+i:parent+28+i],'little'),4) for i in (0,4)}
    require_canonical_page_fixups(pages,layout.code_pages*4096+begin+24,8,old)
    targets={'FLOAT_OUTPUT_CALLBACK':(2,begin+24,2),'FLOAT_INPUT_CALLBACK':(2,begin+28,2)}
    for source,define in [('format_floating_argument','FLOAT_OUTPUT_HANDLER'),('scan_floating_argument','FLOAT_INPUT_HANDLER')]:
        start,length,digest=RUNTIME_CALLBACK_CODE_ANCHORS[version,name][source]
        at=locate('src/game/'+source+'.asm',length)
        if (not 0<=start<=layout.code_size-length or at!=data_at+start or at+length>len(blob)
                or hashlib.sha256(blob[at:at+length]).hexdigest()!=digest):
            raise ValueError('Complete callback CODE handler differs or exceeds CODE')
        require_no_intersecting_fixups(pages,start,length)
        targets[define]=(1,start,4)
    scanner=REPLACEMENTS.get('src/game/scan_floating_argument.asm')
    if (not scanner or scanner['symbol']!='lot7p_scan_floating_argument_' or scanner['size']!=14
            or scanner.get('kind','code')!='code' or scanner.get('le_object',1)!=1):
        raise ValueError('Runtime input callback C contract differs')
    return targets



EXIT_CALLBACK_ANCHORS = {('retail-1.00', 'LAART000.DAT'): [187490, 996508, 7184, '085ce1e40a8424c216ab01bb1c33fe951e1cbb783e4903eea6b5aa0962284905'], ('retail-1.00', 'LTART000.DAT'): [155458, 998188, 7084, '1923cdbb58a814713828c1487f1c6930b09524a79cec0520916c7ebbae347af3'], ('patched-1994-11-04', 'LAART000.DAT'): [187186, 1006508, 15552, '3783db1941bd1d1059b9323a5e8a4b7b00d40bee18029a25dd64c5f0bfa3d320'], ('patched-1994-11-04', 'LTART000.DAT'): [155426, 1006936, 15784, '7ff969c1ac11b3f78c8ac6baf0fa676e718fa7623fe2f3c8c3ce9b1dbc3848df']}
EXIT_DISPATCH_TEMPLATE=bytes.fromhex('53528b1d0000000089dac7050000000020000000c1e20285d2740e83ea048b82000000004bffd0ebee5a5bc3')


def exit_callback_targets(blob,manifest,version,name):
    """Anchor registration's stored dispatcher slot and zero-initialized BSS state."""
    identity=TARGETS.get((version,name))
    if blob is None or identity is None or hashlib.sha256(blob).hexdigest()!=identity:
        raise ValueError('Exit callbacks require a pinned reference')
    layout,pages,data_at=parse(blob)
    images=[im for im in manifest['images'] if (im['version'],im['program'])==(version,name)]
    if manifest.get('format')!=1 or len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('Exit callback manifest identity differs')
    def locate(source,size):
        rows=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(rows)!=1:raise ValueError('Exit callback anchor must have one placement')
        piece,entry=rows[0]
        if piece['start']!=0 or piece['size']!=size or entry['size']!=size:raise ValueError('Exit callback anchor is sliced')
        return piece['offset']
    start,count,parent_base,parent_digest=EXIT_CALLBACK_ANCHORS[version,name]
    table=count+4
    if (locate('src/game/shared_library_2dc62.asm',44)!=data_at+start
            or locate('src/game/shared_library_2dc8e.asm',50)!=data_at+start+44
            or not 0<=start<=min(layout.code_size,len(blob)-data_at)-94):
        raise ValueError('Exit dispatcher/registration context is not complete and adjacent')
    code=bytearray(EXIT_DISPATCH_TEMPLATE)
    code[4:8]=code[12:16]=count.to_bytes(4,'little');code[32:36]=table.to_bytes(4,'little')
    if blob[data_at+start:data_at+start+44]!=code:raise ValueError('Complete exit dispatcher differs')
    require_canonical_page_fixups(pages,start,44,{4:(2,count,4),12:(2,count,4),32:(2,table,4)})
    runtime_errno_target(blob,manifest,version,name) # Full startup hash and BSS-zeroing contract.
    boot=data_at+layout.entry
    end=int.from_bytes(blob[boot+495:boot+499],'little');begin=int.from_bytes(blob[boot+500:boot+504],'little')
    require_canonical_page_fixups(pages,layout.entry+494,28,{1:(2,end,4),6:(2,begin,2)})
    if count%4 or not begin<=count<table+128<=end<=layout.data_size:
        raise ValueError('Exit count/32-entry table exceed aligned zeroed BSS')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+count,132)
    # All direct relocated references into this BSS state belong to these two routines.
    expected_refs=[(start+o,count,4) for o in (4,12,57,66,72)]+[(start+o,table,4) for o in (32,79)]
    actual_refs=[(i*4096+source,target,width) for i,page in enumerate(pages) for source,obj,target,width in page if obj==2 and count<=target<table+128]
    if sorted(actual_refs)!=sorted(expected_refs):raise ValueError('Exit count/table have unexpected relocated aliases')
    parent=locate('src/game/runtime_initialized_state.asm',864)
    if layout.data_pages<1 or not 1<=layout.final_page_size<=4096:raise ValueError('Invalid exit callback DATA pages')
    stored=(layout.data_pages-1)*4096+layout.final_page_size;data_start=data_at+layout.code_pages*4096
    if (stored>layout.data_size or data_start+stored>len(blob) or parent_base<0 or parent_base+864>stored
            or parent!=data_start+parent_base or hashlib.sha256(blob[parent:parent+864]).hexdigest()!=parent_digest):
        raise ValueError('Complete exit dispatcher DATA parent differs')
    slot=parent_base+32
    if slot%4 or slot>0xffff:raise ValueError('Exit dispatcher slot exceeds aligned target width')
    initial=int.from_bytes(blob[parent+32:parent+36],'little')
    if initial>=layout.code_size:raise ValueError('Initial exit dispatcher is outside CODE')
    require_canonical_page_fixups(pages,layout.code_pages*4096+slot,4,{0:(1,initial,4)})
    from omf_leaf import EXIT_REGISTER_TEMPLATE
    registration=bytearray(EXIT_REGISTER_TEMPLATE)
    for site,target in ((3,slot),(7,start),(13,count),(22,count),(28,count),(35,table)):
        registration[site:site+4]=target.to_bytes(4,'little')
    if blob[data_at+start+44:data_at+start+94]!=registration:
        raise ValueError('Complete exit registrar state transition differs')
    require_canonical_page_fixups(pages,start+44,50,{3:(2,slot,2),7:(1,start,4),13:(2,count,4),22:(2,count,4),28:(2,count,4),35:(2,table,4)})
    return {'STATE_1C30':(2,slot,2),'CODE_2DC62':(1,start,4),'STATE_F349C':(2,count,4),'STATE_F34A0':(2,table,4)}


def heap_growth_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import HEAP_GROWTH_TEMPLATE,HEAP_GROWTH_BINDING,HEAP_GROWTH_PUBLIC
    entry=REPLACEMENTS['src/game/initialize_heap_growth.asm']
    if (entry.get('symbol')!=HEAP_GROWTH_PUBLIC or entry.get('size')!=11 or entry.get('kind','code')!='code' or
            entry.get('entry_offset',0)!=0 or entry.get('data_ranges',[])!=[]):
        raise ValueError('Wrong complete heap-growth code attribution')
    fields=[dict(symbol='HEAP_GROW_SIZE',target=2,width=2,delta=None,sites=[2])]
    if (type(fragment) is not Abs32Fragment or fragment.data!=HEAP_GROWTH_TEMPLATE or fragment.bindings!=(HEAP_GROWTH_BINDING,) or
            row['source']!='initialize_heap_growth' or row['size']!=11 or edition.get('size',11)!=11 or
            edition.get('fields',row['fields'])!=fields or defines.get('CODE_BASE')!=start):
        raise ValueError('Wrong complete heap-growth initializer')
    manifest=game_manifest()
    if manifest.get('format')!=1:raise ValueError('Wrong heap-growth manifest format')
    state=dma_validator_targets(blob,manifest,version,name)
    layout,pages,data_at=parse(blob);data_start=data_at+layout.code_pages*4096
    stored=(layout.data_pages-1)*4096+layout.final_page_size;target=state['DMA_ERROR']-4
    if (target%4 or not 0<=target<=min(stored,layout.data_size,0x10000)-4 or
            blob[data_start+target:data_start+target+4]!=(16).to_bytes(4,'little')):
        raise ValueError('Heap-growth slot is not the aligned initialized dword before DMA error')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+target,4)
    images=[im for im in manifest['images'] if (im['version'],im['program'])==(version,name)]
    if len(images)!=1:raise ValueError('Heap-growth requires unique image')
    matches=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']=='src/game/initialize_heap_growth.asm']
    if len(matches)!=1:raise ValueError('Heap-growth requires unique placement')
    p,a=matches[0]
    if p['start']!=0 or p['size']!=11 or a['size']!=11 or p['offset']!=data_at+start or not 0<=start<=min(layout.code_size,len(blob)-data_at)-11:
        raise ValueError('Heap-growth placement is sliced, displaced or outside CODE')
    if edition.get('values',{}).get('HEAP_GROW_SIZE')!=target or ('HEAP_GROW_SIZE' in defines and defines['HEAP_GROW_SIZE']!=target):
        raise ValueError('Wrong independently anchored heap-growth target')
    defines['HEAP_GROW_SIZE']=target;expected={2:(2,target,2)}
    require_canonical_page_fixups(pages,start,11,expected)
    b=HEAP_GROWTH_BINDING
    return expected,[dict(offset=2,symbol=b.symbol,target_source=b.target_source,target_object=2,target_offset=target,record_width=2)]


# Offsets in the pinned LE CODE objects, independent of the replacement and
# the data directives used to assemble its operands.
RUNTIME_HELPER_STARTS = {
    #                        random   DOS err  temp     OUT8     OUT16
    ("retail-1.00", "LAART000.DAT"): (0x253b8, 0x2654c, 0x2dda3, 0x23642, 0x25f7e),
    ("retail-1.00", "LTART000.DAT"): (0x1d860, 0x1e824, 0x26923, 0x1b942, 0x1e256),
    ("patched-1994-11-04", "LAART000.DAT"): (0x25248, 0x26410, 0x2dc73, 0x234d2, 0x25e2a),
    ("patched-1994-11-04", "LTART000.DAT"): (0x1d82b, 0x1e808, 0x26903, 0x1b8f2, 0x1e222),
}
RUNTIME_GETTERS = {
    "random_state_address": (0, "lot7p_random_state_address_", 864, 76, 1),
    "dos_error_address": (1, "lot7p_dos_error_address_", None, None, None),
    "shared_library_2dda3": (2, "lot7p_temp_name_seed_", 2044, 2000, 0),
}
PORT_WRITERS = {
    "write_port_byte": (3, bytes.fromhex("535189c389d189c288c8ee595bc3")),
    "write_port_word": (4, bytes.fromhex("5389d389c289d866ef5bc3")),
}


def complete_placement(image, manifest, source, size):
    matches = [(piece, manifest["assemblies"][piece["assembly"]]) for piece in image["pieces"]
               if manifest["assemblies"][piece["assembly"]]["source"] == source]
    if len(matches) != 1:
        raise ValueError(f"Missing or duplicate placement of {source}")
    piece, assembly = matches[0]
    if piece["start"] or piece["size"] != size or assembly["size"] != size:
        raise ValueError(f"Incomplete placement of {source}")
    return piece["offset"]


def string_block(blob, manifest, image, layout, pages, data_at):
    """Preserve the original 204-byte anchor across the three source modules."""
    first = complete_placement(image, manifest, "src/game/runtime_strings.asm", 68)
    if (complete_placement(image, manifest, "src/game/string_copy.asm", 33) != first + 68
            or complete_placement(image, manifest, "src/game/string_tail.asm", 103) != first + 101
            or not data_at <= first <= min(len(blob), data_at + layout.code_size) - 204
            or hashlib.sha256(blob[first:first+204]).hexdigest() !=
            "17a232b4793e8217e92fe47625b9d45c90f79ebffb96e92ea1474faf78ab7b9d"):
        raise ValueError("Changed string support boundaries or bytes")
    require_no_intersecting_fixups(pages, first - data_at, 204)
    return first


def pinned_image(blob, key):
    manifest = game_manifest()
    images = [im for im in manifest["images"] if (im["version"], im["program"]) == key]
    identity = TARGETS[key]
    if (manifest.get("format") != 1 or len(images) != 1 or images[0]["size"] != len(blob)
            or images[0]["sha256"] != identity or hashlib.sha256(blob).hexdigest() != identity):
        raise ValueError("Expected a unique pinned image")
    image = images[0]
    return manifest, image


# Offsets within the voice code are stable relative to the 15-byte block writer.
VOICE_BASE = {
    ("retail-1.00", "LAART000.DAT"): 0x309f0,
    ("retail-1.00", "LTART000.DAT"): 0x28cd0,
    ("patched-1994-11-04", "LAART000.DAT"): 0x308c0,
    ("patched-1994-11-04", "LTART000.DAT"): 0x28cb0,
}
VOICE_MEMORY = {
    "voice_operation_309f0": (0, 60, "lot7p_voice_write_block_"),
    "voice_operation_30a2c": (60, 56, "lot7p_voice_read_block_"),
    "voice_support_3608c": (22172, 24, "lot7p_voice_is_idle_"),
    "voice_support_36370": (22912, 124, "lot7p_voice_read_"),
    "voice_support_363ec": (23036, 128, "lot7p_voice_write_"),
    "voice_support_362fc": (22796, 56, "lot7p_release_voice_"),
    "voice_support_36334": (22852, 49, "lot7p_add_voice_priority_"),
}
VOICE_HELPERS = {
    "voice_support_35bfb": (21003, 8),
    "voice_support_35c22": (21042, 54),
    "voice_support_35dcc": (21468, 280),
    "voice_support_36370": (22912, 124),
    "voice_support_363ec": (23036, 128),
}


def require_voice_editions(row):
    _, size, _ = (GF1_LAYOUT if row["source"] in GF1_LAYOUT else VOICE_MEMORY)[row["source"]]
    editions = row["editions"]
    if (len(editions) != len(VOICE_BASE) or {(e["version"], e["name"]) for e in editions} != set(VOICE_BASE)
            or row["size"] != size or any(e.get("size", size) != size or e.get("defines") or e.get("types")
                                          or e.get("fields", row["fields"]) != row["fields"] for e in editions)):
        raise ValueError("Expected four complete voice routines with identical operands")


# Independent CODE positions, in retail campaign/prologue then patched campaign/prologue order.
DOS_ORDER = (("retail-1.00", "LAART000.DAT"), ("retail-1.00", "LTART000.DAT"),
             ("patched-1994-11-04", "LAART000.DAT"), ("patched-1994-11-04", "LTART000.DAT"))
DOS_STARTS = {
    "calibrate_delay": (0x2ee24, 0x27104, 0x2ecf4, 0x270e4),
    "delay_milliseconds": (0x2ee56, 0x27136, 0x2ed26, 0x27116),
    "delay_milliseconds_thunk": (0x26026, 0x1e2fe, 0x25eea, 0x1e2e2),
    "open_shared_handle": (0x258b9, 0x1db91, 0x25765, 0x1db5d),
    "set_handle_raw_mode": (0x25a9d, 0x1dd75, 0x25949, 0x1dd41),
    "read_handle": (0x25b03, 0x1dddb, 0x259af, 0x1dda7),
    "parse_command_arguments": (0x2e86b, 0x26b4b, 0x2e73b, 0x26b2b),
    "build_command_arguments": (0x2e7b4, 0x26a94, 0x2e684, 0x26a74),
    "raw_write_handle": (0x2efcd, 0x272ad, 0x2ee9d, 0x2728d),
    "write_handle": (0x25c06, 0x1dede, 0x25ab2, 0x1deaa),
    "has_command_line_option": (0x2f490, 0x27770, 0x2f360, 0x27750),
    "command_line_option_value": (0x2f4ec, 0x277cc, 0x2f3bc, 0x277ac),
    "save_segment_registers": (0x25fd2, 0x1e2aa, 0x25e7e, 0x1e276),
    "is_terminal": (0x2e945, 0x26c25, 0x2e815, 0x26c05),
    "read_stream_handle": (0x2672e, 0x1ea06, 0x265f2, 0x1e9ea),
    "delete_file": (0x34971, 0x2ccf0, 0x34841, 0x2ccd0),
    "read_console_input": (0x2f07e, 0x2735e, 0x2ef4e, 0x2733e),
    "read_console_byte": (None, None, 0x25282, 0x1d6a8),
    "console_input_available": (None, None, 0x25ed2, 0x1e2ca),
    "seek_handle": (0x25e4d, 0x1e125, 0x25cf9, 0x1e0f1),
    "tell_handle": (0x266ec, 0x1e9c4, 0x265b0, 0x1e9a8),
    "close_handle": (0x25bd3, 0x1deab, 0x25a7f, 0x1de77),
    "set_handle_flags": (0x2ea31, 0x26d11, 0x2e901, 0x26cf1),
    "get_interrupt_vector": (0x25e16, 0x1e0ee, 0x25cc2, 0x1e0ba),
}


def require_dos_editions(row):
    from omf_leaf import DOS_SERVICES

    stem = row["source"]
    code, bindings, _ = DOS_SERVICES[stem]
    starts = DOS_STARTS[stem]
    sites = {}
    for b in bindings:
        if isinstance(b, Abs32Binding) or getattr(b, "kind", None) == "abs32":
            sites.setdefault(b.define, []).append(b.offset)
    fields = [dict(symbol=name, target=2, width=4 if name.startswith("GAME_") or name == "DELAY_ITERATIONS_PER_SECOND" else 2,
                   delta=None, sites=offsets)
              for name, offsets in sites.items()]
    eds = row["editions"]
    if (len(eds) != 4 or {(e["version"], e["name"]) for e in eds} != set(DOS_ORDER)
            or row["size"] != (len(code) if starts[0] else 0) or row["fields"] != (fields if starts[0] else [])):
        raise ValueError("Expected complete DOS service layout")
    for e in eds:
        present = starts[DOS_ORDER.index((e["version"], e["name"]))] is not None
        selectors = {} if starts[0] else {"PATCHED": int(present)}
        if (e.get("defines", {}) != selectors or e.get("size", row["size"]) != (len(code) if present else 0)
                or e.get("fields", row["fields"]) != (fields if present else []) or e["types"]
                or (not present and (e["calls"] or e["values"]))):
            raise ValueError("Unexpected DOS service variant or relocation field")


def open_handle_targets(image, manifest, layout, pages, data_at, blob):
    """Creation uses the mask before the handle count and the stream parser's mode."""
    key = image["version"], image["program"]
    count, _ = runtime_handle_targets(blob, manifest, *key)["HANDLE_TABLE_COUNT"]
    mode, _ = runtime_stream_global_targets(blob, manifest, *key)["DEFAULT_STREAM_TRANSLATION"]
    start = data_at + layout.code_pages * 4096
    mask = complete_placement(image, manifest, "src/game/runtime_file_and_opl_data.asm", 2372) + 24
    if mask != start + count - 4 or blob[mask:mask+4] != bytes(4):
        raise ValueError("Incorrect file creation mask")
    require_no_intersecting_fixups(pages, mask - data_at, 4)
    return {"FILE_CREATE_MASK": count - 4, "DEFAULT_FILE_MODE": mode}


def argument_state_targets(image, manifest, layout, pages, data_at, blob):
    """Cross-check the two runtime pointer pairs and the game's BSS argv/argc."""
    data_base = layout.code_pages * 4096
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size

    def position(stem, size):
        return complete_placement(image, manifest, f"src/game/{stem}.asm", size) - data_at

    def pair(stem, size, offset):
        parent = position(stem, size) - data_base
        start = parent + offset
        if (parent < 0 or parent + size > min(stored, layout.data_size)
                or start % 4 or start + 8 > 0x10000):
            raise ValueError("Invalid initialized command-line pair")
        p = data_at + data_base + start
        if blob[p:p+8] != bytes(8):
            raise ValueError("Command-line pointers must start clear")
        require_no_intersecting_fixups(pages, data_base + start, 8)
        return start

    def reference(start, opcode, target, width):
        site = data_at + start
        if (blob[site-len(opcode):site] != opcode
                or blob[site:site + 4] != target.to_bytes(4, "little")):
            raise ValueError("Unexpected command-line state reference")
        require_canonical_page_fixups(pages, start, 4, {0: (2, target, width)})

    raw = pair("sound_driver_data", 2044, 1992)
    count = pair("runtime_initialized_state", 864, 88)
    entry = position("runtime_entry", 690)
    reference(entry + 535, b"\xa3", raw, 2)
    reference(entry + 541, b"\x89\x35", raw + 4, 2)
    options = position("has_command_line_option", 92)
    reference(options + 15, b"\x8b\x15", count, 2)
    reference(options + 31, b"\xa1", count + 4, 2)

    # The first priority-32 startup callback builds the vector. The wrapper
    # sets heap growth separately before passing the two BSS slots to main.
    startup_callback(blob, pages, layout, data_at, image, manifest, 0, 32,
                     position("build_command_arguments", 183))
    wrapper = position("main_wrapper", 74)
    site = data_at + wrapper
    target = wrapper + 53 + int.from_bytes(blob[site+49:site+53], "little", signed=True)
    if blob[site+48] != 0xe8 or target != position("initialize_heap_growth", 11):
        raise ValueError("Wrong startup heap initializer")
    require_no_intersecting_fixups(pages, wrapper + 48, 5)
    from verify import MAIN_WRAPPER_LAYOUTS
    vector = MAIN_WRAPPER_LAYOUTS[image["version"], image["program"]][0]
    if vector < stored or vector + 8 > layout.data_size or vector <= 0xffff or vector % 4:
        raise ValueError("Invalid game argument BSS position")
    reference(wrapper + 55, b"\x8b\x15", vector, 4)
    reference(wrapper + 60, b"\xa1", vector + 4, 4)
    return {"RAW_COMMAND_LINE": raw, "PROGRAM_NAME": raw + 4, "ARGUMENT_COUNT": count,
            "ARGUMENT_VECTOR": count + 4, "GAME_ARGUMENT_VECTOR": vector, "GAME_ARGUMENT_COUNT": vector + 4}


def check_runtime_calls(bindings, image, manifest, data_at, layout, start, edition):
    """Resolve each call to the beginning of a separately placed member."""
    calls = {}
    for b in bindings:
        if getattr(b, "kind", "rel32") != "rel32":
            continue
        target_entry = REPLACEMENTS.get(b.target_source)
        if target_entry:
            size, public = target_entry["size"], target_entry["symbol"]
        else:
            size, public = {
                "src/game/allocate_memory.asm": (107, "lot7p_allocate_memory_"),
                "src/game/stack_overflow.asm": (15, "lot7p_stack_overflow_"),
            }.get(b.target_source, (0, None))
        target = complete_placement(image, manifest, b.target_source, size) - data_at
        if not 0 <= target <= layout.code_size - size or public != b.symbol:
            raise ValueError("DOS service references a different routine")
        calls[b.define] = target - start
    if edition["calls"] != calls:
        raise ValueError("Wrong DOS service call target")


def delay_counter(blob, pages, data_at, layout, image, manifest, key):
    """The timer word lies between the stream list head and the pitch table in BSS."""
    from omf_leaf import FLI_UNITS, fli_source

    def placed(source, size):
        return complete_placement(image, manifest, source, size) - data_at

    calibrate = placed("src/game/calibrate_delay.asm", 50)
    delay = placed("src/game/delay_milliseconds.asm", 54)
    thunk = placed("src/game/delay_milliseconds_thunk.asm", 5)
    if delay != calibrate + 50:
        raise ValueError("Separated delay routines")
    startup_callback(blob, pages, layout, data_at, image, manifest, 2, 32, calibrate)
    update = key[0] == "patched-1994-11-04"
    player = placed(fli_source("play_fli", update), FLI_UNITS["play_fli"][update][0])
    direct_transfer(blob, pages, data_at, player + (214 if update else 201), b"\xe8", thunk)
    direct_transfer(blob, pages, data_at, thunk, b"\xe9", delay)

    head, _ = runtime_stream_global_targets(blob, manifest, *key)["STREAM_LIST"]
    slot = head + 4
    if slot % 4 or slot + 4 + 12 * 25 * 4 > layout.data_size:
        raise ValueError("Delay count and pitch table must fit in BSS")
    require_no_intersecting_fixups(pages, layout.code_pages * 4096 + slot, 4)
    pitch = placed("src/game/pitch_scale.asm", 167)
    data_reference(blob, pages, data_at, pitch + 26, b"\xa1", slot + 4, 4)
    data_reference(blob, pages, data_at, calibrate + 41, b"\x89\x35", slot, 4)
    data_reference(blob, pages, data_at, delay + 11, b"\x0f\xaf\x05", slot, 4)
    return slot


def dos_service_targets(fragment, row, edition, start, version, name, defines, blob):
    from build_c import c_byte_kinds
    from omf_leaf import DOS_SERVICES

    key = version, name
    stem = row["source"]
    source = f"src/game/{stem}.asm"
    manifest, image = pinned_image(blob, key)
    layout, pages, data_at = parse(blob)
    code, bindings, ranges = DOS_SERVICES[stem]
    entry = REPLACEMENTS[source]
    if (start != DOS_STARTS[stem][DOS_ORDER.index(key)] or start + len(code) > layout.code_size
            or complete_placement(image, manifest, source, len(code)) != data_at + start
            or entry["symbol"] != f"lot7p_{stem}_" or entry.get("inline_ranges", []) != [list(p) for p in ranges]
            or c_byte_kinds(entry).count(1) != len(code) - sum(n for _, n in ranges)):
        raise ValueError("DOS service span, public or attribution differs")
    if not bindings:
        if fragment != code or edition["calls"] or edition["values"]:
            raise ValueError("Expected a complete DOS service without external operands")
        return {}, []
    cls = (Mixed32Fragment if isinstance(bindings[0], Mixed32Binding) else
           Abs32Fragment if isinstance(bindings[0], Abs32Binding) else Rel32Fragment)
    if type(fragment) is not cls or fragment.data != code or fragment.bindings != bindings:
        raise ValueError("Wrong DOS service object or external operands")
    if stem in ("calibrate_delay", "delay_milliseconds", "delay_milliseconds_thunk"):
        counter = delay_counter(blob, pages, data_at, layout, image, manifest, key)
    if cls is not Abs32Fragment:
        check_runtime_calls(bindings, image, manifest, data_at, layout, start, edition)
        if cls is Rel32Fragment:
            if edition["values"]:
                raise ValueError("Unexpected absolute state in a DOS writer")
            return {}, []
        resolve = open_handle_targets if stem == "open_shared_handle" else argument_state_targets
        locations = resolve(image, manifest, layout, pages, data_at, blob)
        operands = [b for b in bindings if b.kind == "abs32"]
        values = {b.define: locations[b.define] for b in operands}
        if edition["values"] != values:
            raise ValueError("Wrong DOS service data target")
        defines.update(values)
        fixups, evidence = {}, []
        for b in operands:
            slot = values[b.define]
            width = 4 if b.define.startswith("GAME_") else 2
            fixups[b.offset] = (2, slot, width)
            evidence.append(dict(offset=b.offset, symbol=b.symbol, target_source=b.target_source,
                                 target_object=2, target_offset=slot, record_width=width))
        return fixups, evidence

    symbol = bindings[0].define
    if symbol == "DELAY_ITERATIONS_PER_SECOND":
        slot, width = counter, 4
    elif symbol == "HANDLE_FLAGS_POINTER":
        slot, width = runtime_handle_targets(blob, manifest, version, name)[symbol]
    else:
        member, size = {"CONSOLE_LOOKAHEAD": (2020, 4), "DOS_EXTENDER_KIND": (2034, 1)}[symbol]
        parent = complete_placement(image, manifest, bindings[0].target_source, 2044)
        data_start = data_at + layout.code_pages * 4096
        stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
        if (parent < data_start or parent + 2044 > min(len(blob), data_start + min(layout.data_size, stored))
                or blob[parent+member:parent+member+size] != bytes(size)):
            raise ValueError("Wrong initial console or DOS extender state")
        slot, width = parent + member - data_start, 2
        if slot % size or slot > 0xffff:
            raise ValueError("Invalid DOS DATA record")
        require_no_intersecting_fixups(pages, layout.code_pages * 4096 + slot, size)
    if (edition["values"] != {symbol: slot} or edition["calls"]
            or width != (4 if symbol == "DELAY_ITERATIONS_PER_SECOND" else 2)):
        raise ValueError("Wrong DOS state target")
    defines[symbol] = slot
    return ({b.offset: (2, slot, width) for b in bindings},
            [dict(offset=b.offset, symbol=b.symbol, target_source=b.target_source, target_object=2,
                  target_offset=slot, record_width=width) for b in bindings])


def voice_pool_layout(blob, manifest, image, layout, pages, data_at, key):
    """Derive the voice pool from the bounded BSS depth word and independent users."""
    context, _ = voice_critical_context(blob, manifest, *key)
    depth = context["VOICE_CRITICAL_DEPTH"]
    pool = depth + 72
    mask = pool + 32 * 12
    dma = mask + 16
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    if pool % 4 or not stored <= pool < dma <= layout.data_size - 2 * 17:
        raise ValueError("Voice slots or DMA channels outside zero-initialized DATA")
    require_no_intersecting_fixups(pages, layout.code_pages * 4096 + pool, mask + 4 - pool)
    require_no_intersecting_fixups(pages, layout.code_pages * 4096 + dma, 2 * 17)

    # The initializer clears the allocation mask and the first two fields.
    # Allocation writes all three fields. DMA configuration uses a separate pair.
    for stem, delta, extent, operands in (
        ("voice_support_36140", 22352, 76, {17: mask, 44: pool, 52: pool + 4}),
        ("voice_support_3618c", 22428, 368, {58: mask, 98: pool + 4, 105: pool, 113: pool + 8}),
        ("runtime_platform_36b20", 24880, 140, {14: dma}),
    ):
        address = VOICE_BASE[key] + delta
        source = f"src/game/{stem}.asm"
        if address + extent > layout.code_size or complete_placement(image, manifest, source, extent) != data_at + address:
            raise ValueError("Voice storage user position differs")
        for off, target in operands.items():
            site = data_at + address + off
            if int.from_bytes(blob[site:site+4], "little") != target:
                raise ValueError("Voice storage user selects a different slot")
            require_canonical_page_fixups(pages, address + off, 4, {0: (2, target, 4)})

    return depth, pool, mask, dma


def voice_pool_targets(fragment, row, edition, defines, blob, manifest, image, layout, pages, data_at):
    key = edition["version"], edition["name"]
    _, pool, mask, _ = voice_pool_layout(blob, manifest, image, layout, pages, data_at, key)
    symbol, slot, addend, sites = {
        "voice_support_362fc": ("STATE_F5F6C", mask, 0, [26, 36]),
        "voice_support_36334": ("STATE_F5DF0", pool + 4, 4, [31]),
    }[row["source"]]
    if (row["fields"] != [dict(symbol=symbol, target=2, width=4, delta=None, sites=sites)]
            or edition["values"] != {symbol: slot}):
        raise ValueError("Voice slot field, address or width differs")
    defines[symbol] = slot
    absolute = []
    for b in fragment.bindings:
        if b.kind != "abs32":
            continue
        if (b.define != symbol or b.symbol_addend != addend or
                fragment.data[b.offset:b.offset+4] != addend.to_bytes(4, "little")):
            raise ValueError("Wrong channel record member")
        absolute.append(dict(offset=b.offset, symbol=b.symbol, target_source=b.target_source,
                             target_object=2, target_offset=slot, record_width=4, symbol_addend=addend))
    return {site: (2, slot, 4) for site in sites}, absolute


def voice_memory_targets(fragment, row, edition, start, version, name, defines, blob):
    from build_c import c_byte_kinds
    from omf_leaf import (VOICE_MEMORY_MODULES, VOICE_IDLE_PUBLIC, VOICE_MIXED_MODULES,
                          VOICE_STATE_MODULES)

    key = version, name
    manifest, image = pinned_image(blob, key)
    layout, pages, data_at = parse(blob)
    base = VOICE_BASE[key]

    def check_unit(source, address, size):
        if (address < 0 or address + size > layout.code_size or
                complete_placement(image, manifest, source, size) != data_at + address):
            raise ValueError(f"Wrong voice placement for {source}")

    source = f"src/game/{row['source']}.asm"
    offset, size, public = VOICE_MEMORY[row["source"]]
    check_unit(source, base + offset, size)
    template, bindings, _ = VOICE_MEMORY_MODULES[public]
    idle, mixed = public == VOICE_IDLE_PUBLIC, public in VOICE_MIXED_MODULES
    cls = Mixed32Fragment if mixed else (Abs32Fragment if idle else Rel32Fragment)
    item = REPLACEMENTS[source]
    if (start != base + offset or item["symbol"] != public or not isinstance(fragment, cls) or
            fragment.data != template or fragment.bindings != bindings or
            c_byte_kinds(item).count(1) != size - (0 if idle else 5)):
        raise ValueError("Wrong voice instructions, operands or attribution")

    # The port function addresses move independently of the voice module.
    out8, out16 = RUNTIME_HELPER_STARTS[key][3:]
    helpers = {stem: (base + delta, length) for stem, (delta, length) in VOICE_HELPERS.items()}
    helpers.update(write_port_byte=(out8, 14), read_port_byte=(out8 + 14, 8), write_port_word=(out16, 11))
    calls = {}
    for b in bindings:
        if idle or (mixed and b.kind == "abs32"):
            continue
        target, extent = helpers[Path(b.target_source).stem]
        check_unit(b.target_source, target, extent)
        calls[b.define] = target - start
    if edition["calls"] != calls:
        raise ValueError("Wrong voice memory call targets")
    if public in VOICE_STATE_MODULES:
        return voice_pool_targets(fragment, row, edition, defines, blob, manifest, image, layout, pages, data_at)
    if not (idle or mixed):
        if row["fields"] or edition["values"]:
            raise ValueError("Unexpected DATA operands in voice block transfer")
        return {}, []

    # All five words/dwords live in the same initialized parent as the callbacks.
    data, parent_size, digest = VOICE_INIT_DATA_ANCHORS[key]
    parent = complete_placement(image, manifest, "src/game/runtime_voice_music_fpu_data.asm", parent_size)
    data_start = data_at + layout.code_pages * 4096
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    if (parent != data_start + data or data % 4 or data + parent_size > min(stored, layout.data_size)
            or hashlib.sha256(blob[parent:parent+parent_size]).hexdigest() != digest):
        raise ValueError("Wrong initialized voice DATA parent")
    if idle:
        # Independently confirm the compare and store in voice start.
        writer, extent = helpers["voice_support_35dcc"]
        check_unit("src/game/voice_support_35dcc.asm", writer, extent)
        for site in (29, 55):
            require_canonical_page_fixups(pages, writer + site, 4, {0: (2, data + 200, 2)})
        members = {"STATE_336C": (200, 4, 1)}
    else:
        # Register select, low address, high address and sample I/O.
        members = {"VOICE_REGISTER_PORT": (66, 2, 803), "STATE_32E8": (68, 2, 804),
                   "VOICE_DATA_PORT": (70, 2, 805), "STATE_32EC": (72, 2, 807)}
    fields, values, expected, absolute = [], {}, {}, []
    for symbol, (member, width, initial) in members.items():
        slot = values[symbol] = data + member
        if blob[parent+member:parent+member+width] != initial.to_bytes(width, "little"):
            raise ValueError("Wrong initial voice data")
        require_no_intersecting_fixups(pages, layout.code_pages * 4096 + slot, width)
        sites = [b.offset for b in bindings if b.define == symbol]
        fields.append(dict(symbol=symbol, target=2, width=2, delta=None, sites=sites))
    if row["fields"] != fields or edition["values"] != values:
        raise ValueError("Wrong voice DATA reference or record width")
    defines.update(values)
    for b in bindings:
        if b.define in values:
            expected[b.offset] = (2, values[b.define], 2)
            absolute.append(dict(offset=b.offset, symbol=b.symbol, target_source=b.target_source,
                                 target_object=2, target_offset=values[b.define], record_width=2))
    return expected, absolute


# The GF1 modules move with the 15-byte voice block writer. Keep the
# incoming calls independent of both the NASM defines and the OMF symbols.
# Each caller tuple gives source, displacement from VOICE_BASE, size and
# the offsets of the CALL opcodes within the caller.
GF1_LAYOUT = {
    "music_operation_316d0": (3296, 216, ()),
    "music_operation_31f4c": (5452, 336, ()),
    "music_operation_320b4": (5828, 360, ("music_operation_31c60", 4720, 212, 92)),
    "music_operation_3221c": (6188, 296, ("music_operation_317a8", 3512, 1080, 210)),
    "music_operation_33810": (11808, 248, ("music_operation_31654", 3172, 112, 20)),
    "music_operation_31ddc": (5100, 352, ("music_operation_33b68", 12664, 682, 238, 604)),
    "music_operation_31c60": (4720, 212, ("music_operation_33a80", 12432, 232, 219)),
    "music_operation_317a8": (3512, 1080, ("music_operation_31be0", 4592, 128, 90)),
    "music_operation_31be0": (4592, 128, ("music_operation_33b68", 12664, 682, 460, 521, 642)),
    "music_operation_31d34": (4932, 168, ("audio_backend_query_2d180", -14448, 2213, 1602, 2100)),
    "music_operation_32344": (6484, 64, ("music_operation_327a8", 7608, 1576, 597)),
    "music_operation_32384": (6548, 120, ("music_operation_327a8", 7608, 1576, 161)),
    "music_operation_323fc": (6668, 324, ("music_operation_3272c", 7484, 124, 41)),
    "music_operation_32540": (6992, 160, ("music_operation_325e0", 7152, 80, 41)),
    "music_operation_325e0": (7152, 80, ()),
    "music_operation_32630": (7232, 252, ("music_operation_3272c", 7484, 124, 95)),
    "music_operation_3272c": (7484, 124, ()),
    "music_operation_33300": (10512, 140, ("music_operation_33b68", 12664, 682, 545, 590)),
    "music_operation_33424": (10804, 1004, ()),
    "music_operation_3338c": (10652, 152, ()),
    "music_operation_33908": (12056, 56, ("music_operation_31654", 3172, 112, 88)),
    "music_operation_3395c": (12140, 164, ("music_operation_33b68", 12664, 682, 475, 654)),
    "music_operation_33b68": (12664, 682, ("audio_backend_query_2d180", -14448, 2213, 1532)),
    "music_operation_33a80": (12432, 232, ("audio_backend_query_2d180", -14448, 2213, 1540)),
    "music_operation_33a00": (12304, 117, ("music_operation_33b68", 12664, 682, 669)),
    "voice_support_357e0": (19952, 661, ("voice_support_35c22", 21042, 54, 44)),
    "voice_support_35728": (19768, 124, ("voice_support_357a4", 19892, 60, 44)),
    "voice_support_357a4": (19892, 60, ("voice_support_357e0", 19952, 661, 28, 626)),
    "runtime_platform_37580": (27536, 124, ()),
    "runtime_platform_375fc": (27660, 126, ()),
    "music_operation_33f20": (13616, 224, ("music_operation_34580", 15248, 797, 178, 680, 736)),
    "music_operation_34020": (13872, 48, ("music_operation_34050", 13920, 176, 150)),
    "music_operation_34050": (13920, 176, ("music_operation_3429c", 14508, 236, 137)),
    "music_operation_34100": (14096, 412, ("music_operation_34388", 14744, 100, 42)),
    "music_operation_3429c": (14508, 236, ("audio_backend_query_2d180", -14448, 2213, 1791)),
    "music_operation_34388": (14744, 100, ("audio_backend_query_2d180", -14448, 2213, 1735, 1882, 2204)),
    "music_operation_343ec": (14844, 404, ("music_operation_3429c", 14508, 236, 161)),
    "music_operation_34580": (15248, 797, ("music_operation_34050", 13920, 176, 157)),
    "voice_support_35d18": (21288, 180, ("voice_support_35dcc", 21468, 280, 255)),
    "voice_support_35dcc": (21468, 280, ("voice_operation_30150", -2208, 760, 324, 474)),
    "voice_support_35ee4": (21748, 300, ("voice_support_35d18", 21288, 180, 166)),
    "runtime_platform_36cf8": (25352, 104, ()),
    "patch_file_read": (25456, 48, ("validate_patch_file", 1808, 232, 60, 182)),
    "runtime_platform_36e0c": (25628, 152, ("music_operation_34020", 13872, 48, 15, 33)),
    "runtime_platform_36ea4": (25780, 132, ("music_operation_34000", 13840, 32, 12, 19)),
    "voice_support_3646c": (23164, 216, ("voice_support_35dcc", 21468, 280, 126, 202)),
    "voice_operation_30a64": (116, 172, ()),
    "voice_operation_30b10": (288, 308, ("load_patch_file", 2040, 1132, 660)),
    "voice_operation_30c44": (596, 228, ("music_operation_31654", 3172, 112, 46)),
    "voice_operation_30d28": (824, 100, ("audio_backend_query_2d180", -14448, 2213, 1910, 2119)),
    "voice_operation_30d8c": (924, 116, ()),
    "runtime_platform_36b20": (24880, 140, ("voice_support_35c70", 21120, 36, 21)),
    "runtime_platform_36bac": (25020, 292, ("voice_support_35ee4", 21748, 300, 161, 209)),
    "runtime_platform_36cd0": (25312, 40, ("voice_support_360a4", 22196, 149, 50)),
    "voice_support_36010": (22048, 124, ("load_patch_file", 2040, 1132, 875, 970)),
    "music_operation_33e20": (13360, 256, ("audio_backend_query_2d180", -14448, 2213, 1669)),
    "acknowledge_pic": (25912, 43, ("runtime_platform_37580", 27536, 124, 27)),
    "voice_support_36140": (22352, 76, ()),
    "voice_support_360a4": (22196, 149, ("voice_operation_2fd88", -3176, 200, 46)),
    "runtime_platform_37010": (26144, 334, ("load_patch_file", 2040, 1132, 1043)),
    "runtime_platform_37160": (26480, 36, ()),
    "runtime_platform_37184": (26516, 196, ("music_operation_3208c", 5788, 28, 14)),
    "runtime_platform_37248": (26712, 196, ()),
    "runtime_platform_3730c": (26908, 108, ()),
    "runtime_platform_37378": (27016, 106, ("music_operation_320a8", 5816, 12, 3)),
    "voice_operation_2f900": (-4336, 144, ("voice_operation_2ff04", -2796, 308, 283)),
    "voice_operation_2f9e8": (-4104, 476, ("voice_operation_2fbc4", -3628, 96, 52, 73)),
    "voice_operation_307fc": (-500, 465, ("audio_backend_dispatch_2ad20", -23760, 1198, 695)),
    "voice_operation_3078c": (-612, 112, ("voice_operation_307fc", -500, 465, 442)),
    "voice_operation_300c4": (-2348, 124, ("voice_operation_30150", -2208, 760, 198)),
    "voice_operation_30448": (-1448, 236, ("voice_timer_callback", -1212, 240, 40, 124, 194)),
    "voice_operation_2fe50": (-2976, 180, ("voice_operation_307fc", -500, 465, 359)),
    "voice_timer_callback": (-1212, 240, ()),
    "music_operation_31654": (3172, 112, ("load_patch_file", 2040, 1132, 253, 397, 685, 787, 954)),
    "voice_operation_2fd88": (-3176, 200, ("audio_backend_dispatch_29ebd", -27443, 3683, 2838, 2882, 3538)),
    "voice_operation_2fc24": (-3532, 68, ("audio_backend_dispatch_29ebd", -27443, 3683, 3296)),
    "voice_operation_2fd44": (-3244, 68, ("audio_backend_dispatch_29ebd", -27443, 3683, 3156)),
    "voice_operation_2fbc4": (-3628, 96, ("audio_backend_dispatch_29ebd", -27443, 3683, 3323)),
    "voice_operation_30038": (-2488, 140, ("voice_operation_30150", -2208, 760, 732)),
    "update_voice_control": (-4676, 340, ("voice_operation_2f900", -4336, 144, 110)),
    "voice_operation_2fc68": (-3464, 220, ("voice_operation_2fd44", -3244, 68, 47)),
    "runtime_platform_37680": (27792, 95, ("music_operation_3429c", 14508, 236, 53)),
    "voice_support_35a9c": (20652, 92, ()),
    "voice_support_35af8": (20744, 137, ("write_voice_addresses", -4760, 84, 28, 72)),
    "voice_operation_2f990": (-4192, 88, ("voice_operation_2fc24", -3532, 68, 49)),
    "write_voice_addresses": (-4760, 84, ("voice_operation_2f900", -4336, 144, 89)),
}


def startup_callback(blob, pages, layout, data_at, image, manifest, index, priority, target):
    """The loader zero-fills the last high address byte of the 16th record."""
    records = [p for p in image["pieces"] if
               manifest["assemblies"][p["assembly"]]["source"] == "src/game/callback_records.asm"]
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    table = layout.code_pages * 4096 + stored - 95
    if (len(records) != 1 or records[0]["start"] or records[0]["size"] != 95
            or manifest["assemblies"][records[0]["assembly"]]["size"] != 96
            or records[0]["offset"] != data_at + table or stored >= layout.data_size
            or not 0 <= index < 16 or not 0 <= target < layout.code_size):
        raise ValueError("Unexpected startup callback table or zero-fill boundary")
    data = blob[data_at+table:data_at+table+95]
    record = table + 6 * index
    if len(data) != 95 or (data + b"\0")[6*index:6*index+6] != bytes((0, priority)) + target.to_bytes(4, "little"):
        raise ValueError("Wrong startup callback or priority")
    require_canonical_page_fixups(pages, record, 6, {2: (1, target, 4)})


def gf1_group_entries(blob, pages, data_at, placed, group, first, label):
    from omf_leaf import GF1_PUBLICS

    for name, public in GF1_PUBLICS.items():
        if public not in group:
            continue
        delta, size, caller = GF1_LAYOUT[name]
        target = first + group[public]
        if placed(name, delta, size) != target:
            raise ValueError(f"Displaced GF1 {label} public")
        if caller:
            incoming = placed(*caller[:3])
            for site in caller[3:]:
                direct_transfer(blob, pages, data_at, incoming + site, b"\xe8", target)


def gf1_memory_entries(blob, pages, layout, data_at, image, manifest, placed):
    from omf_leaf import GF1_MEMORY

    first = placed("voice_operation_30a64", 116, 172)
    startup_callback(blob, pages, layout, data_at, image, manifest, 11, 0, first)
    gf1_group_entries(blob, pages, data_at, placed, GF1_MEMORY, first, "memory")
    direct_transfer(blob, pages, data_at, placed("audio_backend_dispatch_2ad20", -23760, 1198) + 967,
                    b"\xe8", placed("voice_operation_30b10", 288, 308))
    # The largest-block query has no surviving caller. Bound its far end
    # with the next module as well as its position after the total query.
    if placed("runtime_callback_thunks", 1040, 16) != first + 924:
        raise ValueError("Wrong end of GF1 memory module")


def gf1_memory_fields(blob, pages, layout, data_at, key, manifest, placed, used, state):
    context, _ = voice_critical_context(blob, manifest, *key)
    banks = context["VOICE_CRITICAL_DEPTH"] - 2072
    flag = VOICE_INIT_DATA_ANCHORS[key][0] + 208
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    data = layout.code_pages * 4096
    if banks % 2 or not stored <= banks <= layout.data_size - 2:
        raise ValueError("GF1 bank mask outside BSS")
    if not 0 <= flag < stored or blob[data_at+data+flag:data_at+data+flag+1] != b"\0":
        raise ValueError("Wrong GF1 memory initialization flag")
    require_no_intersecting_fixups(pages, data + banks, 2)
    require_no_intersecting_fixups(pages, data + flag, 1)
    init = placed("voice_operation_30a64", 116, 172)
    data_reference(blob, pages, data_at, init + 13, b"\xc6\x05", flag, 2)
    data_reference(blob, pages, data_at, init + 25, b"\x66\x89\x15", banks, 4)
    for stem, site in (("voice_operation_30b10", 51), ("voice_operation_30d28", 34),
                       ("voice_operation_30d8c", 34)):
        start = placed(stem, *GF1_LAYOUT[stem][:2])
        data_reference(blob, pages, data_at, start + site, b"\x66\x8b\x15", banks, 4)
    if "STATE_3374" in used:
        state("STATE_3374", flag, 2)
    if "STATE_F558C" in used:
        state("STATE_F558C", banks, 4)


def gf1_timer_entries(blob, pages, layout, data_at, image, manifest, placed):
    from omf_leaf import GF1_TIMERS

    # Timer 1 has no live caller. Require the complete five-public sequence,
    # the startup record and both Timer 2 edges around those two functions.
    first = placed("runtime_platform_37160", 26480, 36)
    startup_callback(blob, pages, layout, data_at, image, manifest, 15, 0, first)
    gf1_group_entries(blob, pages, data_at, placed, GF1_TIMERS, first, "timer")


def gf1_timer_fields(blob, pages, layout, data_at, key, manifest, placed, public, state):
    from omf_leaf import GF1_TIMER_INIT, GF1_TIMER_ON1, GF1_TIMER_ON2

    # The timer mask has both low-byte and dword accesses.
    # The initialized hardware ports use short fixups.
    init = voice_initializer_targets(blob, manifest, *key)
    control = init["STATE_F5DBC"]
    mask = control + 496
    data, extent, _ = VOICE_INIT_DATA_ANCHORS[key]
    page = layout.code_pages * 4096
    ports = data_at + page + data
    if (mask + 4 > layout.data_size or mask % 4 or blob[ports+52:ports+56] != bytes.fromhex("28022902")
            or blob[ports+64:ports+72] != bytes.fromhex("2203230324032503")):
        raise ValueError("Unexpected GF1 timer ports or mask")
    require_no_intersecting_fixups(pages, page + mask, 4)
    require_no_intersecting_fixups(pages, page + data + 52, 4)
    require_no_intersecting_fixups(pages, page + data + 64, 8)
    callbacks = placed("initialize_voice_callbacks", 19264, 92)
    data_reference(blob, pages, data_at, callbacks + 74, b"\x89\x15", control, 4)
    if public == GF1_TIMER_INIT:
        entry = placed("runtime_platform_37184", 26516, 196)
        data_reference(blob, pages, data_at, entry + 163, b"\x8b\x15", mask, 4)
        flag = data + extent - 12
        if blob[data_at+page+flag] != 0:
            raise ValueError("Wrong initial GF1 timer flag")
        require_no_intersecting_fixups(pages, page + flag, 1)
        state("STATE_37D0", flag, 2)
        state("STATE_F5FAC", mask, 4)
        state("STATE_F5DBC", control, 4)
        return

    entry = placed("runtime_platform_37160", 26480, 36)
    data_reference(blob, pages, data_at, entry + 16, b"\x89\x15", mask, 4)
    data_reference(blob, pages, data_at, entry + 26, b"\x88\x15", control, 4)
    if public in (GF1_TIMER_ON1, GF1_TIMER_ON2):
        state("STATE_32E6", data + 66, 2)
        state("STATE_32EA", data + 70, 2)
        state("STATE_F5DBC", control, 4)
        state("STATE_F5FAC", mask, 4)
        state("STATE_32D8", data + 52, 2)
        state("STATE_32DA", data + 54, 2)
    else:
        state("STATE_F5DBC", control, 4)
        state("STATE_F5FAC", mask, 4)
        state("STATE_32E6", data + 66, 2)
        state("STATE_32EA", data + 70, 2)


def gf1_stop_pointers(blob, pages, data_at, allocator, stop):
    # The allocator passes the same callback in EDX for both channels.
    for site in (allocator + 38, allocator + 94):
        off = data_at + site - 1
        if blob[off:off+5] != b"\xba" + stop.to_bytes(4, "little"):
            raise ValueError("Incorrect GF1 stop callback")
        require_canonical_page_fixups(pages, site - 1, 5, {1: (1, stop, 4)})


def gf1_signed_target(binding, entry, blob, pages, data_at, target):
    """The signed public sets ECX to one and joins the unsigned parser call."""
    from omf_leaf import (INTEGER_WRAPPER_PUBLIC, INTEGER_WRAPPER_SIGNED_PUBLIC,
                          INTEGER_WRAPPER_TEMPLATE, INTEGER_WRAPPER_SIGNED_OFFSET)

    signed = target + INTEGER_WRAPPER_SIGNED_OFFSET
    if (not isinstance(binding, Mixed32Binding) or binding.kind != "rel32"
            or binding.symbol != INTEGER_WRAPPER_SIGNED_PUBLIC or binding.define != "FUNCTION_37528"
            or binding.target_source != "src/game/runtime_platform_3751e.asm"
            or not entry or entry.get("symbol") != INTEGER_WRAPPER_PUBLIC
            or entry.get("source") != "src/c/integer_wrappers.c" or entry.get("kind", "code") != "code"
            or entry.get("le_object", 1) != 1 or entry.get("size") != len(INTEGER_WRAPPER_TEMPLATE)
            or blob[data_at+signed:data_at+target+18] != b"\x51\xb9\x01\0\0\0\xeb\xf1"):
        raise ValueError("Invalid signed integer entry")
    require_no_intersecting_fixups(pages, signed, 8)
    return signed


def gf1_config_fields(blob, pages, layout, data_at, key, manifest, image, state):
    context, _ = voice_critical_context(blob, manifest, *key)
    data, _, _ = VOICE_INIT_DATA_ANCHORS[key]
    page = layout.code_pages * 4096
    names = complete_placement(image, manifest, "src/game/shared_data.asm", 4008)
    name = names + 3416
    cursor = context["VOICE_CRITICAL_DEPTH"] - 32
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    if (not stored <= cursor <= layout.data_size - 4 or blob[name:name+9] != b"ULTRASND\0"
            or not data_at + page <= name <= data_at + page + stored - 9):
        raise ValueError("Incorrect GF1 environment name or cursor")
    require_no_intersecting_fixups(pages, name - data_at, 9)
    data_reference(blob, pages, data_at, page + data, b"", name - data_at - page, 2)
    state("STATE_32A4", data, 2)
    state("STATE_F5D84", cursor, 4)


def gf1_slot_fields(blob, pages, layout, data_at, key, manifest, image, placed, state):
    depth, pool, mask, _ = voice_pool_layout(blob, manifest, image, layout, pages, data_at, key)
    data, extent, _ = VOICE_INIT_DATA_ANCHORS[key]
    flag = data + extent - 238
    page = layout.code_pages * 4096
    if blob[data_at+page+flag] != 0:
        raise ValueError("Wrong voice initializer flag")
    require_no_intersecting_fixups(pages, page + flag, 1)
    count = depth - 4
    data_reference(blob, pages, data_at, placed("initialize_voice_runtime", -4976, 216) + 157,
                   b"\x66\x3b\x0d", count, 4)
    data_reference(blob, pages, data_at, placed("voice_support_362fc", 22796, 56) + 26,
                   b"\x8b\x15", mask, 4)
    data_reference(blob, pages, data_at, placed("voice_support_36334", 22852, 49) + 31,
                   b"\x01\x1c\x85", pool + 4, 4)
    state("STATE_36EE", flag, 2)
    state("STATE_F5F6C", mask, 4)
    state("STATE_F5DEC", pool, 4)
    state("STATE_F5DF0", pool + 4, 4)
    state("STATE_F5DA0", count, 4)


def gf1_dma_fields(blob, pages, layout, data_at, key, manifest, placed, state):
    context, _ = voice_critical_context(blob, manifest, *key)
    control = context["VOICE_CRITICAL_DEPTH"] + 56
    data, _, _ = VOICE_INIT_DATA_ANCHORS[key]
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    if not stored <= control <= layout.data_size - 3:
        raise ValueError("DMA state outside BSS")
    require_no_intersecting_fixups(pages, layout.code_pages * 4096 + control, 3)
    setup = placed("voice_support_35d18", 21288, 180)
    data_reference(blob, pages, data_at, setup + 36, b"\x66\xa3", control + 1, 4)
    data_reference(blob, pages, data_at, setup + 156, b"\x88\x0d", control, 4)
    data_reference(blob, pages, data_at, placed("voice_support_3608c", 22172, 24) + 5,
                   b"\x83\x3d", data + 200, 2)
    state("STATE_336C", data + 200, 2)
    state("STATE_F5DDD", control + 1, 4)
    state("STATE_F5DDC", control, 4)


def gf1_dma_entries(blob, pages, data_at, placed):
    """Two selectors feed configuration. Both transfer paths share one programmer."""
    from omf_leaf import GF1_DMA

    base = placed("runtime_platform_36b20", 24880, 140)
    gf1_group_entries(blob, pages, data_at, placed, GF1_DMA, base, "DMA")
    # The count reader has no surviving direct caller.
    if placed("patch_file_read", 25456, 48) != base + 576:
        raise ValueError("Wrong GF1 DMA end boundary")
    direct_transfer(blob, pages, data_at, placed("voice_support_35c94", 21156, 40) + 24, b"\xe8", base)


def gf1_dma_page_bytes(blob, pages, layout, data_at, key):
    # A zero-extended byte indexes words. Even the highest low byte
    # must stay inside the initialized parent in each edition.
    data, extent, _ = VOICE_INIT_DATA_ANCHORS[key]
    table = data + extent - 1036
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    page = layout.code_pages * 4096
    offset = data_at + page + table
    if (not data <= table <= min(data + extent, stored, layout.data_size, 65536) - 512
            or offset + 512 > len(blob)
            or blob[offset:offset+16] != bytes.fromhex("87008300810082008f008b0089008a00")):
        raise ValueError("Incorrect DMA selector range or page ports")
    require_no_intersecting_fixups(pages, page + table, 512)
    return table


def gf1_status_port(blob, pages, layout, data_at, key, placed):
    status = VOICE_INIT_DATA_ANCHORS[key][0] + 50
    location = layout.code_pages * 4096 + status
    if blob[data_at+location:data_at+location+2] != b"\x26\x02":
        raise ValueError("Incorrect GF1 interrupt status port")
    require_no_intersecting_fixups(pages, location, 2)
    data_reference(blob, pages, data_at, placed("voice_support_35728", 19768, 124) + 19,
                   b"\x66\xa1", status, 2)
    return status


def gf1_reset_fields(blob, pages, layout, data_at, key, manifest, placed, used, state):
    """Cross-check reset and ramp-down against the active-voice count."""
    if "STATE_32D6" in used:
        state("STATE_32D6", gf1_status_port(blob, pages, layout, data_at, key, placed), 2)
    if "VOICE_COUNT" in used:
        context, _ = voice_critical_context(blob, manifest, *key)
        count = context["VOICE_CRITICAL_DEPTH"] - 4
        init = placed("initialize_voice_runtime", -4976, 216)
        data_reference(blob, pages, data_at, init + 157, b"\x66\x3b\x0d", count, 4)
        data_reference(blob, pages, data_at, placed("music_operation_34580", 15248, 797) + 39,
                       b"\x66\x89\x15", count, 4)
        data_reference(blob, pages, data_at, placed("music_operation_34100", 14096, 412) + 18,
                       b"\x66\x3b\x1d", count, 4)
        state("VOICE_COUNT", count, 4)


def gf1_vector_fields(blob, pages, data_at, placed, start):
    """Check each immediate far offset and the CS half of both vector arguments."""
    for name, site, owner, delta, size in (
            ("CODE_37580", 9, "runtime_platform_37580", 27536, 124),
            ("CODE_375FC", 25, "runtime_platform_375fc", 27660, 126)):
        target = placed(owner, delta, size)
        at = data_at + start + site
        if blob[at-1:at+6] != b"\xbb" + target.to_bytes(4, "little") + b"\x8c\xc9":
            raise ValueError("Incorrect GF1 interrupt service address or code selector")
        require_canonical_page_fixups(pages, start + site - 1, 7, {1: (1, target, 4)})
        yield name, site, target


def gf1_driver_fields(blob, pages, layout, data_at, key, manifest, placed, used, state):
    """Locate the load count, IRQ/DMA selectors, port table and latched mixer state."""
    data, extent, _ = VOICE_INIT_DATA_ANCHORS[key]
    page = layout.code_pages * 4096
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    base = data_at + page + data
    if not 0 <= data < data + 74 + 256 <= data + extent <= min(stored, layout.data_size, 65536):
        raise ValueError("GF1 startup tables outside stored data")
    if blob[base+4:base+24] != bytes.fromhex("00000000 00000103 00020004 00000005 06000007"):
        raise ValueError("Incorrect voice driver count or IRQ lookup table")
    if blob[base+48:base+60] != bytes.fromhex("20022602280229022b022f02"):
        raise ValueError("Invalid mixer or interface ports")
    if blob[base+74:base+82] != bytes.fromhex("0001000200030405"):
        raise ValueError("Wrong DMA latch values")
    require_no_intersecting_fixups(pages, page + data + 4, 20)
    require_no_intersecting_fixups(pages, page + data + 48, 34)
    context, _ = voice_critical_context(blob, manifest, *key)
    depth = context["VOICE_CRITICAL_DEPTH"]
    if not stored <= depth + 4 <= layout.data_size - 5:
        raise ValueError("Invalid voice selector storage")
    require_no_intersecting_fixups(pages, page + depth + 4, 5)
    load = placed("music_operation_3429c", 14508, 236)
    init = placed("music_operation_34050", 13920, 176)
    interface = placed("music_operation_343ec", 14844, 404)
    end = placed("music_operation_34388", 14744, 100)
    dma = placed("voice_support_35cbc", 21196, 92)
    positions = (
        ("STATE_32A8", data+4, 2, load+11, b"\x8b\x15", end+26, b"\x8b\x15"),
        ("STATE_32AC", data+8, 2, init+58, b"\x80\xb8", interface+16, b"\x8a\xbb"),
        ("STATE_32EE", data+74, 2, placed("voice_support_35c70", 21120, 36)+6, b"\x80\xb8", interface+71, b"\x8a\x98"),
        ("STATE_F5DA2", context["VOICE_PENDING_FLAGS"], 4, load+40, b"\x66\x89\x15", end+8, b"\x66\x8b\x15"),
        ("STATE_F5DA8", depth+4, 4, load+80, b"\xc6\x05", interface+124, b"\x8a\x15"),
        ("STATE_F5DA9", depth+5, 4, dma+13, b"\xa0", init+126, b"\x88\x0d"),
        ("STATE_F5DAA", depth+6, 4, dma+38, b"\xa0", init+133, b"\xa2"),
        ("STATE_F5DAB", depth+7, 4, init+117, b"\x88\x1d", end+54, b"\x8a\x15"),
        ("STATE_F5DAC", depth+8, 4, init+82, b"\xa2", end+61, b"\xa0"))
    for name, address, width, a, op_a, b, op_b in positions:
        if name in used:
            data_reference(blob, pages, data_at, a, op_a, address, width)
            data_reference(blob, pages, data_at, b, op_b, address, width)
            state(name, address, width)
    for name, offset in (("STATE_32D4", 48), ("STATE_32DC", 56), ("STATE_32DE", 58)):
        if name in used:
            state(name, data + offset, 2)


def gf1_getds(blob, pages, data_at, layout, image, manifest, binding):
    return interrupt_getds(blob, pages, data_at, layout, image, manifest, binding, "FUNCTION_25848")


def interrupt_getds(blob, pages, data_at, layout, image, manifest, binding, label):
    """Watcom's interrupt prologue reloads DS using the CODE copy saved at startup."""
    entry = layout.entry
    if (binding.offset != 11 or binding.symbol != "__GETDS" or binding.define != label
            or binding.target_source != "src/game/runtime_entry.asm"
            or complete_placement(image, manifest, binding.target_source, 690) != data_at + entry):
        raise ValueError("Unexpected interrupt DS helper or owner")
    at = entry + 608
    if blob[data_at+at:data_at+at+8] != b"\x2e\x8e\x1d" + (entry+116).to_bytes(4, "little") + b"\xc3":
        raise ValueError("Incorrect interrupt data selector load")
    require_canonical_page_fixups(pages, at, 8, {3: (1, entry+116, 4)})
    return at


def gf1_dispatch_fields(blob, pages, layout, data_at, key, manifest, placed, used, state):
    """Recover callback words from their initializer and check the IRQ-specific selectors."""
    data, extent, _ = VOICE_INIT_DATA_ANCHORS[key]
    # The MIDI counter is 244 bytes from the end in both game layouts.
    midi_depth = extent - 244
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    pos = layout.code_pages * 4096 + data
    base = data_at + pos
    if (midi_depth < 132 or data < 0 or data + extent > min(stored, layout.data_size, 65536) or
            blob[base+60:base+64] != b"\x20\x03\x21\x03" or
            blob[base+84:base+132] != bytes(48) or blob[base+midi_depth:base+midi_depth+4] != bytes(4)):
        raise ValueError("Invalid GF1 serial ports, callback slots or nesting counters")
    for offset, length in ((60, 4), (84, 48), (midi_depth, 4)):
        require_no_intersecting_fixups(pages, pos+offset, length)
    context, _ = voice_critical_context(blob, manifest, *key)
    init = placed("initialize_voice_callbacks", 19264, 92)
    # Slot zero is reserved. Match every consumed address against
    # both the clear sequence and the corresponding installer.
    callback_slots = (
        ("VOICE_CALLBACK_SLOT_0", "355dc", 0x4bec, 56, 10),
        ("VOICE_CALLBACK_SLOT_1", "355dc", 0x4bec, 56, 24),
        ("VOICE_CALLBACK_SLOT_2", "35614", 0x4c24, 56, 10),
        ("VOICE_CALLBACK_SLOT_3", "35614", 0x4c24, 56, 24),
        ("STATE_3310", "3564c", 0x4c5c, 56, 10),
        ("STATE_3314", "3564c", 0x4c5c, 56, 24),
        ("STATE_3318", "35684", 0x4c94, 68, 9),
        ("STATE_331C", "35684", 0x4c94, 68, 37),
        ("STATE_3320", "356e8", 0x4cf8, 32, 7),
        ("STATE_3324", "356c8", 0x4cd8, 32, 7),
    )
    for index, (name, suffix, delta, size, site) in enumerate(callback_slots, 1):
        if name in used:
            word = data + 88 + 4*index
            data_reference(blob, pages, data_at, init + 8 + 6*index, b"\x89\x15", word, 2)
            setter = placed("voice_support_" + suffix, delta, size)
            data_reference(blob, pages, data_at, setter + site, b"\xb8", word, 2)
            state(name, word, 2)
    if "VOICE_RUNTIME_STATUS" in used:
        control = context["VOICE_CRITICAL_DEPTH"] + 24
        data_reference(blob, pages, data_at, init + 74, b"\x89\x15", control, 4)
        data_reference(blob, pages, data_at, placed("runtime_platform_37160", 26480, 36) + 26,
                       b"\x88\x15", control, 4)
        state("VOICE_RUNTIME_STATUS", control, 4)
    for name in ("VOICE_CRITICAL_DEPTH", "VOICE_PENDING_FLAGS"):
        if name in used:
            state(name, context[name], 4)
    if "STATE_32D6" in used:
        state("STATE_32D6", gf1_status_port(blob, pages, layout, data_at, key, placed), 2)
    for name, offset in (("STATE_32F8", 84), ("STATE_32E0", 60), ("STATE_32E2", 62), ("STATE_36E8", midi_depth)):
        if name in used:
            if name == "STATE_32F8":
                data_reference(blob, pages, data_at, init + 80, b"\x89\x15", data + offset, 2)
            state(name, data + offset, 2)
    if "STATE_F5DA4" in used:
        state("STATE_F5DA4", context["VOICE_CRITICAL_DEPTH"], 4)
    if "STATE_F5DA2" in used:
        state("STATE_F5DA2", context["VOICE_PENDING_FLAGS"], 4)
    if used & {"STATE_F5DAB", "STATE_F5DAC"}:
        gf1_driver_fields(blob, pages, layout, data_at, key, manifest, placed,
                          used & {"STATE_F5DAB", "STATE_F5DAC"}, state)


def gf1_wait_fields(blob, pages, layout, data_at, key, manifest, placed, state):
    context, _ = voice_critical_context(blob, manifest, *key)
    pending = context["VOICE_PENDING_FLAGS"]
    data, _, _ = VOICE_INIT_DATA_ANCHORS[key]
    data_reference(blob, pages, data_at, placed("voice_support_3608c", 22172, 24) + 5,
                   b"\x83\x3d", data + 200, 2)
    data_reference(blob, pages, data_at, placed("voice_support_35c22", 21042, 54) + 26,
                   b"\xf6\x05", pending, 4)
    state("STATE_336C", data + 200, 2)
    state("STATE_32D6", gf1_status_port(blob, pages, layout, data_at, key, placed), 2)
    state("VOICE_PENDING_FLAGS", pending, 4)


def gf1_transfer_fields(blob, pages, layout, data_at, key, manifest, placed, used, state):
    """Check the DMA page cursor against the transfer writer and completion callback."""
    context, _ = voice_critical_context(blob, manifest, *key)
    startup = voice_startup_targets(blob, manifest, *key)
    setup = placed("voice_support_35d18", 21288, 180)
    callback = placed("voice_support_35ee4", 21748, 300)
    init = placed("voice_support_35cbc", 21196, 92)
    reference = data_at + init + 60
    if (startup["CODE_35EE4"] != callback or
            blob[reference:reference+5] != b"\xb8" + callback.to_bytes(4, "little")):
        raise ValueError("Incorrect GF1 DMA callback registration")
    require_canonical_page_fixups(pages, init + 60, 5, {1: (1, callback, 4)})
    busy = startup["STATE_336C"]
    control = context["VOICE_CRITICAL_DEPTH"] + 56
    transfer = control - 16
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    if (not stored <= transfer <= layout.data_size - 19 or transfer % 4 or
            busy != VOICE_INIT_DATA_ANCHORS[key][0] + 200):
        raise ValueError("Incorrect GF1 transfer or busy state")
    require_no_intersecting_fixups(pages, layout.code_pages * 4096 + transfer, 19)
    fields = (("STATE_F5DCC", 0, 21, b"\x66\xa3", 68, b"\x66\x8b\x35"),
              ("STATE_F5DCE", 2, 15, b"\x66\x89\x35", 282, b"\x66\xff\x05"),
              ("STATE_F5DD0", 4, 27, b"\x89\x15", 262, b"\x29\x35"),
              ("STATE_F5DD4", 8, 44, b"\x89\x15", 97, b"\x89\x35"),
              ("STATE_F5DD8", 12, 50, b"\x89\x15", 32, b"\x01\x05"),
              ("STATE_F5DDC", 16, 156, b"\x88\x0d", 236, b"\x8a\x15"))
    for name, member, a, op_a, b, op_b in fields:
        data_reference(blob, pages, data_at, setup + a, op_a, transfer + member, 4)
        data_reference(blob, pages, data_at, callback + b, op_b, transfer + member, 4)
        if name in used:
            state(name, transfer + member, 4)
    if "STATE_F5DDD" in used:
        stop = placed("voice_support_360a4", 22196, 149)
        data_reference(blob, pages, data_at, stop + 32, b"\x66\x8b\x15", control + 1, 4)
        state("STATE_F5DDD", control + 1, 4)
    if "STATE_336C" in used:
        data_reference(blob, pages, data_at, init + 84, b"\xa3", busy, 2)
        state("STATE_336C", busy, 2)
    for name, site in (("STATE_F5DA9", 13), ("STATE_F5DAA", 38)):
        if name in used:
            data_reference(blob, pages, data_at, init + site, b"\xa0", startup[name], 4)
            state(name, startup[name], 4)
    if "VOICE_PENDING_FLAGS" in used:
        flags = context["VOICE_PENDING_FLAGS"]
        data_reference(blob, pages, data_at, placed("voice_support_35c22", 21042, 54) + 26, b"\xf6\x05", flags, 4)
        state("VOICE_PENDING_FLAGS", flags, 4)


def gf1_patch_read_fields(blob, pages, data_at, key, placed, state):
    """Tie the DOS 3Fh entry to the adjacent close service and the patch validator."""
    anchors = patch_io_targets(blob, *key)
    service = placed("dos_buffer_read_write", 42004, 49)
    reader = placed("patch_file_read", 25456, 48)
    if (anchors["dos_close_open_helpers"] != service + 52 or
            anchors["validate_patch_file"] != placed("validate_patch_file", 1808, 232)):
        raise ValueError("Wrong patch reader services or consumer")
    load = placed("load_patch_file", 2040, 1132)
    for site in (228, 372, 760):
        direct_transfer(blob, pages, data_at, load + site, b"\xe8", reader)
    state("PATCH_FILE_ERROR", anchors["error"], 4)


def gf1_irq_fields(blob, pages, layout, data_at, key, placed, public, state):
    """Check both directions of each packed selector, offset and vector number."""
    from omf_leaf import GF1_IRQ_SET

    # The eight DMA page words and a two-byte tag precede the IRQ table.
    table = gf1_dma_page_bytes(blob, pages, layout, data_at, key) + 18
    start = layout.code_pages * 4096 + table
    records = b"".join(bytes([v]) + bytes(7) for v in (*range(8, 16), *range(0x70, 0x78)))
    if blob[data_at+start:data_at+start+128] != records:
        raise ValueError("Wrong GF1 vector numbers or initial far addresses")
    require_no_intersecting_fixups(pages, start, len(records))
    install = placed("runtime_platform_36e0c", 25628, 152)
    remove = placed("runtime_platform_36ea4", 25780, 132)
    fields = (("STATE_33E2", 0, 26, b"\x66\x8b\x34\xdd", 105, b"\x66\x8b\x04\xdd"),
              ("STATE_33E8", 6, 41, b"\x66\x89\x14\xdd", 97, b"\x66\x8b\x0c\xdd"),
              ("STATE_33E4", 2, 48, b"\x89\x04\xdd", 112, b"\x8b\x1c\xdd"))
    for i in ((0, 1, 2) if public == GF1_IRQ_SET else (1, 0, 2)):
        name, member, a, op_a, b, op_b = fields[i]
        data_reference(blob, pages, data_at, install + a, op_a, table + member, 2)
        data_reference(blob, pages, data_at, remove + b, op_b, table + member, 2)
        state(name, table + member, 2)


def gf1_refill_registration(blob, pages, data_at, init, handler, dma_voice, install):
    """The initializer clears the DMA voice index between MOV EAX and CALL."""
    site = init + 165
    expected = b"\xb8" + struct.pack("<I", handler) + b"\x66\x89\x1d" + struct.pack("<I", dma_voice)
    if blob[data_at + site:data_at + site + len(expected)] != expected:
        raise ValueError("Incorrect GF1 refill callback or DMA voice index")
    require_canonical_page_fixups(pages, site, 12, {1: (1, handler, 4), 8: (2, dma_voice, 4)})
    direct_transfer(blob, pages, data_at, site + 12, b"\xe8", install)


def gf1_note_callback(blob, pages, data_at, site, opcode, target, install):
    """Check the relocated handler and the call that registers it."""
    pos = data_at + site
    # When EDX receives the stop handler, EAX then loads the voice priority.
    argument = b"\x8b\x45\xd8" if opcode == b"\xba" else b""
    if blob[pos-1:pos+4+len(argument)] != opcode + target.to_bytes(4, "little") + argument:
        raise ValueError("Wrong GF1 note callback")
    require_canonical_page_fixups(pages, site - 1, 5 + len(argument), {1: (1, target, 4)})
    direct_transfer(blob, pages, data_at, site + 4 + len(argument), b"\xe8", install)


def gf1_pitch_depth(blob, pages, data_at, handler, scale):
    """The last interpolation read overlaps the live MIDI IRQ nesting counter."""
    for offset, opcode in ((34, b"\x83\x3d"), (61, b"\xa1"), (67, b"\xff\x05"),
                           (108, b"\xa1"), (114, b"\xff\x0d")):
        data_reference(blob, pages, data_at, handler + offset, opcode, scale + 128 * 4, 2)


def gf1_volume_fields(blob, pages, data_at, adjust, initializer, curve, levels):
    # The channel paths in the per-voice update index the same 128-byte
    # curve. Startup clears the two synth words with one four-byte fill.
    data_reference(blob, pages, data_at, adjust + 81, b"\x8a\x80", curve, 2)
    data_reference(blob, pages, data_at, adjust + 117, b"\x8a\x92", curve, 2)
    # WCC sign-extends each synth word by loading the dword two bytes
    # earlier and shifting out its low half. Check both curve paths.
    for site in (102, 138):
        data_reference(blob, pages, data_at, adjust + site, b"\x8b\x04\x45", levels - 2, 4)
    data_reference(blob, pages, data_at, initializer + 151, b"\xb8", levels, 4)


def gf1_channel_defaults(blob, pages, data_at, page, flag, controller):
    """Identify the per-channel pitch ranges by their independent writer."""
    ranges = flag + 4
    data_reference(blob, pages, data_at, controller + 292, b"\x89\x04\x8d", ranges, 2)
    defaults = (2,) * 16 + (0,) * 48 + (100,) * 16 + (127,) * 16 + (16,) * 16
    if struct.unpack_from("<113I", blob, data_at + page + flag) != (1,) + defaults:
        raise ValueError("Wrong GF1 channel defaults")
    require_no_intersecting_fixups(pages, page + flag, 452)
    return ranges


def gf1_note_fields(blob, pages, layout, data_at, key, manifest, image, placed, used, state):
    """Locate GF1NOTE independently of the assembly's per-edition definitions."""
    voice, _ = voice_critical_context(blob, manifest, *key)
    depth = voice["VOICE_CRITICAL_DEPTH"]
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    # 32 packed voices, four layer indices per voice, four-byte note
    # records, 32 channels, two synthesizer levels and a timer count.
    voices = depth - 2056
    layers = voices + 32 * 33
    notes = layers + 32 * 4 * 2
    channels = notes + 32 * 4
    levels = channels + 32 * 18
    if not stored <= voices < levels + 6 <= depth <= layout.data_size:
        raise ValueError("Invalid GF1 note storage")
    adjust = placed("music_operation_317a8", *GF1_LAYOUT["music_operation_317a8"][:2])
    play = placed("music_operation_327a8", 7608, 1576)
    data_reference(blob, pages, data_at, adjust + 30, b"\xbb", voices, 4)
    data_reference(blob, pages, data_at, adjust + 50, b"\xbe", channels, 4)
    data_reference(blob, pages, data_at, play + 1543, b"\x66\x89\xb4\xc2", layers, 4)
    # Note-on writes the key, channel and flags at the same voice index.
    data_reference(blob, pages, data_at, play + 372, b"\x88\x0c\x85", notes + 1, 4)
    data_reference(blob, pages, data_at, play + 384, b"\x88\x0c\x85", notes + 2, 4)
    data_reference(blob, pages, data_at, play + 391, b"\x88\x14\x85", notes, 4)
    setter = placed("music_operation_33940", 12112, 28)
    data_reference(blob, pages, data_at, setter + 18, b"\x89\x1c\x45", channels + 6, 4)
    set_volume = placed("music_operation_31d34", 4932, 168)
    data_reference(blob, pages, data_at, set_volume + 65, b"\x66\x89\x14\x45", levels, 4)
    vibrato = placed("music_operation_31ddc", 5100, 352)
    data_reference(blob, pages, data_at, vibrato + 226, b"\x66\x8b\x15", levels + 4, 4)
    init = placed("initialize_voice_runtime", -4976, 216)
    data_reference(blob, pages, data_at, init + 157, b"\x66\x3b\x0d", depth - 4, 4)

    # The prologue stores twelve fewer bytes before the note tables.
    data, extent, digest = VOICE_INIT_DATA_ANCHORS[key]
    parent = complete_placement(image, manifest, "src/game/runtime_voice_music_fpu_data.asm", extent)
    page = layout.code_pages * 4096
    if (parent != data_at + page + data or data + extent > min(stored, layout.data_size)
            or hashlib.sha256(blob[parent:parent+extent]).hexdigest() != digest):
        raise ValueError("Wrong GF1 note table storage")
    active = data + extent - 888
    scale = active + 4 + 128
    flag = data - 452
    defaults = complete_placement(image, manifest, "src/game/music_defaults.asm", 500)
    if (defaults + 48 != data_at + page + flag or blob[defaults+48] != 1
            or blob[data_at+page+active] != 0):
        raise ValueError("Wrong GF1 note defaults")
    if "STATE_30B0" in used:
        # Pitch bend and vibrato read the first 12 dwords of music_defaults.
        semitones = (1024, 1085, 1149, 1218, 1290, 1367, 1448, 1534, 1625, 1722, 1825, 1933)
        if struct.unpack_from("<12I", blob, defaults) != semitones:
            raise ValueError("Wrong GF1 semitone table")
        require_no_intersecting_fixups(pages, page + flag - 48, 48)
        state("STATE_30B0", flag - 48, 2)
    if "STATE_30E4" in used:
        controller = placed("music_operation_33b68", 12664, 682)
        ranges = gf1_channel_defaults(blob, pages, data_at, page, flag, controller)
        # Six arrays of sixteen dwords precede the unused pan defaults.
        # Check the pitch reader as well as the controller's range write.
        bend = placed("music_operation_33a80", 12432, 232)
        data_reference(blob, pages, data_at, bend + 25, b"\x8b\x88", ranges, 2)
        for i, key_name in enumerate(("STATE_30E4", "STATE_3124", "STATE_3164",
                                      "STATE_31A4", "STATE_31E4", "STATE_3224")):
            if key_name in used:
                state(key_name, ranges + 64 * i, 2)
    else:
        require_no_intersecting_fixups(pages, page + flag, 1)
    if used.intersection(("STATE_34E8", "STATE_34EC", "STATE_36E4")):
        # Note 127 and the adjacent MIDI nesting counter both start at zero.
        gf1_pitch_depth(blob, pages, data_at, placed("runtime_platform_375fc", 27660, 126), scale)
        frequencies = tuple(int(440000 * 2**((i - 69) / 12)) for i in range(127))
        if struct.unpack_from("<129I", blob, data_at + page + scale) != frequencies + (0, 0):
            raise ValueError("Wrong GF1 note frequency table")
    require_no_intersecting_fixups(pages, page + active, 4 + 128 + 129 * 4)
    data_reference(blob, pages, data_at, adjust + 67, b"\x80\x3d", flag, 2)
    data_reference(blob, pages, data_at, play + 176, b"\x8b\x1c\x9d", scale, 2)
    if "STATE_3468" in used:
        gf1_volume_fields(blob, pages, data_at, adjust, placed("music_operation_316d0", 3296, 216),
                          active + 4, levels)
    for define, target in (("MUSIC_RUNTIME_ACTIVE", active), ("MUSIC_RUNTIME_FLAG", flag),
                           ("STATE_3468", active + 4),
                           ("STATE_34E8", scale), ("STATE_34EC", scale + 4),
                           ("STATE_36E4", scale + 127 * 4)):
        if define in used:
            state(define, target, 2)
    for define, target in (("MUSIC_CHANNELS", voices), ("STATE_F55AF", voices + 19),
                           ("STATE_F59BA", layers - 2), ("STATE_F5ABC", notes),
                           ("STATE_F5ABD", notes + 1), ("STATE_F5ABE", notes + 2),
                           ("MUSIC_NOTE_RECORDS", channels), ("VOICE_COUNT", depth - 4),
                           ("STATE_F5B3C", channels), ("STATE_F5B3D", channels + 1),
                           ("STATE_F5B3E", channels + 2), ("STATE_F5B46", channels + 10),
                           ("STATE_F5D7A", levels - 2),
                           ("STATE_F5B47", channels + 11), ("STATE_F5B4A", channels + 14),
                           ("STATE_F5D7C", levels),
                           ("STATE_F5D80", levels + 4), ("STATE_F5DA0", depth - 4)):
        if define in used:
            state(define, target, 4)


def gf1_targets(fragment, row, edition, start, version, name, defines, blob):
    from build_c import gf1_entry
    from omf_leaf import (CodeDigest, GF1_NOTES, GF1_NOTE_INIT, GF1_NOTE_STATUS, GF1_BEND, GF1_MIDI_BEND, GF1_PARAMETER,
                          GF1_STOP_NOTE_VOICE,
                          GF1_CHANGE_VOLUME, GF1_CALC_TREMOLO, GF1_VIBRATO_TICK, GF1_CALC_VIBRATO, VibratoFragment,
                          GF1_WAIT_NOTE_VOICE, GF1_STOP_NOTE, GF1_NOTE_HANDLER, GF1_VOLUME_HANDLER,
                          GF1_PUBLICS, GF1_MODULES, GF1_DETECT, GF1_CONTROL, GF1_STOP, GF1_REQUEST, GF1_REFILL,
                          GF1_PLAY, GF1_APPLY_VOLUME, GF1_TIMERS, GF1_WAVE, GF1_VOICE_INIT, GF1_UNLOAD_PATCH,
                          GF1_PIC, GF1_CONFIG, GF1_DMA_STOP, INTEGER_WRAPPER_SIGNED_OFFSET,
                          GF1_DMA, GF1_DMA_CONFIG, GF1_DMA_WAIT, GF1_MEMORY, GF1_IRQ, GF1_PATCH_READ,
                          GF1_TRANSFERS, GF1_XFER_START, GF1_CLEAR, GF1_CARD, GF1_DRIVER, GF1_VECTORS,
                          GF1_INTERRUPT_ENTRIES, GF1_SERVICE, GF1_MIDI_SERVICE, GF1_MIDI, GF1_DISPATCH)

    key = version, name
    base = VOICE_BASE[key]
    manifest, image = pinned_image(blob, key)
    layout, pages, data_at = parse(blob)

    def placed(stem, delta, size):
        pos = base + delta
        if (pos < 0 or pos + size > layout.code_size or
                complete_placement(image, manifest, f"src/game/{stem}.asm", size) != data_at + pos):
            raise ValueError(f"Wrong GF1 placement for {stem}")
        return pos

    stem = row["source"]
    delta, size, caller = GF1_LAYOUT[stem]
    public = GF1_PUBLICS[stem]
    template, bindings, _ = GF1_MODULES[public]
    if isinstance(template, CodeDigest):
        template = template.checked(getattr(fragment, "data", None))
    cls = Rel32Fragment if public == GF1_DETECT else Mixed32Fragment
    if public == GF1_VIBRATO_TICK:
        cls = VibratoFragment
    if (start != placed(stem, delta, size) or REPLACEMENTS[f"src/game/{stem}.asm"] != gf1_entry(public)
            or fragment != (cls(template, bindings) if bindings else template)):
        raise ValueError("Incorrect GF1 code or relocation declaration")
    if public == GF1_NOTE_INIT:
        startup_callback(blob, pages, layout, data_at, image, manifest, 12, 2, start)
    elif public == GF1_STOP_NOTE:
        play = placed("music_operation_327a8", 7608, 1576)
        gf1_note_callback(blob, pages, data_at, play + 335, b"\xba", start,
                          placed("voice_support_3618c", 22428, 368))
    elif public == GF1_VIBRATO_TICK:
        installer = placed("music_operation_3208c", 5788, 28)
        gf1_note_callback(blob, pages, data_at, installer + 10, b"\xb8", start + 16,
                          placed("runtime_platform_37184", 26516, 196))
    elif public == GF1_VOLUME_HANDLER:
        init = placed("music_operation_316d0", 3296, 216)
        gf1_note_callback(blob, pages, data_at, init + 173, b"\xb8", start,
                          placed("voice_support_3564c", 19548, 56))
    elif public == GF1_NOTE_HANDLER:
        init = placed("music_operation_316d0", 3296, 216)
        gf1_note_callback(blob, pages, data_at, init + 187, b"\xb8", start,
                          placed("voice_support_35614", 19492, 56))
    elif public == GF1_NOTE_STATUS:
        # No surviving caller. Bound this entry by the two voice procedures.
        placed("music_operation_32540", delta - 160, 160)
        placed("music_operation_32630", delta + size, 252)
    elif public in GF1_MEMORY:
        gf1_memory_entries(blob, pages, layout, data_at, image, manifest, placed)
    elif public in GF1_TIMERS:
        gf1_timer_entries(blob, pages, layout, data_at, image, manifest, placed)
    elif public in GF1_DMA:
        gf1_dma_entries(blob, pages, data_at, placed)
    elif public in GF1_IRQ:
        first = placed("runtime_platform_36e0c", 25628, 152)
        gf1_group_entries(blob, pages, data_at, placed, GF1_IRQ, first, "IRQ")
    elif public in (GF1_SERVICE, GF1_MIDI_SERVICE):
        install = placed("music_operation_34020", 13872, 48)
        entries = {name: address for name, _, address in gf1_vector_fields(blob, pages, data_at, placed, install)}
        vector = "CODE_37580" if public == GF1_SERVICE else "CODE_375FC"
        if entries[vector] != start:
            raise ValueError("Interrupt handler does not own the installed vector")
    elif public == GF1_VOICE_INIT:
        startup_callback(blob, pages, layout, data_at, image, manifest, 14, 0, start)
    elif caller:
        incoming = placed(*caller[:3])
        # The MIDI dispatcher tail-jumps with EAX, EDX and EBX still live.
        opcode = b"\xe9" if public in (GF1_MIDI_BEND, GF1_PARAMETER) else b"\xe8"
        for site in caller[3:]:
            direct_transfer(blob, pages, data_at, incoming + site, opcode, start)
    elif public != GF1_REFILL:  # Check its installer alongside the DMA voice index below.
        # No direct caller survives for make_physical_address. It sits
        # between the other two GF1ADDR entries in all four images.
        placed("voice_support_35a80", delta - 28, 28)
        placed("voice_support_35af8", delta + size, 137)
    if public == GF1_UNLOAD_PATCH:
        direct_transfer(blob, pages, data_at, placed("audio_backend_query_2d180", -14448, 2213) + 754, b"\xe8", start)
    if public == GF1_CALC_TREMOLO:
        note_on = placed("music_operation_327a8", 7608, 1576)
        direct_transfer(blob, pages, data_at, note_on + 1328, b"\xe8", start)
    if public == GF1_CHANGE_VOLUME:
        setter = placed("music_operation_31d34", *GF1_LAYOUT["music_operation_31d34"][:2])
        direct_transfer(blob, pages, data_at, setter + 131, b"\xe8", start)
    if public == GF1_CALC_VIBRATO:
        for owner, offset, extent, site in (("music_operation_31ddc", 5100, 352, 311),
                                            ("music_operation_327a8", 7608, 1576, 1279)):
            direct_transfer(blob, pages, data_at, placed(owner, offset, extent) + site, b"\xe8", start)
    if public == GF1_BEND:
        direct_transfer(blob, pages, data_at, placed("music_operation_33b68", 12664, 682) + 621, b"\xe8", start)
    if public in (GF1_STOP_NOTE_VOICE, GF1_WAIT_NOTE_VOICE):
        # Each of these paths calls stop before wait. The two MIDI loops
        # check the active flags a second time before waiting.
        for owner, offset, extent, stop, wait in (("music_operation_3338c", 10652, 152, 121, 128),
                                                  ("music_operation_33810", 11808, 248, 103, 210),
                                                  ("music_operation_33a00", 12304, 117, 38, 81)):
            site = stop if public == GF1_STOP_NOTE_VOICE else wait
            direct_transfer(blob, pages, data_at, placed(owner, offset, extent) + site, b"\xe8", start)
    if public == GF1_DISPATCH:
        direct_transfer(blob, pages, data_at, placed("runtime_platform_37580", 27536, 124) + 84, b"\xe8", start)
        direct_transfer(blob, pages, data_at, placed("voice_support_36010", 22048, 124) + 56, b"\xe8", start)
    if public == GF1_MIDI:
        direct_transfer(blob, pages, data_at, placed("runtime_platform_375fc", 27660, 126) + 90, b"\xe8", start)
    if public == GF1_CLEAR:
        direct_transfer(blob, pages, data_at, placed("music_operation_34388", 14744, 100) + 47, b"\xe8", start)
    if public == GF1_XFER_START:
        direct_transfer(blob, pages, data_at, placed("load_patch_file", 2040, 1132) + 933, b"\xe8", start)
    if public == GF1_PIC:
        direct_transfer(blob, pages, data_at, placed("runtime_platform_375fc", 27660, 126) + 27, b"\xe8", start)
    if public == GF1_REQUEST:
        direct_transfer(blob, pages, data_at, placed("voice_interrupt_callback", -972, 360) + 299, b"\xe8", start)
    if public == GF1_STOP:
        gf1_stop_pointers(blob, pages, data_at, placed("voice_operation_307fc", -500, 465), start)
        direct_transfer(blob, pages, data_at, placed("voice_operation_30448", -1448, 236) + 159, b"\xe8", start)
        direct_transfer(blob, pages, data_at, placed("voice_interrupt_callback", -972, 360) + 340, b"\xe8", start)
    if public == GF1_APPLY_VOLUME:
        for other, sites in (("voice_operation_2fd88", (97, 121)), ("voice_operation_30038", (71, 96))):
            incoming = placed(other, *GF1_LAYOUT[other][:2])
            for site in sites:
                direct_transfer(blob, pages, data_at, incoming + site, b"\xe8", start)

    out8, out16 = RUNTIME_HELPER_STARTS[key][3:]
    helpers = {**VOICE_HELPERS, "voice_support_35614": (19492, 56), "voice_support_3564c": (19548, 56),
               "music_operation_320a8": (5816, 12), "music_operation_320b4": (5828, 360),
               "music_operation_32dd0": (9184, 1328), "fill_pattern": (out8 + 1006 - base, 140),
               "write_port_byte": (out8 - base, 14),
               "read_port_byte": (out8 + 14 - base, 8), "write_port_word": (out16 - base, 11),
               "voice_support_35b89": (20889, 20), "voice_support_35c58": (21096, 9),
               "voice_support_35a80": (20624, 28), "music_operation_34000": (13840, 32),
               "voice_support_35b9d": (20909, 74), "voice_support_35be8": (20984, 19),
               "initialize_voice_callbacks": (19264, 92), "runtime_platform_376e0": (27888, 107),
               "voice_support_362fc": (22796, 56), "voice_support_35684": (19604, 68),
               "voice_support_3608c": (22172, 24),
               "voice_operation_2ff04": (-2796, 308), "voice_operation_30150": (-2208, 760),
               "find_environment_value": (-5677, 81), "runtime_platform_3751e": (27438, 18)}
    helpers["music_operation_3208c"] = (5788, 28)
    helpers["voice_support_3618c"] = (22428, 368)
    helpers["voice_support_36544"] = (23380, 426)
    helpers.update({"runtime_vector_set": (25604, 12), "runtime_vector_get": (25616, 12),
                    "dos_buffer_read_write": (42004, 49)})
    helpers.update({key: value[:2] for key, value in VOICE_MEMORY.items()})
    helpers.update({key: value[:2] for key, value in GF1_LAYOUT.items()})
    calls = {}
    for b in bindings:
        if getattr(b, "kind", "rel32") != "rel32":
            continue
        owner = Path(b.target_source).stem
        if owner == "runtime_entry" and public in (GF1_SERVICE, GF1_MIDI_SERVICE):
            target = gf1_getds(blob, pages, data_at, layout, image, manifest, b)
        else:
            target = placed(owner, *helpers[owner])
        if public == GF1_CONFIG and owner == "runtime_platform_3751e":
            target += INTEGER_WRAPPER_SIGNED_OFFSET
        direct_transfer(blob, pages, data_at, start + b.offset - 1, b"\xe8", target)
        calls[b.define] = target - start
    if edition["calls"] != calls:
        raise ValueError("Wrong GF1 port or service call")

    values, fields, expected, absolute = {}, [], {}, []

    def state(symbol, target, width):
        sites = [b.offset for b in bindings if b.define == symbol]
        values[symbol] = target
        fields.append(dict(symbol=symbol, target=2, width=width, delta=None, sites=sites))
        for site in sites:
            expected[site] = (2, target, width)

    used = {b.define for b in bindings if getattr(b, "kind", "rel32") == "abs32"}
    if public == GF1_PLAY:
        stop = placed("voice_operation_2fd88", -3176, 200)
        gf1_stop_pointers(blob, pages, data_at, start, stop)
        defines["CODE_2FD88"] = stop
        fields.append(dict(symbol="CODE_2FD88", target=1, width=4, delta=stop-start, sites=[38, 94]))
        for site in (38, 94):
            expected[site] = (1, stop, 4)
    if stem in GF1_NOTES:
        gf1_note_fields(blob, pages, layout, data_at, key, manifest, image, placed, used, state)
        if public == GF1_NOTE_INIT:
            for symbol, site, target in (("CODE_33424", 173, placed("music_operation_33424", 10804, 1004)),
                                         ("CODE_3338C", 187, placed("music_operation_3338c", 10652, 152))):
                defines[symbol] = target
                expected[site] = (1, target, 4)
                fields.append(dict(symbol=symbol, target=1, width=4, delta=target-start, sites=[site]))
    if public in GF1_MEMORY:
        gf1_memory_fields(blob, pages, layout, data_at, key, manifest, placed, used, state)
    if public in GF1_IRQ:
        gf1_irq_fields(blob, pages, layout, data_at, key, placed, public, state)
    if public == GF1_PATCH_READ:
        gf1_patch_read_fields(blob, pages, data_at, key, placed, state)
    if public == GF1_CONFIG:
        gf1_config_fields(blob, pages, layout, data_at, key, manifest, image, state)
    if public == GF1_VOICE_INIT:
        gf1_slot_fields(blob, pages, layout, data_at, key, manifest, image, placed, state)
    if public in GF1_DMA:
        _, _, _, channels = voice_pool_layout(blob, manifest, image, layout, pages, data_at, key)
        state("STATE_F5F7C", channels, 4)
        if public == GF1_DMA_CONFIG:
            # Validate the byte loads and selector checks at both entry points.
            config, _ = voice_config_context(blob, manifest, *key)
            if config["FUNCTION_36B20"] != start:
                raise ValueError("Incorrect voice channel configuration entry")
            state("STATE_33D0", gf1_dma_page_bytes(blob, pages, layout, data_at, key), 2)
    if public == GF1_DMA_WAIT:
        gf1_wait_fields(blob, pages, layout, data_at, key, manifest, placed, state)
    if public == GF1_VECTORS:
        for symbol, site, target in gf1_vector_fields(blob, pages, data_at, placed, start):
            defines[symbol] = target
            expected[site] = (1, target, 4)
            fields.append(dict(symbol=symbol, target=1, width=4, delta=target-start, sites=[site]))
    if public in GF1_INTERRUPT_ENTRIES:
        gf1_dispatch_fields(blob, pages, layout, data_at, key, manifest, placed, used, state)
    if public in GF1_CARD:
        gf1_reset_fields(blob, pages, layout, data_at, key, manifest, placed, used, state)
    if public in GF1_DRIVER:
        gf1_driver_fields(blob, pages, layout, data_at, key, manifest, placed, used, state)
    if public in GF1_TRANSFERS:
        gf1_transfer_fields(blob, pages, layout, data_at, key, manifest, placed, used, state)
    if public == GF1_DMA_STOP:
        gf1_dma_fields(blob, pages, layout, data_at, key, manifest, placed, state)
    if public in GF1_TIMERS:
        gf1_timer_fields(blob, pages, layout, data_at, key, manifest, placed, public, state)
    if "VOICE_RECORDS" in used or public == GF1_WAVE:
        context, _ = voice_critical_context(blob, manifest, version, name)
    if "VOICE_RECORDS" in used:
        # The DMA voice index immediately follows 32 packed records.
        records = context["VOICE_CRITICAL_DEPTH"] - 0x23c8
        stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
        if not stored <= records <= layout.data_size - 32 * 221 - 2:
            raise ValueError("Packed GF1 voice records outside uninitialized data")
        init = placed("initialize_voice_runtime", -4976, 216)
        control = placed("update_voice_control", -4676, 340)
        data_reference(blob, pages, data_at, init + 31, b"\xb8", records, 4)
        data_reference(blob, pages, data_at, init + 173, b"\x66\x89\x1d", records + 32 * 221, 4)
        if public == GF1_CONTROL:
            writer = placed("voice_operation_2f900", -4336, 144)
            data_reference(blob, pages, data_at, writer + 18, b"\x69\xf0\xdd\0\0\0\x81\xc6", records, 4)
        else:
            data_reference(blob, pages, data_at, control + 19, b"\x69\xd8\xdd\0\0\0\x81\xc3", records, 4)
        state("VOICE_RECORDS", records, 4)
        if public == GF1_REFILL:
            # ACTIVE_VOICE_COUNT stores the index written by the transfer.
            dma_voice = records + 32 * 221
            gf1_refill_registration(blob, pages, data_at, init, start, dma_voice,
                                    placed("voice_support_355dc", 19436, 56))
            transfer = placed("voice_operation_30150", -2208, 760)
            data_reference(blob, pages, data_at, transfer + 164, b"\x66\xa3", dma_voice, 4)
            data_reference(blob, pages, data_at, transfer + 194, b"\x8a\x1d", dma_voice + 2, 4)
            state("ACTIVE_VOICE_COUNT", dma_voice, 4)
        if "VOICE_RUNTIME_FLAG_0" in used:
            flag = records + 32 * 221 + 2
            if context["VOICE_PENDING_FLAGS"] - flag != 2084:
                raise ValueError("Wrong GF1 runtime flag or pending word")
            stop = placed("voice_operation_2fd88", -3176, 200)
            data_reference(blob, pages, data_at, init + 26, b"\x88\x15", flag, 4)
            data_reference(blob, pages, data_at, stop + 53, b"\x80\x3d", flag, 4)
            state("VOICE_RUNTIME_FLAG_0", flag, 4)
        if "VOICE_COUNT" in used:
            count = context["VOICE_CRITICAL_DEPTH"] - 4
            timer = placed("voice_timer_callback", -1212, 240)
            data_reference(blob, pages, data_at, init + 157, b"\x66\x3b\x0d", count, 4)
            data_reference(blob, pages, data_at, timer + 81, b"\x66\x8b\x1d", count, 4)
            state("VOICE_COUNT", count, 4)

    if "STATE_3328" in used:
        data, _, _ = VOICE_INIT_DATA_ANCHORS[key]
        rate = data + 132
        page = layout.code_pages * 4096
        table = bytes(28) + b"".join((617400 // n).to_bytes(2, "little") for n in range(14, 33))
        if blob[data_at+page+rate:data_at+page+rate+len(table)] != table:
            raise ValueError("Invalid GF1 sample rate table")
        require_no_intersecting_fixups(pages, page + rate, len(table))
        if public == GF1_WAVE:
            if context["STATE_332C"] != rate + 4:
                raise ValueError("Wrong GF1 state word in unused rate slots")
            count = context["VOICE_CRITICAL_DEPTH"] - 4
            frequency = placed("voice_operation_2fc68", -3464, 220)
            data_reference(blob, pages, data_at, frequency + 24, b"\x66\xa1", count, 4)
            data_reference(blob, pages, data_at, frequency + 32, b"\x66\x8b\x04\x45", rate, 2)
            state("STATE_F5DA0", count, 4)
        else:
            setup = placed("runtime_platform_37010", 26144, 334)
            data_reference(blob, pages, data_at, setup + 278, b"\x66\x8b\x04\x45", rate, 2)
        state("STATE_3328", rate, 2)

    if used & {"VOICE_SELECT_PORT", "VOICE_REGISTER_PORT", "STATE_32E4"}:
        data, extent, digest = VOICE_INIT_DATA_ANCHORS[key]
        parent = complete_placement(image, manifest, "src/game/runtime_voice_music_fpu_data.asm", extent)
        stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
        page = layout.code_pages * 4096
        if (parent != data_at + page + data or data + extent > min(stored, layout.data_size)
                or hashlib.sha256(blob[parent:parent+extent]).hexdigest() != digest
                or blob[parent+64:parent+72] != bytes.fromhex("2203230324032503")):
            raise ValueError("Unexpected GF1 port table")
        require_no_intersecting_fixups(pages, page + data + 64, 8)
        control = placed("update_voice_control", -4676, 340)
        reader = placed("voice_support_36370", 22912, 124)
        if public == GF1_CONTROL:
            pan = placed("voice_operation_2f990", -4192, 88)
            data_reference(blob, pages, data_at, pan + 23, b"\x66\xa1", data + 64, 2)
        else:
            data_reference(blob, pages, data_at, control + 31, b"\x66\x8b\x0d", data + 64, 2)
        data_reference(blob, pages, data_at, reader + 24, b"\x66\xa1", data + 66, 2)
        if "VOICE_SELECT_PORT" in used:
            state("VOICE_SELECT_PORT", data + 64, 2)
        if "STATE_32E4" in used:
            state("STATE_32E4", data + 64, 2)
            state("STATE_32E6", data + 66, 2)
        else:
            state("VOICE_REGISTER_PORT", data + 66, 2)
        for symbol in ("VOICE_DATA_PORT", "STATE_32EA"):
            if symbol in used:
                data_reference(blob, pages, data_at, reader + 84, b"\x66\xa1", data + 70, 2)
                state(symbol, data + 70, 2)
        if "STATE_32E8" in used:
            data_reference(blob, pages, data_at, reader + 39, b"\x66\xa1", data + 68, 2)
            state("STATE_32E8", data + 68, 2)
        if "STATE_32EC" in used:
            if blob[parent+72:parent+74] != b"\x27\x03":
                raise ValueError("Wrong GF1 sample data port")
            require_no_intersecting_fixups(pages, page + data + 72, 2)
            data_reference(blob, pages, data_at, reader + 97, b"\x66\xa1", data + 72, 2)
            state("STATE_32EC", data + 72, 2)
    if stem in GF1_NOTES or public in (GF1_REFILL, *GF1_TRANSFERS, *GF1_CARD, *GF1_DRIVER, *GF1_INTERRUPT_ENTRIES):
        # Driver globals and ports are interleaved in first-use order.
        fields.sort(key=lambda f: f["sites"][0])
    if public == GF1_VIBRATO_TICK:
        # The manifest lists the JMP operand between DATA references,
        # then the four phase targets in table order. OMF uses site order.
        if (defines.get("CODE_BASE") != start or fragment.internal_targets != VibratoFragment.internal_targets
                or defines.get("CODE_31F3C", start) != start):
            raise ValueError("Wrong vibrato phase table base or targets")
        fields.insert(2, dict(symbol="CODE_31F3C", target=1, width=4, delta=0, sites=[123]))
        for site, target in fragment.internal_targets:
            if site < 16:
                fields.append(dict(symbol=f"TABLE_TARGET_{site // 4}", target=1, width=4, delta=target, sites=[site]))
            expected[site] = (1, start + target, 4)
            absolute.append(dict(offset=site, symbol="CODE_BASE", target_source=f"src/game/{stem}.asm",
                                 target_object=1, target_offset=start + target, record_width=4, internal=True))
    if row["fields"] != fields or edition["values"] != values:
        raise ValueError("Wrong GF1 record, port or target width")
    defines.update(values)
    for b in bindings:
        if b.offset in expected:
            obj, target, width = expected[b.offset]
            if fragment.data[b.offset:b.offset+4] != b.symbol_addend.to_bytes(4, "little", signed=True):
                raise ValueError("Wrong GF1 record member")
            result = dict(offset=b.offset, symbol=b.symbol, target_source=b.target_source,
                          target_object=obj, target_offset=target, record_width=width)
            if b.symbol_addend or public in GF1_DMA:
                result["symbol_addend"] = b.symbol_addend
            absolute.append(result)
    if public == GF1_VIBRATO_TICK:
        absolute.sort(key=lambda field: field["offset"])
    return expected, absolute


def runtime_helper_targets(fragment, row, edition, start, version, name, defines, blob):
    from build_c import c_byte_kinds
    from omf_leaf import SCALAR_GETTERS

    source = row["source"]
    key = version, name
    manifest, image = pinned_image(blob, key)
    layout, pages, data_at = parse(blob)
    unit = f"src/game/{source}.asm"
    size = len(fragment)
    index = (RUNTIME_GETTERS if source in RUNTIME_GETTERS else PORT_WRITERS)[source][0]
    if (start != RUNTIME_HELPER_STARTS[key][index] or start + size > layout.code_size or
            complete_placement(image, manifest, unit, size) != data_at + start):
        raise ValueError(f"Wrong runtime helper location for {source}")
    if source in PORT_WRITERS:
        _, template = PORT_WRITERS[source]
        entry = REPLACEMENTS[unit]
        if fragment != template or c_byte_kinds(entry).count(1) != size:
            raise ValueError("Port output instructions or inline attribution differ")
        return {}, []

    _, public, parent_size, member, initial = RUNTIME_GETTERS[source]
    binding, template = SCALAR_GETTERS[public]
    if (not isinstance(fragment, Abs32Fragment) or fragment.bindings != (binding,) or
            fragment.data != template or REPLACEMENTS[unit]["symbol"] != public):
        raise ValueError("Wrong runtime getter or addressing mode")
    # The raw DOS error dword follows errno in the range zeroed at startup.
    if source == "dos_error_address":
        slot = runtime_errno_target(blob, manifest, version, name) + 4
        width = 4
    else:
        data_start = data_at + layout.code_pages * 4096
        stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
        parent = complete_placement(image, manifest, binding.target_source, parent_size)
        if (parent < data_start or parent + parent_size >
                min(len(blob), data_start + stored, data_start + layout.data_size)):
            raise ValueError("Runtime getter parent outside stored DATA")
        slot = parent - data_start + member
        width = 2
        if blob[parent+member:parent+member+4] != initial.to_bytes(4, "little"):
            raise ValueError("Wrong runtime getter initializer")
    if slot % 4 or not 0 <= slot <= layout.data_size - 4:
        raise ValueError("Runtime getter requires an aligned DATA dword")
    require_no_intersecting_fixups(pages, layout.code_pages * 4096 + slot, 4)
    fields = [dict(symbol=binding.define, target=2, width=width, delta=None, sites=[1])]
    if (row["fields"] != fields or edition.get("fields", fields) != fields or
            edition["values"] != {binding.define: slot} or defines.get(binding.define, slot) != slot):
        raise ValueError("Runtime getter target or record width differs from DATA anchor")
    defines[binding.define] = slot
    return {1: (2, slot, width)}, [dict(offset=1, symbol=binding.symbol, target_source=binding.target_source,
                                      target_object=2, target_offset=slot, record_width=width)]


def require_runtime_editions(row):
    source = row["source"]
    size = 6 if source in RUNTIME_GETTERS else len(PORT_WRITERS[source][1])
    editions = row["editions"]
    if (len(editions) != 4 or {(e["version"], e["name"]) for e in editions} != set(RUNTIME_HELPER_STARTS)
            or row["size"] != size or any(e.get("size", size) != size or e.get("calls") or
                                          e.get("fields", row["fields"]) != row["fields"] for e in editions)
            or (source in PORT_WRITERS and row["fields"])):
        raise ValueError("Expected all four complete runtime helper variants")


def absolute_leaf_targets(fragment, row, edition, mapping, start, version, name, defines, blob=None):
    """Resolve the observed CS alphabet load and require its exact LE declaration."""
    if row.get('source') in ('available_stack_bytes','voice_operation_30140'):
        return runtime_small_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source') in ('voice_support_35be8','voice_support_35bfb'):
        return voice_critical_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='initialize_heap_growth':
        return heap_growth_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='shared_library_2dc62':
        from omf_leaf import EXIT_DISPATCH_BINDINGS,EXIT_DISPATCH_C_TEMPLATE
        if fragment.bindings!=EXIT_DISPATCH_BINDINGS or fragment.data!=EXIT_DISPATCH_C_TEMPLATE:
            raise ValueError('Wrong complete exit-dispatch fragment')
        manifest=game_manifest()
        targets=exit_callback_targets(blob,manifest,version,name)
        fields=[dict(symbol='STATE_F349C',target=2,width=4,delta=None,sites=[4,12]),dict(symbol='STATE_F34A0',target=2,width=4,delta=None,sites=[32])]
        if edition.get('fields',row['fields'])!=fields:raise ValueError('Exit dispatch LE roles differ')
        expected={};absolute=[]
        for binding in fragment.bindings:
            obj,target,width=targets[binding.define]
            if (obj,width)!=(2,4) or edition.get('values',{}).get(binding.define)!=target or (binding.define in defines and defines[binding.define]!=target):
                raise ValueError('Exit dispatch definition differs from independent state anchor')
            defines[binding.define]=target;expected[binding.offset]=(obj,target,width)
            absolute.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,target_object=obj,target_offset=target,record_width=width))
        return expected,absolute
    if row.get('source')=='shared_library_2dc8e':
        from omf_leaf import EXIT_REGISTER_BINDINGS,EXIT_REGISTER_TEMPLATE
        if fragment.bindings!=EXIT_REGISTER_BINDINGS or fragment.data!=EXIT_REGISTER_TEMPLATE:
            raise ValueError('Wrong complete exit-registration fragment')
        manifest=game_manifest()
        targets=exit_callback_targets(blob,manifest,version,name)
        expected={};absolute=[];fields={}
        for binding in fragment.bindings:
            obj,target,width=targets[binding.define]
            field=fields.setdefault(binding.define,dict(symbol=binding.define,target=obj,width=width,delta=target-start if obj==1 else None,sites=[]))
            field['sites'].append(binding.offset)
            if ((obj==2 and edition.get('values',{}).get(binding.define)!=target)
                    or (binding.define in defines and defines[binding.define]!=target)):
                raise ValueError('Exit registration definition differs from independent anchor')
            defines[binding.define]=target;expected[binding.offset]=(obj,target,width)
            absolute.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,target_object=obj,target_offset=target,record_width=width))
        if edition.get('fields',row['fields'])!=list(fields.values()):raise ValueError('Exit registration LE roles differ')
        return expected,absolute
    if row.get('source')=='initialize_runtime_callbacks':
        from omf_leaf import RUNTIME_CALLBACK_INIT_BINDINGS,RUNTIME_CALLBACK_INIT_TEMPLATE
        if fragment.bindings!=RUNTIME_CALLBACK_INIT_BINDINGS or fragment.data!=RUNTIME_CALLBACK_INIT_TEMPLATE:
            raise ValueError('Wrong complete runtime callback initializer')
        manifest=game_manifest()
        targets=runtime_callback_init_targets(blob,manifest,version,name)
        expected={};absolute=[];fields=[]
        for binding in fragment.bindings:
            obj,target,width=targets[binding.define]
            fields.append(dict(symbol=binding.define,target=obj,width=width,delta=target-start if obj==1 else None,sites=[binding.offset]))
            if ((obj==2 and edition.get('values',{}).get(binding.define)!=target)
                    or (binding.define in defines and defines[binding.define]!=target)):
                raise ValueError('Runtime callback initializer definition differs from independent anchor')
            defines[binding.define]=target;expected[binding.offset]=(obj,target,width)
            absolute.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,target_object=obj,target_offset=target,record_width=width))
        if edition.get('fields',row['fields'])!=fields:raise ValueError('Runtime callback LE roles differ')
        return expected,absolute
    if row.get('source')=='heap_tail_size':
        from omf_leaf import HEAP_TAIL_BINDINGS,HEAP_TAIL_TEMPLATE
        if fragment.bindings!=HEAP_TAIL_BINDINGS or fragment.data!=HEAP_TAIL_TEMPLATE:
            raise ValueError('Wrong complete heap-tail fragment')
        manifest=game_manifest()
        targets=heap_tail_targets(blob,manifest,version,name)
        fields=[dict(symbol=b.define,target=2,width=2,delta=None,sites=[b.offset]) for b in fragment.bindings]
        if edition.get('fields',row['fields'])!=fields:
            raise ValueError('Heap-tail DATA relocation roles differ')
        expected={};absolute=[]
        for binding in fragment.bindings:
            target=targets[binding.define]
            if (edition.get('values',{}).get(binding.define)!=target
                    or (binding.define in defines and defines[binding.define]!=target)):
                raise ValueError('Heap-tail definition differs from independent DATA parent')
            defines[binding.define]=target;expected[binding.offset]=(2,target,2)
            absolute.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,
                                 target_object=2,target_offset=target,record_width=2))
        return expected,absolute

    binding, = fragment.bindings
    if binding.offset==1:
        from omf_leaf import ERRNO_ADDRESS_BINDING
        if fragment.bindings!=(ERRNO_ADDRESS_BINDING,) or row.get('source')!='errno_address':
            raise ValueError('Wrong errno getter role')
        manifest=game_manifest()
        slot=runtime_errno_target(blob,manifest,version,name)
        if (edition.get('fields',row['fields'])!=[dict(symbol='ERRNO_VALUE',target=2,width=4,delta=None,sites=[1])]
                or edition.get('values',{}).get('ERRNO_VALUE')!=slot
                or ('ERRNO_VALUE' in defines and defines['ERRNO_VALUE']!=slot)):
            raise ValueError('Errno getter differs from independently anchored DATA word')
        defines['ERRNO_VALUE']=slot
        return {1:(2,slot,4)},[dict(offset=1,symbol=binding.symbol,target_source=binding.target_source,target_object=2,target_offset=slot,record_width=4)]
    if binding.offset == 2:
        if (binding.symbol, binding.define, binding.target_source) != (
                "_lot7p_music_fade_task", "MUSIC_FADE_TASK", "src/game/cancel_music_fade.asm"):
            raise ValueError("Fade predicate requires its canonical task-pointer anchor")
        slot = fade_task_target(blob, version, name)
        fields = edition.get("fields", row["fields"])
        if fields != [dict(symbol="MUSIC_FADE_TASK", target=2, width=2, delta=None, sites=[2])]:
            raise ValueError("Fade predicate LE field differs")
        if edition.get("values", {}).get("MUSIC_FADE_TASK") != slot:
            raise ValueError("Fade predicate differs from independent cancel-task anchor")
        if binding.define in defines and defines[binding.define] != slot:
            raise ValueError("Conflicting fade task definition")
        defines[binding.define] = slot
        return {2: (2, slot, 2)}, [dict(offset=2, symbol=binding.symbol,
            target_source=binding.target_source, target_object=2,
            target_offset=slot, record_width=2)]
    targets = [item for item in ENGINE_HELPER_LAYOUTS
               if item["source"] == Path(binding.target_source).stem]
    if len(targets) != 1:
        raise ValueError("Unknown or ambiguous C absolute target")
    target_row = targets[0]
    editions = [item for item in target_row["editions"]
                if (item["version"], item["name"]) == (version, name)]
    target_entry = REPLACEMENTS.get(binding.target_source)
    if (len(editions) != 1 or target_row["fields"] or target_row["size"] != 37 or
            not target_entry or target_entry.get("kind") != "data" or
            target_entry.get("le_object", 1) != 1 or target_entry["symbol"] != binding.symbol):
        raise ValueError("Absolute lookup must select the qualified code-object digit alphabet")
    if editions[0].get("size", target_row["size"]) != 37 or editions[0].get("fields"):
        raise ValueError("Unsupported absolute target edition layout")
    target = (mapping[0] + mapping[3] - 0x40c4 + target_row["offset"] +
              editions[0].get("offset_delta", 0))
    fields = edition.get("fields", row["fields"])
    expected_field = dict(symbol=binding.define, target=1, width=4,
                          delta=target-start, sites=[binding.offset])
    if fields != [expected_field]:
        raise ValueError("Absolute target differs from the complete declared LE field")
    if binding.define in defines and defines[binding.define] != target:
        raise ValueError("Conflicting C absolute target definition")
    defines[binding.define] = target
    expected = {binding.offset: (1, target, 4)}
    evidence = [dict(offset=binding.offset, symbol=binding.symbol,
                     target_source=binding.target_source, target_object=1,
                     target_offset=target, record_width=4)]
    return expected, evidence


FADE_TICK_FIELDS = [dict(symbol=symbol, target=2, width=width, delta=delta, sites=sites)
    for symbol,width,delta,sites in (
        ('FADE_STEP',4,4596,[8]), ('FADE_ACCUMULATOR',4,4652,[14,28]),
        ('FADE_TICKS_REMAINING',4,4644,[22,77]), ('FADE_TARGET',4,4592,[37]),
        ('MUSIC_FADE_TASK',2,None,[55]), ('FADE_LAST_VALUE',4,4648,[63,86]))]


def fade_tick_pointer_target(blob, version, name, *, return_state=False):
    """Resolve cancellation's pointer from the complete independent tick callback."""
    if blob is None or hashlib.sha256(blob).hexdigest() != TARGETS.get((version, name)):
        raise ValueError('Fade tick requires a pinned reference')
    rows = [r for r in ENGINE_HELPER_LAYOUTS if r['source'] == 'music_fade_tick']
    if len(rows) != 1 or rows[0]['size'] != 104:
        raise ValueError('Missing unique complete fade-tick anchor')
    row = rows[0]
    editions = [e for e in row['editions'] if (e['version'],e['name']) == (version,name)]
    if len(editions) != 1:
        raise ValueError('Missing unique fade-tick edition')
    edition = editions[0]
    if (edition.get('size',row['size']) != 104 or
            edition.get('fields',row['fields']) != FADE_TICK_FIELDS):
        raise ValueError('Fade-tick complete fields differ')
    slot = edition.get('values',{}).get('MUSIC_FADE_TASK')
    layout,pages,data_at = parse(blob)
    if type(slot) is not int or slot%4 or not 0 <= slot <= 0xffff or slot+4 > layout.data_size:
        raise ValueError('Fade-tick pointer outside aligned DATA')
    mapping = MAP_LOAD_LAYOUT[version,name]
    start = mapping[0]+mapping[3]-0x40c4+row['offset']+edition.get('offset_delta',0)
    if not 0 <= start <= min(layout.code_size,len(blob)-data_at)-104:
        raise ValueError('Fade-tick anchor outside CODE')
    code = bytearray(FADE_TICK_TEMPLATE);expected = {}
    for field in FADE_TICK_FIELDS:
        target = slot if field['delta'] is None else mapping[6]+field['delta']
        if target < 0 or target+4 > layout.data_size:
            raise ValueError('Fade-tick state field outside DATA')
        for site in field['sites']:
            code[site:site+4] = target.to_bytes(4,'little')
            expected[site] = (2,target,field['width'])
    for symbol,sites in (('SET_MUSIC_CONTROL',(42,91)),('REMOVE_TASK',(49,))):
        target = edition.get('calls',{}).get(symbol)
        if type(target) is not int:
            raise ValueError('Missing fade-tick callback call')
        for site in sites:
            code[site:site+4] = (target-site-4).to_bytes(4,'little',signed=True)
    if blob[data_at+start:data_at+start+104] != code:
        raise ValueError('Complete fade-tick anchor bytes differ')
    compare_fixups(pages,start,104,expected,'fade-tick anchor')
    require_expected_intersecting_fixups(pages,start,104,expected,unique=True)
    if layout.data_pages < 1 or not 1 <= layout.final_page_size <= 4096:
        raise ValueError('Invalid fade-tick DATA pages')
    stored = (layout.data_pages-1)*4096+layout.final_page_size
    base = data_at+layout.code_pages*4096
    if stored > layout.data_size or base+stored > len(blob):
        raise ValueError('Invalid fade-tick DATA extent')
    if slot < stored and (slot+4 > stored or blob[base+slot:base+slot+4] != bytes(4)):
        raise ValueError('Fade-tick task initial pointer differs')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+slot,4)
    if return_state:
        return {f['symbol']:(mapping[6]+f['delta'],f['width'])
                for f in FADE_TICK_FIELDS if f['delta'] is not None}
    return slot


def fade_task_target(blob, version, name):
    """Identify the pointer through both accesses in the complete cancel writer."""
    if blob is None or hashlib.sha256(blob).hexdigest() != TARGETS.get((version, name)):
        raise ValueError("Fade anchor requires a pinned reference")
    anchors = [r for r in ENGINE_HELPER_LAYOUTS if r["source"] == "cancel_music_fade"]
    if len(anchors) != 1 or anchors[0]["size"] != 30:
        raise ValueError("Missing unique complete fade-cancel anchor")
    row = anchors[0]
    editions = [e for e in row["editions"] if (e["version"], e["name"]) == (version, name)]
    if len(editions) != 1:
        raise ValueError("Missing unique fade-cancel edition")
    edition = editions[0]
    if edition.get("fields", row["fields"]) != [dict(symbol="MUSIC_FADE_TASK", target=2,
                                                       width=2, delta=None, sites=[4, 23])]:
        raise ValueError("Fade-cancel anchor fields differ")
    slot = edition.get("values", {}).get("MUSIC_FADE_TASK")
    layout, pages, data_at = parse(blob)
    if type(slot) is not int or slot % 4 or not 0 <= slot <= 0xffff or slot+4 > layout.data_size:
        raise ValueError("Fade task slot is not a complete aligned DATA pointer")
    mapping = MAP_LOAD_LAYOUT[version, name]
    start = mapping[0]+mapping[3]-0x40c4+row["offset"]+edition.get("offset_delta", 0)
    if start < 0 or start+30 > layout.code_size or data_at+start+30 > len(blob):
        raise ValueError("Fade-cancel anchor outside CODE")
    raw = bytearray.fromhex("53528b150000000085d2740f89d031dbe800000000891d000000005a5bc3")
    raw[4:8] = raw[23:27] = slot.to_bytes(4, "little")
    call = edition.get("calls", {}).get("REMOVE_TASK")
    if type(call) is not int:
        raise ValueError("Missing fade-cancel task-removal call")
    raw[17:21] = (call-21).to_bytes(4, "little", signed=True)
    if blob[data_at+start:data_at+start+30] != raw:
        raise ValueError("Complete fade-cancel anchor bytes differ")
    expected = {4: (2, slot, 2), 23: (2, slot, 2)}
    compare_fixups(pages, start, 30, expected, "fade-cancel anchor")
    require_expected_intersecting_fixups(pages, start, 30, expected, unique=True)
    stored = (layout.data_pages-1)*4096+layout.final_page_size
    if stored > layout.data_size or data_at+layout.code_pages*4096+stored > len(blob):
        raise ValueError("Invalid fade DATA extent")
    if slot < stored:
        address = data_at+layout.code_pages*4096+slot
        if slot+4 > stored or blob[address:address+4] != bytes(4):
            raise ValueError("Fade task initial pointer differs")
    require_no_intersecting_fixups(pages, layout.code_pages*4096+slot, 4)
    return slot


MIXED_ASSEMBLY_TARGETS = {
    "src/game/create_task.asm": "lot7p_create_task_",
    "src/game/activate_tasks.asm": "lot7p_activate_tasks_",
    "src/game/remove_task.asm": "lot7p_remove_task_",
    "src/game/shared_library_2e08d.asm": "lot7p_format_parse_flags_",
    "src/game/close_handle.asm": "lot7p_close_handle_",
    "src/game/shared_library_2dda3.asm": "lot7p_temp_name_seed_",
    "src/game/write_handle.asm": "lot7p_write_handle_",
    "src/game/shared_library_2e64e.asm": "lot7p_write_text_byte_",
    "src/game/copy_bytes.asm": "lot7p_copy_bytes_",
    "src/game/raw_write_handle.asm": "lot7p_raw_write_handle_",
    "src/game/seek_handle.asm": "lot7p_seek_handle_",
    "src/game/errno_address.asm": "lot7p_errno_address_",
    "src/game/read_console_input.asm": "lot7p_read_console_input_",
    "src/game/read_stream_handle.asm": "lot7p_read_stream_handle_",
    "src/game/is_terminal.asm": "lot7p_is_terminal_",
    "src/game/tell_handle.asm": "lot7p_tell_handle_",
    "src/game/open_shared_handle.asm": "lot7p_open_shared_handle_",
    "src/game/allocate_stream_buffer.asm": "lot7p_allocate_stream_buffer_",
    "src/game/shared_library_2ddae.asm": "lot7p_format_output_",
    "src/game/scan_formatted_input.asm": "lot7p_scan_formatted_input_",
}


def printf_stream_target(blob, manifest, version, name):
    """Resolve the packed stdout record from its tracked data-source placement."""
    if manifest.get("format") != 1:
        raise ValueError("Unsupported stream manifest format")
    images = [image for image in manifest["images"]
              if (image["version"], image["program"]) == (version, name)]
    if len(images) != 1 or images[0]["sha256"] != hashlib.sha256(blob).hexdigest():
        raise ValueError("Stream manifest identity differs from reference")
    placements = [piece for piece in images[0]["pieces"]
                  if manifest["assemblies"][piece["assembly"]]["source"] ==
                  "src/game/runtime_initialized_state.asm" and
                  piece["start"] <= 142 and 168 <= piece["start"]+piece["size"]]
    if len(placements) != 1:
        raise ValueError("Expected one complete stdout source placement")
    piece = placements[0]
    layout, pages, data_at = parse(blob)
    data_start = data_at+layout.code_pages*4096
    address = piece["offset"]+142-piece["start"]
    stored_end = data_start+(layout.data_pages-1)*4096+layout.final_page_size
    if (layout.data_pages < 1 or not 1 <= layout.final_page_size <= 4096 or
            address < data_start or address+26 > min(len(blob), data_start+layout.data_size, stored_end)):
        raise ValueError("Stdout record lies outside stored data object")
    expected = bytes.fromhex("0000000000000000000000000200000001000000000000000000")
    if blob[address:address+26] != expected:
        raise ValueError("Stdout record bytes differ from declared layout")
    require_no_intersecting_fixups(pages, address-data_at, 26)
    return address-data_start


def runtime_stream_global_targets(blob, manifest, version, name):
    """Resolve the stored mode word and BSS list head through independent data anchors."""
    identity = TARGETS.get((version, name))
    if blob is None or identity is None or hashlib.sha256(blob).hexdigest() != identity:
        raise ValueError("Stream global targets require a pinned reference")
    if manifest.get("format") != 1:
        raise ValueError("Unsupported stream-global manifest")
    images = [image for image in manifest["images"]
              if (image["version"], image["program"]) == (version, name)]
    if len(images) != 1 or images[0]["sha256"] != identity or images[0]["size"] != len(blob):
        raise ValueError("Stream-global manifest identity differs")
    placements = [piece for piece in images[0]["pieces"]
                  if manifest["assemblies"][piece["assembly"]]["source"] ==
                  "src/game/runtime_initialized_state.asm" and
                  piece["start"] <= 637 and 645 <= piece["start"]+piece["size"]]
    if len(placements) != 1:
        raise ValueError("Expected one complete stream-global anchor placement")
    piece = placements[0]
    layout, pages, data_at = parse(blob)
    if layout.data_pages < 1 or not 1 <= layout.final_page_size <= 4096:
        raise ValueError("Invalid stored DATA extent for stream globals")
    stored_size = (layout.data_pages-1)*4096+layout.final_page_size
    data_start = data_at+layout.code_pages*4096
    address = piece["offset"]+637-piece["start"]
    if (stored_size > layout.data_size or data_start+stored_size > len(blob) or
            address < data_start or address+8 > data_start+stored_size):
        raise ValueError("Stream-global anchors lie outside stored DATA")
    if blob[address:address+4] != bytes.fromhex("00010000"):
        raise ValueError("Default stream translation word differs")
    require_no_intersecting_fixups(pages, address-data_at, 4)
    head = int.from_bytes(blob[address+4:address+8], "little")
    expected = {0:(2, head, 4)}
    compare_fixups(pages, address+4-data_at, 4, expected, "stream-list anchor")
    require_expected_intersecting_fixups(pages, address+4-data_at, 4, expected, unique=True)
    if head < stored_size or head+4 > layout.data_size:
        raise ValueError("Stream-list slot is not a complete BSS word")
    require_no_intersecting_fixups(pages, layout.code_pages*4096+head, 4)
    mode = address-data_start
    if mode > 0xffff:
        raise ValueError("Mode-word target exceeds its qualified 16-bit record width")
    return {"DEFAULT_STREAM_TRANSLATION":(mode, 2), "STREAM_LIST":(head, 4)}


def runtime_standard_stream_targets(blob, manifest, version, name):
    """Resolve both ends of the twenty-slot array from its complete stored layout."""
    globals_ = runtime_stream_global_targets(blob, manifest, version, name)
    image = next(image for image in manifest["images"]
                 if (image["version"], image["program"]) == (version, name))
    pieces = [piece for piece in image["pieces"]
              if manifest["assemblies"][piece["assembly"]]["source"] ==
              "src/game/runtime_initialized_state.asm" and
              piece["start"] <= 116 and 637 <= piece["start"]+piece["size"]]
    if len(pieces) != 1:
        raise ValueError("Expected one complete standard-stream array placement")
    layout, pages, data_at = parse(blob)
    data_start = data_at+layout.code_pages*4096
    stored_size = (layout.data_pages-1)*4096+layout.final_page_size
    piece = pieces[0]
    address = piece["offset"]+116-piece["start"]
    if address < data_start or address+521 > min(len(blob), data_start+stored_size,
                                                data_start+layout.data_size):
        raise ValueError("Standard-stream array lies outside stored DATA")
    records = b"".join(b"".join(value.to_bytes(4, "little") for value in
                       (0, 0, 0, flags, handle, 0))+bytes(2)
                       for handle, flags in enumerate((1, 2, 2, 3, 2)))+bytes(390)
    if blob[address:address+521] != records+b"a":
        raise ValueError("Standard-stream array or its end marker differs")
    require_no_intersecting_fixups(pages, address-data_at, 521)
    begin, end = address-data_start, address-data_start+520
    if end+1 != globals_["DEFAULT_STREAM_TRANSLATION"][0] or end > 0xffff:
        raise ValueError("Standard-stream bounds disagree with their mode-word anchor or record width")
    return {"STANDARD_STREAMS":(begin, 2), "STANDARD_STREAMS_END":(end, 2)}


def runtime_handle_targets(blob, manifest, version, name):
    """Resolve the mutable count/pointer from the complete stored initial table."""
    identity = TARGETS.get((version, name))
    if blob is None or identity is None or hashlib.sha256(blob).hexdigest() != identity:
        raise ValueError("Handle targets require a pinned reference")
    images = [image for image in manifest["images"]
              if (image["version"], image["program"]) == (version, name)]
    if (manifest.get("format") != 1 or len(images) != 1 or
            images[0]["sha256"] != identity or images[0]["size"] != len(blob)):
        raise ValueError("Handle manifest identity differs")
    pieces = [piece for piece in images[0]["pieces"]
              if manifest["assemblies"][piece["assembly"]]["source"] ==
              "src/game/runtime_file_and_opl_data.asm" and
              piece["start"] <= 28 and 116 <= piece["start"]+piece["size"]]
    if len(pieces) != 1:
        raise ValueError("Expected one complete initialized handle-table placement")
    layout, pages, data_at = parse(blob)
    if layout.data_pages < 1 or not 1 <= layout.final_page_size <= 4096:
        raise ValueError("Invalid stored handle DATA extent")
    data_start = data_at+layout.code_pages*4096
    stored_size = (layout.data_pages-1)*4096+layout.final_page_size
    piece = pieces[0]
    address = piece["offset"]+28-piece["start"]
    if (stored_size > layout.data_size or data_start+stored_size > len(blob) or
            address < data_start or address+88 > data_start+stored_size):
        raise ValueError("Initial handle-table fields lie outside stored DATA")
    initial = b"".join(value.to_bytes(4, "little") for value in (20, 1, 2, 2, 3, 2))+bytes(60)
    if blob[address:address+84] != initial:
        raise ValueError("Initial handle count/table differs")
    require_no_intersecting_fixups(pages, address-data_at, 84)
    count, table, pointer = address-data_start, address+4-data_start, address+84-data_start
    if count % 4 or pointer > 0xffff:
        raise ValueError("Handle fields must be aligned and fit 16-bit target records")
    if int.from_bytes(blob[address+84:address+88], "little") != table:
        raise ValueError("Initial handle pointer does not address its declared table")
    expected = {0:(2, table, 2)}
    compare_fixups(pages, address+84-data_at, 4, expected, "handle-table pointer")
    require_expected_intersecting_fixups(pages, address+84-data_at, 4, expected, unique=True)
    return {"HANDLE_TABLE_COUNT":(count, 2), "HANDLE_FLAGS_POINTER":(pointer, 2)}


DOS_ERROR_ANCHORS = {
    "DOS_ERROR_VALUE":("_lot7p_dos_error_value", "src/game/dos_error_address.asm"),
    "DOS_MAJOR_VERSION":("_lot7p_dos_major_version", "src/game/sound_driver_data.asm"),
    "DOS_ERROR_TABLE":("_lot7p_dos_error_table", "src/game/runtime_file_and_opl_data.asm"),
}


def runtime_dos_error_targets(blob, manifest, version, name):
    """Resolve version/table DATA and the BSS slot through independent writers/readers."""
    handles = runtime_handle_targets(blob, manifest, version, name)
    image = next(image for image in manifest["images"]
                 if (image["version"], image["program"]) == (version, name))
    layout, pages, data_at = parse(blob)
    data_start = data_at+layout.code_pages*4096
    stored_size = (layout.data_pages-1)*4096+layout.final_page_size

    def locate(source, start, end, code=False):
        pieces = [piece for piece in image["pieces"]
                  if manifest["assemblies"][piece["assembly"]]["source"] == source and
                  piece["start"] <= start and end <= piece["start"]+piece["size"]]
        if len(pieces) != 1:
            raise ValueError("Missing or duplicate complete DOS-error anchor placement")
        piece = pieces[0]
        address = piece["offset"]+start-piece["start"]
        lower = data_at if code else data_start
        upper = (min(len(blob), data_at+layout.code_size, data_start) if code else
                 min(len(blob), data_start+stored_size, data_start+layout.data_size))
        if address < lower or address+end-start > upper:
            raise ValueError("DOS-error anchor outside its stored object")
        return address

    table = locate("src/game/runtime_file_and_opl_data.asm", 4, 24)
    if blob[table:table+20] != bytes.fromhex("000901010b06040505050203ffff0708060801ff"):
        raise ValueError("DOS error-to-errno table differs")
    require_no_intersecting_fixups(pages, table-data_at, 20)
    table_target = table-data_start
    if table_target+24 != handles["HANDLE_TABLE_COUNT"][0]:
        raise ValueError("DOS error table disagrees with independent handle-state anchor")
    major = locate("src/game/sound_driver_data.asm", 2042, 2044)
    if blob[major:major+2] != bytes(2):
        raise ValueError("Initial DOS version bytes differ")
    require_no_intersecting_fixups(pages, major-data_at, 2)
    major_target = major-data_start
    if max(major_target+1, table_target) > 0xffff:
        raise ValueError("DOS DATA targets exceed their 16-bit record width")
    writer = locate("src/game/runtime_entry.asm", 150, 174, code=True)
    expected_writer = (bytes.fromhex("bb524148502bc0b430cd21a2")+
                       major_target.to_bytes(4, "little")+bytes.fromhex("8825")+
                       (major_target+1).to_bytes(4, "little")+bytes.fromhex("8bc8"))
    if blob[writer:writer+24] != expected_writer:
        raise ValueError("DOS version writer does not address its declared bytes")
    expected = {12:(2, major_target, 2), 18:(2, major_target+1, 2)}
    compare_fixups(pages, writer-data_at, 24, expected, "DOS version writer")
    require_expected_intersecting_fixups(pages, writer-data_at, 24, expected, unique=True)
    getter = locate("src/game/dos_error_address.asm", 0, 6, code=True)
    raw = blob[getter:getter+6]
    if raw[0] != 0xb8 or raw[5] != 0xc3:
        raise ValueError("DOS-error address getter differs")
    slot = int.from_bytes(raw[1:5], "little")
    if slot % 4 or slot < stored_size or slot+4 > layout.data_size:
        raise ValueError("DOS-error slot is not an aligned complete BSS dword")
    expected = {1:(2, slot, 4)}
    compare_fixups(pages, getter-data_at, 6, expected, "DOS-error getter")
    require_expected_intersecting_fixups(pages, getter-data_at, 6, expected, unique=True)
    require_no_intersecting_fixups(pages, layout.code_pages*4096+slot, 4)
    return {"DOS_ERROR_VALUE":(slot, 4), "DOS_MAJOR_VERSION":(major_target, 2),
            "DOS_ERROR_TABLE":(table_target, 2)}


COPY_BYTES_SIZE = 37
COPY_BYTES_SHA256 = "ec802c5948e3fadafa0f5604100444f53e64602c9f993c3b04336813b3f249f7"


def copy_bytes_target(blob, version, name):
    """Resolve the assembly copy leaf from the independent communications layout."""
    if blob is None:
        raise ValueError("Copy target qualification requires the pinned reference bytes")
    mapping = MAP_LOAD_LAYOUT[version, name]
    target = mapping[0]+mapping[3]+0x4bf1+COMMUNICATIONS_COPY_OFFSETS[version, name]
    layout, pages, data_at = parse(blob)
    if (target < 0 or target+COPY_BYTES_SIZE >
            min(layout.code_size, layout.code_pages*4096, len(blob)-data_at)):
        raise ValueError("Copy target lies outside the stored CODE object")
    code = blob[data_at+target:data_at+target+COPY_BYTES_SIZE]
    if hashlib.sha256(code).hexdigest() != COPY_BYTES_SHA256:
        raise ValueError("Copy target bytes differ from the qualified assembly leaf")
    require_no_intersecting_fixups(pages, target, COPY_BYTES_SIZE)
    return target


def runtime_character_class_target(blob, manifest, version, name):
    """Tie the complete stored ctype table to two independent decimal-reader uses."""
    identity = TARGETS.get((version, name))
    if blob is None or identity is None or hashlib.sha256(blob).hexdigest() != identity:
        raise ValueError("Character table requires a pinned reference")
    images = [image for image in manifest.get("images", [])
              if (image["version"], image["program"]) == (version, name)]
    if (manifest.get("format") != 1 or len(images) != 1 or
            images[0]["sha256"] != identity or images[0]["size"] != len(blob)):
        raise ValueError("Character-table manifest identity differs")
    placements = [piece for piece in images[0]["pieces"]
                  if manifest["assemblies"][piece["assembly"]]["source"] == "src/game/shared_data.asm"
                  and piece["start"] <= 3728 and 3985 <= piece["start"]+piece["size"]]
    if len(placements) != 1:
        raise ValueError("Expected one complete character-table source placement")
    layout, pages, data_at = parse(blob)
    if layout.data_pages < 1 or not 1 <= layout.final_page_size <= 4096:
        raise ValueError("Invalid stored character-table DATA extent")
    stored_size = (layout.data_pages-1)*4096+layout.final_page_size
    data_start = data_at+layout.code_pages*4096
    piece = placements[0]
    address = piece["offset"]+3728-piece["start"]
    target = address-data_start
    if (stored_size > layout.data_size or data_start+stored_size > len(blob) or
            not 0 <= target <= 0xffff or address+257 > data_start+stored_size):
        raise ValueError("Character table lies outside stored DATA or its record width")
    if hashlib.sha256(blob[address:address+257]).hexdigest() != "b82b50ac02333075690f9a8b85e8b817da47b71ca2b8dfb427e253dc9dc18523":
        raise ValueError("Complete character table differs")
    require_no_intersecting_fixups(pages, address-data_at, 257)
    readers = [row for row in ENGINE_HELPER_LAYOUTS if row["source"] == "ascii_to_integer"]
    if len(readers) != 1 or readers[0]["size"] != 81:
        raise ValueError("Expected complete independent decimal-reader anchor")
    row = readers[0]
    editions = [e for e in row["editions"] if (e["version"], e["name"]) == (version, name)]
    if len(editions) != 1:
        raise ValueError("Expected one decimal-reader edition")
    mapping = MAP_LOAD_LAYOUT[version, name]
    start = mapping[0]+mapping[3]-0x40c4+row["offset"]+editions[0].get("offset_delta", 0)
    if not 0 <= start <= min(layout.code_size, layout.code_pages*4096, len(blob)-data_at)-81:
        raise ValueError("Decimal reader lies outside stored CODE")
    code = bytearray(blob[data_at+start:data_at+start+81])
    for site in (12, 46):
        if int.from_bytes(code[site:site+4], "little") != target:
            raise ValueError("Decimal reader selects a different character table")
        code[site:site+4] = bytes(4)
    if hashlib.sha256(code).hexdigest() != "5b51c1454152441b4b3075c80b7178da5617075fdaebbbb84f7e36d856f15c5b":
        raise ValueError("Complete decimal-reader anchor differs")
    expected = {12:(2, target, 2), 46:(2, target, 2)}
    compare_fixups(pages, start, 81, expected, "character-table reader")
    require_expected_intersecting_fixups(pages, start, 81, expected, unique=True)
    return target


FADE_STATE_SYMBOLS = {
    'FADE_STEP':('_lot7p_fade_step',4596),
    'FADE_ACCUMULATOR':('_lot7p_fade_accumulator',4652),
    'FADE_TICKS_REMAINING':('_lot7p_fade_ticks',4644),
    'FADE_TARGET':('_lot7p_fade_target',4592),
    'FADE_LAST_VALUE':('_lot7p_fade_last',4648),
}


def music_backend_control_target(blob, version, name, *, return_device=False):
    """Tie the internal backend entry to the complete public wrapper's tail branch."""
    if blob is None or hashlib.sha256(blob).hexdigest()!=TARGETS.get((version,name)):
        raise ValueError('Music backend requires a pinned reference')
    def entry(source,size):
        rows=[r for r in ENGINE_HELPER_LAYOUTS if r['source']==source]
        if len(rows)!=1 or rows[0]['size']!=size:
            raise ValueError('Missing canonical music backend anchor')
        row=rows[0];editions=[e for e in row['editions'] if (e['version'],e['name'])==(version,name)]
        if len(editions)!=1:
            raise ValueError('Missing unique music backend edition')
        return row,editions[0]
    wrapper,edition=entry('set_music_control',32)
    container,backend_edition=entry('audio_backend_dispatch_2b608',2365)
    fields=[dict(symbol='MUSIC_DEVICE',target=2,width=2,delta=None,sites=[20])]
    if edition.get('size',32)!=32 or edition.get('fields',wrapper['fields'])!=fields:
        raise ValueError('Music wrapper fields differ')
    layout,pages,data_at=parse(blob);mapping=MAP_LOAD_LAYOUT[version,name]
    base=mapping[0]+mapping[3]-0x40c4
    start=base+wrapper['offset']+edition.get('offset_delta',0)
    target=base+container['offset']+backend_edition.get('offset_delta',0)+0x488
    if not 0<=start<=min(layout.code_size,len(blob)-data_at)-32 or not 0<=target<=layout.code_size-3:
        raise ValueError('Music backend anchor outside CODE')
    device=edition.get('values',{}).get('MUSIC_DEVICE')
    if type(device) is not int or device%4 or not 0<=device<=0xffff or device+4>layout.data_size:
        raise ValueError('Music wrapper device outside aligned DATA')
    if edition.get('calls',{}).get('FUNCTION_2BA90')!=target-start:
        raise ValueError('Music wrapper does not name the backend interior entry')
    code=bytearray.fromhex('85c07d0231c03dff0000007c05b8ff000000833d00000000ff0f8500000000c3')
    code[20:24]=device.to_bytes(4,'little');code[27:31]=(target-start-31).to_bytes(4,'little',signed=True)
    if blob[data_at+start:data_at+start+32]!=code or blob[data_at+target:data_at+target+3]!=bytes.fromhex('535152'):
        raise ValueError('Complete music wrapper or backend entry differs')
    expected={20:(2,device,2)}
    compare_fixups(pages,start,32,expected,'music backend wrapper')
    require_expected_intersecting_fixups(pages,start,32,expected,unique=True)
    return device if return_device else target
def music_query_or_error_target(blob, version, name, *, error=False, return_device=False, return_backend=False):
    """Validate a complete independent wrapper and its canonical backend entry."""
    if blob is None or hashlib.sha256(blob).hexdigest()!=TARGETS.get((version,name)):
        raise ValueError('Music query/error requires a pinned reference')
    def entry(source,size):
        rows=[r for r in ENGINE_HELPER_LAYOUTS if r['source']==source]
        if len(rows)!=1 or rows[0]['size']!=size:
            raise ValueError('Missing complete music query/error anchor')
        row=rows[0];editions=[e for e in row['editions'] if (e['version'],e['name'])==(version,name)]
        if len(editions)!=1 or editions[0].get('size',size)!=size:
            raise ValueError('Missing unique music query/error edition')
        return row,editions[0]
    size=20 if error else 16
    row,edition=entry('reset_music_error' if error else 'get_music_control',size)
    container,backend=entry('audio_backend_dispatch_2b608',2365)
    field='MUSIC_ERROR' if error else 'MUSIC_DEVICE';site=12 if error else 2
    fields=[dict(symbol=field,target=2,width=2,delta=None,sites=[site])]
    if edition.get('fields',row['fields'])!=fields:
        raise ValueError('Music query/error fields differ')
    layout,pages,data_at=parse(blob);mapping=MAP_LOAD_LAYOUT[version,name]
    base=mapping[0]+mapping[3]-0x40c4
    start=base+row['offset']+edition.get('offset_delta',0)
    target=base+container['offset']+backend.get('offset_delta',0)+(0x558 if error else 0x4e4)
    if not 0<=start<=min(layout.code_size,len(blob)-data_at)-size or not 0<=target<=min(layout.code_size,len(blob)-data_at)-2:
        raise ValueError('Music query/error anchor outside CODE')
    slot=edition.get('values',{}).get(field)
    if type(slot) is not int or slot%4 or not 0<=slot<=0xffff or slot+4>layout.data_size:
        raise ValueError('Music query/error field outside aligned DATA')
    call='FUNCTION_2BB60' if error else 'FUNCTION_2BAEC'
    if edition.get('calls',{}).get(call)!=target-start:
        raise ValueError('Music query/error does not name the backend interior')
    code=bytearray.fromhex('52e80000000031d231c08915000000005ac38bc0' if error else
                           '833d00000000ff0f850000000031c0c3')
    operand=2 if error else 9
    code[site:site+4]=slot.to_bytes(4,'little')
    code[operand:operand+4]=(target-start-operand-4).to_bytes(4,'little',signed=True)
    prefix=bytes.fromhex('5357' if error else '5352')
    if blob[data_at+start:data_at+start+size]!=code or blob[data_at+target:data_at+target+2]!=prefix:
        raise ValueError('Complete music query/error bytes differ')
    expected={site:(2,slot,2)}
    compare_fixups(pages,start,size,expected,'music query/error anchor')
    require_expected_intersecting_fixups(pages,start,size,expected,unique=True)
    return target if return_backend else (slot if error or return_device else target)


START_FADE_FIELDS = [dict(symbol=s,target=t,width=w,delta=d,sites=sites)
    for s,t,w,d,sites in (
        ('MUSIC_FADE_TASK',2,2,None,[9,30,162]),('MUSIC_DEVICE',2,2,None,[58]),
        ('FADE_TICKS_REMAINING',2,4,4644,[97]),('FADE_LAST_VALUE',2,4,4648,[115]),
        ('FADE_TARGET',2,4,4592,[121]),('FADE_ACCUMULATOR',2,4,4652,[132]),
        ('FADE_STEP',2,4,4596,[147]),('MUSIC_FADE_CALLBACK',1,4,-104,[152]),
        ('MUSIC_ERROR',2,2,None,[172]))]


def fade_state_targets(blob, version, name, *, return_error=False):
    """Resolve callback state through the entire independent 200-byte producer."""
    if blob is None or hashlib.sha256(blob).hexdigest() != TARGETS.get((version,name)):
        raise ValueError('Fade state requires a pinned reference')
    rows = [r for r in ENGINE_HELPER_LAYOUTS if r['source']=='start_music_fade']
    if len(rows)!=1 or rows[0]['size']!=200:
        raise ValueError('Missing complete fade producer')
    row=rows[0];editions=[e for e in row['editions'] if (e['version'],e['name'])==(version,name)]
    if len(editions)!=1:
        raise ValueError('Missing unique fade producer edition')
    edition=editions[0]
    if edition.get('size',200)!=200 or edition.get('fields',row['fields'])!=START_FADE_FIELDS:
        raise ValueError('Fade producer fields differ')
    layout,pages,data_at=parse(blob);mapping=MAP_LOAD_LAYOUT[version,name]
    start=mapping[0]+mapping[3]-0x40c4+row['offset']+edition.get('offset_delta',0)
    if not 0<=start<=min(layout.code_size,len(blob)-data_at)-200:
        raise ValueError('Fade producer outside CODE')
    code=bytearray(blob[data_at+start:data_at+start+200]);expected={};targets={}
    for f in START_FADE_FIELDS:
        target=(edition.get('values',{}).get(f['symbol']) if f['delta'] is None else
                (start if f['target']==1 else mapping[6])+f['delta'])
        bound=layout.code_size if f['target']==1 else layout.data_size
        if type(target) is not int or target<0 or target+4>bound or (f['width']==2 and target>0xffff):
            raise ValueError('Fade producer target outside its object')
        targets[f['symbol']]=(target,f['width'])
        for site in f['sites']:
            if int.from_bytes(code[site:site+4],'little')!=target:
                raise ValueError('Fade producer operand selects a different target')
            code[site:site+4]=bytes(4);expected[site]=(f['target'],target,f['width'])
    for symbol,site in (('REMOVE_TASK',24),('GET_MUSIC_CONTROL',74),('CREATE_TASK',157),('ACTIVATE_TASKS',188)):
        target=edition.get('calls',{}).get(symbol)
        if type(target) is not int or int.from_bytes(code[site:site+4],'little',signed=True)!=target-site-4:
            raise ValueError('Fade producer call differs')
        code[site:site+4]=bytes(4)
    if hashlib.sha256(code).hexdigest()!='1029e5b366283c0ad199f2a539a6897326d9bda1b40bcdf74d84aac50f27af77':
        raise ValueError('Complete fade producer opcode template differs')
    compare_fixups(pages,start,200,expected,'fade producer')
    require_expected_intersecting_fixups(pages,start,200,expected,unique=True)
    if targets['MUSIC_FADE_TASK'][0]!=fade_task_target(blob,version,name):
        raise ValueError('Fade producer pointer differs from cancel writer')
    return targets['MUSIC_ERROR'][0] if return_error else {key:targets[key] for key in FADE_STATE_SYMBOLS}


MUSIC_TAIL_ROLES = {
    'music_operation_00':('FUNCTION_2BB18','lot7p_backend_music_operation_00_',0x510,
        'a300000000c38bc0',{1:'STATE_1FF4'}),
    'music_operation_01':('FUNCTION_2BB50','lot7p_backend_music_operation_01_',0x548,
        'a100000000c38bc0',{1:'STATE_1FEC'}),
    'music_operation_02':('FUNCTION_2BB20','lot7p_backend_music_operation_02_',0x518,
        '833d0000000000740ac7050000000001000000c3',{2:'STATE_1FF0',11:'STATE_1FEC'}),
    'music_operation_03':('FUNCTION_2BB34','lot7p_backend_music_operation_03_',0x52c,
        '53833d0000000000740d31db891d00000000e8000000005bc38d4000',{3:'STATE_1FF0',14:'STATE_1FEC'}),
}


def music_tail_target(blob, version, name, source):
    """Cross-check the entire public tail and the complete selected backend routine."""
    if blob is None or hashlib.sha256(blob).hexdigest()!=TARGETS.get((version,name)) or source not in MUSIC_TAIL_ROLES:
        raise ValueError('Music tail requires a pinned reference and canonical role')
    define,_,offset,template,globals_=MUSIC_TAIL_ROLES[source]
    def entry(source,size):
        rows=[r for r in ENGINE_HELPER_LAYOUTS if r['source']==source]
        if len(rows)!=1 or rows[0]['size']!=size:
            raise ValueError('Missing complete music tail/backend layout')
        row=rows[0];editions=[e for e in row['editions'] if (e['version'],e['name'])==(version,name)]
        if len(editions)!=1 or editions[0].get('size',size)!=size:
            raise ValueError('Missing unique music tail/backend edition')
        return row,editions[0]
    public,public_e=entry(source,8)
    container,edition=entry('audio_backend_dispatch_2b608',2365)
    if public_e.get('fields',public['fields']):
        raise ValueError('Music tail must have no LE relocations')
    mapping=MAP_LOAD_LAYOUT[version,name];base=mapping[0]+mapping[3]-0x40c4
    start=base+public['offset']+public_e.get('offset_delta',0)
    container_start=base+container['offset']+edition.get('offset_delta',0)
    target=container_start+offset;code=bytearray.fromhex(template)
    layout,pages,data_at=parse(blob);bound=min(layout.code_size,len(blob)-data_at)
    if not 0<=start<=bound-8 or not 0<=target<=bound-len(code):
        raise ValueError('Music tail/backend outside CODE')
    if public_e.get('calls',{}).get(define)!=target-start:
        raise ValueError('Music tail does not identify its canonical backend interior')
    selected=[(site-offset,(f['symbol'],f['target'],f['width'],f['delta']))
        for f in edition.get('fields',container['fields']) for site in f['sites'] if offset<=site<offset+len(code)]
    fields=dict(selected)
    if len(fields)!=len(selected) or fields!={site:(symbol,2,2,None) for site,symbol in globals_.items()}:
        raise ValueError('Selected backend fields differ')
    expected={}
    for site,symbol in globals_.items():
        slot=edition.get('values',{}).get(symbol)
        if type(slot) is not int or slot%4 or not 0<=slot<=0xffff or slot+4>layout.data_size:
            raise ValueError('Music tail backend state outside aligned DATA')
        code[site:site+4]=slot.to_bytes(4,'little');expected[site]=(2,slot,2)
    if source=='music_operation_03':
        code[19:23]=(0x328-offset-23).to_bytes(4,'little',signed=True)
    public_code=b'\xe9'+(target-start-5).to_bytes(4,'little',signed=True)+bytes.fromhex('8d4000')
    if blob[data_at+start:data_at+start+8]!=public_code or blob[data_at+target:data_at+target+len(code)]!=code:
        raise ValueError('Complete music tail or selected backend bytes differ')
    compare_fixups(pages,start,8,{},'music tail')
    require_expected_intersecting_fixups(pages,start,8,{},unique=True)
    compare_fixups(pages,target,len(code),expected,'music tail backend')
    require_expected_intersecting_fixups(pages,target,len(code),expected,unique=True)
    return target


RUNTIME_ERROR_TEXT_OFFSETS=(3080,3088,3114,3136,3154,3170,3188,3206,3218,3236,3253,3273,3293,3317,3336,3353)
RUNTIME_ERROR_TEXT_SYMBOLS={
    'UNKNOWN_MUSIC_DEVICE_NAME':('_lot7p_unknown_runtime_error','src/game/shared_data.asm',10),
    'MUSIC_DEVICE_NAMES':('_lot7p_runtime_error_messages','src/game/runtime_file_and_opl_data.asm',18),
}


def runtime_error_text_targets(blob, manifest, version, name):
    """Resolve the complete sixteen-pointer errno table and shared text independently."""
    identity=TARGETS.get((version,name))
    if blob is None or identity is None or hashlib.sha256(blob).hexdigest()!=identity:
        raise ValueError('Runtime error text requires a pinned reference')
    images=[i for i in manifest.get('images',[]) if (i['version'],i['program'])==(version,name)]
    if manifest.get('format')!=1 or len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('Runtime error text manifest identity differs')
    layout,pages,data_at=parse(blob)
    if layout.data_pages<1 or not 1<=layout.final_page_size<=4096:
        raise ValueError('Invalid runtime error text DATA pages')
    data_start=data_at+layout.code_pages*4096
    stored=(layout.data_pages-1)*4096+layout.final_page_size
    if stored>layout.data_size or data_start+stored>len(blob):
        raise ValueError('Invalid runtime error text DATA extent')
    def locate(source,size):
        pieces=[p for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(pieces)!=1:
            raise ValueError('Missing unique full runtime error data placement')
        piece=pieces[0];entry=manifest['assemblies'][piece['assembly']]
        if piece['start']!=0 or piece['size']!=size or entry['size']!=size:
            raise ValueError('Runtime error data parent must be complete and unsliced')
        at=piece['offset']
        if at<data_start or at+size>min(len(blob),data_start+stored,data_start+layout.data_size):
            raise ValueError('Runtime error data outside stored DATA')
        return at
    shared=locate('src/game/shared_data.asm',4008)
    if hashlib.sha256(blob[shared:shared+4008]).hexdigest()!='de5cfd3efdf92e3ac9a74627b88c5b090c8ba086790c8fbce777f3d377d3d9bc':
        raise ValueError('Complete runtime shared text differs')
    require_no_intersecting_fixups(pages,shared-data_at,4008)
    parent=locate('src/game/runtime_file_and_opl_data.asm',2372)
    start=parent+2304;table=start+4
    if table-data_start<0 or (table-data_start)%4 or table+64>parent+2372 or table+64-data_start>0xffff:
        raise ValueError('Runtime error pointer table outside its aligned target extent')
    targets=[shared-data_start+offset for offset in RUNTIME_ERROR_TEXT_OFFSETS]
    if blob[start:table+64]!=(15).to_bytes(4,'little')+b''.join(t.to_bytes(4,'little') for t in targets):
        raise ValueError('Complete runtime error limit/table differs')
    expected={4+4*i:(2,t,2) for i,t in enumerate(targets)}
    compare_fixups(pages,start-data_at,68,expected,'runtime error pointer table')
    require_expected_intersecting_fixups(pages,start-data_at,68,expected,unique=True)
    unknown=shared-data_start+3383
    if max(unknown,table-data_start)>0xffff or blob[data_start+unknown:data_start+unknown+14]!=b'unknown error\0':
        raise ValueError('Runtime error fallback differs')
    return {'UNKNOWN_MUSIC_DEVICE_NAME':unknown,'MUSIC_DEVICE_NAMES':table-data_start}


RUNTIME_VECTOR_SERVICE_TEMPLATE=bytes.fromhex('5289da803d00000000027217803d0000000008770e1e8ed988c1b004b425cd211feb081e8ed9b425cd211f5ac3')


def runtime_vector_service_target(blob, version, name):
    """Validate the complete runtime vector service at entry+0x283 and both mode uses."""
    identity=TARGETS.get((version,name))
    if blob is None or identity is None or hashlib.sha256(blob).hexdigest()!=identity or (version,name) not in RUNTIME_GLOBALS:
        raise ValueError('Runtime vector service requires a pinned reference and globals')
    layout,pages,data_at=parse(blob);target=layout.entry+0x283
    if not 0<=target<=min(layout.code_size,len(blob)-data_at)-45:
        raise ValueError('Runtime vector service outside CODE')
    mode=RUNTIME_GLOBALS[version,name][0]+34
    if type(mode) is not int or not 0<=mode<=0xffff or mode>=layout.data_size:
        raise ValueError('Runtime vector mode outside its DATA target width')
    if layout.data_pages<1 or not 1<=layout.final_page_size<=4096:
        raise ValueError('Invalid runtime vector DATA pages')
    stored=(layout.data_pages-1)*4096+layout.final_page_size
    if stored>layout.data_size or data_at+layout.code_pages*4096+stored>len(blob) or mode>=stored:
        raise ValueError('Runtime vector mode outside stored DATA')
    code=bytearray(RUNTIME_VECTOR_SERVICE_TEMPLATE)
    for site in (5,14):code[site:site+4]=mode.to_bytes(4,'little')
    if blob[data_at+target:data_at+target+45]!=code:
        raise ValueError('Complete runtime vector service differs')
    expected={site:(2,mode,2) for site in (5,14)}
    compare_fixups(pages,target,45,expected,'runtime vector service')
    require_expected_intersecting_fixups(pages,target,45,expected,unique=True)
    return target


NOTE_INITIALIZER_FIELDS=[{'symbol': 'MUSIC_RUNTIME_ACTIVE', 'target': 2, 'width': 2, 'delta': None, 'sites': [12]}, {'symbol': 'MUSIC_RUNTIME_FLAG', 'target': 2, 'width': 2, 'delta': None, 'sites': [18]}, {'symbol': 'MUSIC_CHANNELS', 'target': 2, 'width': 4, 'delta': None, 'sites': [23]}, {'symbol': 'STATE_F5B3C', 'target': 2, 'width': 4, 'delta': None, 'sites': [69]}, {'symbol': 'STATE_F5D7C', 'target': 2, 'width': 4, 'delta': None, 'sites': [151]}, {'symbol': 'STATE_F5D80', 'target': 2, 'width': 4, 'delta': None, 'sites': [158]}, {'symbol': 'CODE_33424', 'target': 1, 'width': 4, 'delta': 7508, 'sites': [173]}, {'symbol': 'CODE_3338C', 'target': 1, 'width': 4, 'delta': 7356, 'sites': [187]}]


def music_note_record_base(blob, version, name):
    """Resolve the 32 packed records through the complete independent initializer."""
    if blob is None or hashlib.sha256(blob).hexdigest()!=TARGETS.get((version,name)):
        raise ValueError('Note records require a pinned reference')
    rows=[r for r in ENGINE_HELPER_LAYOUTS if r['source']=='music_operation_316d0']
    if len(rows)!=1 or rows[0]['size']!=216:
        raise ValueError('Missing complete note-record initializer')
    row=rows[0];editions=[e for e in row['editions'] if (e['version'],e['name'])==(version,name)]
    if len(editions)!=1 or editions[0].get('size',216)!=216:
        raise ValueError('Missing unique note initializer edition')
    edition=editions[0]
    if edition.get('fields',row['fields'])!=NOTE_INITIALIZER_FIELDS:
        raise ValueError('Note initializer field layout differs')
    layout,pages,data_at=parse(blob);mapping=MAP_LOAD_LAYOUT[version,name]
    start=mapping[0]+mapping[3]-0x40c4+row['offset']+edition.get('offset_delta',0)
    if not 0<=start<=min(layout.code_size,len(blob)-data_at)-216:
        raise ValueError('Note initializer outside CODE')
    code=bytearray(blob[data_at+start:data_at+start+216]);expected={};targets={}
    for f in NOTE_INITIALIZER_FIELDS:
        target=(edition.get('values',{}).get(f['symbol']) if f['delta'] is None else
                (start if f['target']==1 else mapping[6])+f['delta'])
        bound=layout.code_size if f['target']==1 else layout.data_size
        if type(target) is not int or target<0 or target+4>bound or (f['width']==2 and target>0xffff):
            raise ValueError('Note initializer target outside its object/width')
        targets[f['symbol']]=target
        for site in f['sites']:
            if int.from_bytes(code[site:site+4],'little')!=target:
                raise ValueError('Note initializer operand differs')
            code[site:site+4]=bytes(4);expected[site]=(f['target'],target,f['width'])
    for symbol,site in (('FUNCTION_23A30',168),('FUNCTION_3564C',178),('FUNCTION_35614',192)):
        target=edition.get('calls',{}).get(symbol)
        if (type(target) is not int or not 0<=start+target<layout.code_size
                or int.from_bytes(code[site:site+4],'little',signed=True)!=target-site-4):
            raise ValueError('Note initializer call differs')
        code[site:site+4]=bytes(4)
    if hashlib.sha256(code).hexdigest()!='3785c1b20963e81095c766826220a88751c7d30e9dafe2921df37debf595d157':
        raise ValueError('Complete note initializer opcode template differs')
    compare_fixups(pages,start,216,expected,'note initializer')
    require_expected_intersecting_fixups(pages,start,216,expected,unique=True)
    base=targets['STATE_F5B3C']
    if layout.data_pages<1 or not 1<=layout.final_page_size<=4096:
        raise ValueError('Invalid note-record DATA pages')
    stored=(layout.data_pages-1)*4096+layout.final_page_size
    if (stored>layout.data_size or data_at+layout.code_pages*4096+stored>len(blob)
            or base<stored or base+32*18>layout.data_size
            or targets['STATE_F5D7C']!=base+32*18 or targets['STATE_F5D80']!=base+32*18+4):
        raise ValueError('Note records do not occupy their complete bounded BSS array')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+base,32*18)
    return base


PATCH_IO_ANCHORS={'dos_close_open_helpers': {'size': 36, 'fields': [{'symbol': 'STATE_37D4', 'target': 2, 'width': 2, 'delta': None, 'sites': [31]}], 'calls': [['FUNCTION_3B3C8', 9], ['FUNCTION_3B3C8', 25]], 'template': b'Sf\x8b\xd8\xb4>\xcd!\xe8\x00\x00\x00\x00[\xc3\x92\xb4=\xcd!r\x02\x89\x03\xe8\x00\x00\x00\x00\xc3\xa3\x00\x00\x00\x00\xc3'}, 'validate_patch_file': {'size': 232, 'fields': [{'symbol': 'PATCH_FILE_ERROR', 'target': 2, 'width': 4, 'delta': None, 'sites': [23]}, {'symbol': 'PATCH_FILE_SIGNATURE', 'target': 2, 'width': 2, 'delta': None, 'sites': [97]}, {'symbol': 'PATCH_FILE_VERSION', 'target': 2, 'width': 2, 'delta': None, 'sites': [133]}], 'calls': [['PATCH_FILE_OPEN', 9], ['PATCH_FILE_READ', 61], ['PATCH_FILE_CLOSE', 74], ['COMPARE_STRING_LIMIT', 104], ['PATCH_FILE_CLOSE', 115], ['COMPARE_PATCH_VERSION', 141], ['PATCH_FILE_CLOSE', 152], ['PATCH_FILE_READ', 183], ['PATCH_FILE_CLOSE', 196], ['PATCH_FILE_CLOSE', 216]], 'template': b'U\x89\xe5SQV\x89\xd6\xe8\x00\x00\x00\x00\x89\xc1\x85\xc0}\x12\xf7\xd8f\xa3\x00\x00\x00\x00\xb8\x10\x00\x00\x00\xe9\xb9\x00\x00\x00\x83\xf8\xffu\r\xb8\x11\x00\x00\x00\x8de\xf4^Y[]\xc3\xbb\x81\x00\x00\x00\xe8\x00\x00\x00\x00f=\x81\x00t\x14\x89\xc8\xe8\x00\x00\x00\x00\xb8\x0e\x00\x00\x00\x8de\xf4^Y[]\xc3\xbb\x08\x00\x00\x00\xba\x00\x00\x00\x00\x89\xf0\xe8\x00\x00\x00\x00\x85\xc0t\x14\x89\xc8\xe8\x00\x00\x00\x00\xb8\x0e\x00\x00\x00\x8de\xf4^Y[]\xc3\xba\x00\x00\x00\x00\x8dF\x08\xe8\x00\x00\x00\x00\x85\xc0}\x14\x89\xc8\xe8\x00\x00\x00\x00\xb8\x0f\x00\x00\x00\x8de\xf4^Y[]\xc3\xbb?\x00\x00\x00\x8d\x96\x81\x00\x00\x00\x89\xc8\xe8\x00\x00\x00\x00f=?\x00t\x14\x89\xc8\xe8\x00\x00\x00\x00\xb8\x0e\x00\x00\x00\x8de\xf4^Y[]\xc3\x89\xc8\xe8\x00\x00\x00\x001\xc0\x8de\xf4^Y[]\xc3\x8b\xc0'}}

def patch_io_targets(blob,version,name):
    """Validate complete independent DOS services and patch-header consumer."""
    if blob is None or hashlib.sha256(blob).hexdigest()!=TARGETS.get((version,name)):
        raise ValueError('Patch IO requires a pinned image')
    layout,pages,data_at=parse(blob);mapping=MAP_LOAD_LAYOUT[version,name];out={}
    stored=(layout.data_pages-1)*4096+layout.final_page_size
    if layout.data_pages<1 or not 1<=layout.final_page_size<=4096 or stored>layout.data_size or data_at+layout.code_pages*4096+stored>len(blob):
        raise ValueError('Patch IO DATA bounds differ')
    for source,spec in PATCH_IO_ANCHORS.items():
        rows=[r for r in ENGINE_HELPER_LAYOUTS if r['source']==source]
        if len(rows)!=1 or rows[0]['size']!=spec['size']:raise ValueError('Missing complete patch IO anchor')
        row=rows[0];editions=[e for e in row['editions'] if (e['version'],e['name'])==(version,name)]
        if len(editions)!=1:raise ValueError('Missing unique patch IO edition')
        e=editions[0]
        if e.get('size',row['size'])!=spec['size'] or e.get('fields',row['fields'])!=spec['fields']:raise ValueError('Patch IO anchor layout differs')
        start=mapping[0]+mapping[3]-0x40c4+row['offset']+e.get('offset_delta',0)
        if not 0<=start<=min(layout.code_size,len(blob)-data_at)-spec['size']:raise ValueError('Patch IO anchor outside CODE')
        code=bytearray(blob[data_at+start:data_at+start+spec['size']]);expected={}
        for f in spec['fields']:
            target=e.get('values',{}).get(f['symbol'])
            if type(target) is not int or not 0<=target<=layout.data_size-4 or (f['width']==2 and target>65535):raise ValueError('Patch IO field outside DATA')
            for site in f['sites']:
                if int.from_bytes(code[site:site+4],'little')!=target:raise ValueError('Patch IO operand differs')
                code[site:site+4]=bytes(4);expected[site]=(2,target,f['width'])
            if f['symbol']=='PATCH_FILE_ERROR':out['error']=target
        for symbol,site in spec['calls']:
            target=e.get('calls',{}).get(symbol)
            if type(target) is not int or not 0<=start+target<layout.code_size or int.from_bytes(code[site:site+4],'little',signed=True)!=target-site-4:raise ValueError('Patch IO anchor call differs')
            code[site:site+4]=bytes(4)
        if bytes(code)!=spec['template']:raise ValueError('Complete patch IO anchor bytes differ')
        compare_fixups(pages,start,spec['size'],expected,'patch IO anchor')
        require_expected_intersecting_fixups(pages,start,spec['size'],expected,unique=True)
        out[source]=start
    if out['error']!=music_note_record_base(blob,version,name)+618 or out['error']%2 or not stored<=out['error']<=layout.data_size-2:
        raise ValueError('Patch error differs from independent bounded BSS layout')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+out['error'],2)
    return out


def patch_validator_targets(blob,version,name):
    out=patch_io_targets(blob,version,name)
    manifest=game_manifest()
    layout,pages,data_at=parse(blob);data_start=data_at+layout.code_pages*4096
    texts=runtime_error_text_targets(blob,manifest,version,name)
    out['PATCH_FILE_ERROR']=out['error']
    out['PATCH_FILE_SIGNATURE']=texts['UNKNOWN_MUSIC_DEVICE_NAME']+17
    out['PATCH_FILE_VERSION']=texts['UNKNOWN_MUSIC_DEVICE_NAME']+29
    for field,text in [('PATCH_FILE_SIGNATURE',b'GF1PATCH110\0'),('PATCH_FILE_VERSION',b'110\0')]:
        target=out[field]
        if not 0<=target<=65535 or blob[data_start+target:data_start+target+len(text)]!=text:raise ValueError('Wrong independent patch text')
    images=[i for i in manifest['images'] if (i['version'],i['program'])==(version,name)]
    if len(images)!=1:raise ValueError('Missing unique patch comparator image')
    at = string_block(blob, manifest, images[0], layout, pages, data_at)
    out['COMPARE_STRING_LIMIT']=at-data_at+31
    mapping=MAP_LOAD_LAYOUT[version,name]
    for define,source,size in [('PATCH_FILE_OPEN','patch_file_open',44),('PATCH_FILE_CLOSE','patch_file_close',28),('PATCH_FILE_READ','patch_file_read',48),('COMPARE_PATCH_VERSION','compare_strings_words',161)]:
        rows=[r for r in ENGINE_HELPER_LAYOUTS if r['source']==source]
        if len(rows)!=1 or rows[0]['size']!=size:raise ValueError('Wrong complete validator callee')
        r=rows[0];es=[e for e in r['editions'] if (e['version'],e['name'])==(version,name)]
        if len(es)!=1 or es[0].get('size',size)!=size:raise ValueError('Wrong validator callee edition')
        target=mapping[0]+mapping[3]-0x40c4+r['offset']+es[0].get('offset_delta',0)
        if not 0<=target<=layout.code_size-size:raise ValueError('Validator callee outside CODE')
        out[define]=target
    return out


VOICE_INIT_DATA_ANCHORS = {('retail-1.00', 'LAART000.DAT'): (12964,
                                   1336,
                                   '0924424dcd85409a806be62cc1e2219c700a7fa29c709e586fb1c8794de6d8e4'),
 ('retail-1.00', 'LTART000.DAT'): (12864,
                                   1324,
                                   '060e01bf8a139d81228d8ea7edd41713779cf1ae1cc4db2910854840d30908eb'),
 ('patched-1994-11-04', 'LAART000.DAT'): (21332,
                                          1336,
                                          '6c2e43d9546a0b5cc8e412688305b216abb2b0d838b924d781449caff675e18d'),
 ('patched-1994-11-04', 'LTART000.DAT'): (21564,
                                          1324,
                                          '4d819cc3857ddc1ff68bdd58ddccf8bdeb8aac97a87ec9bfc76fe30794cfc428')}

def voice_initializer_targets(blob,manifest,version,name):
    """Bound callback words through an independent complete initialized-data block."""
    if blob is None or hashlib.sha256(blob).hexdigest()!=TARGETS.get((version,name)):
        raise ValueError('Voice initialization requires a pinned reference')
    layout,pages,data_at=parse(blob)
    start,size,sha=VOICE_INIT_DATA_ANCHORS[version,name]
    images=[im for im in manifest['images'] if (im['version'],im['program'])==(version,name)]
    if len(images)!=1:raise ValueError('Missing unique voice data image')
    rows=[]
    for piece in images[0]['pieces']:
        assembly=manifest['assemblies'][piece['assembly']]
        if assembly['source']=='src/game/runtime_voice_music_fpu_data.asm':rows.append((piece,assembly))
    if len(rows)!=1:raise ValueError('Missing unique complete voice data block')
    piece,assembly=rows[0];physical=data_at+layout.code_pages*4096+start
    stored=(layout.data_pages-1)*4096+layout.final_page_size
    if (layout.data_pages<1 or not 1<=layout.final_page_size<=4096 or stored>layout.data_size
            or data_at+layout.code_pages*4096+stored>len(blob)
            or start<0 or start+size>stored or size<136
            or piece['start']!=0 or piece['size']!=size or assembly['size']!=size
            or piece['offset']!=physical or hashlib.sha256(blob[physical:physical+size]).hexdigest()!=sha):
        raise ValueError('Complete voice data anchor differs or exceeds stored DATA')
    if blob[physical+84:physical+136]!=bytes(52) or (start+84)%4:
        raise ValueError('Voice callback region differs or is unaligned')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+start+84,52)
    state=music_note_record_base(blob,version,name)+640
    if state%4 or state<stored or state+4>layout.data_size:
        raise ValueError('Voice IO state outside aligned bounded BSS')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+state,4)
    targets={'STATE_F5DBC':state,'STATE_32F8':start+84}
    targets.update({f'STATE_{0x32fc+i*4:X}':start+88+i*4 for i in range(11)})
    if any(v>0xffff for k,v in targets.items() if k!='STATE_F5DBC'):
        raise ValueError('Voice callback operand exceeds DATA record width')
    return targets


def voice_callback_setter_target(blob,manifest,version,name,source='set_voice_callback_alternate'):
    """Select either complete setter, retaining its exact original entry."""
    if source not in ('set_voice_callback','set_voice_callback_alternate'):
        raise ValueError('Unknown callback setter source')
    if blob is None or hashlib.sha256(blob).hexdigest()!=TARGETS.get((version,name)):
        raise ValueError('Callback setter requires a pinned reference')
    rows=[r for r in ENGINE_HELPER_LAYOUTS if r['source']==source]
    if len(rows)!=1 or rows[0]['size']!=40 or rows[0]['fields']!=[]:
        raise ValueError('Missing unique complete alternate callback setter')
    row=rows[0];editions=[e for e in row['editions'] if (e['version'],e['name'])==(version,name)]
    if len(editions)!=1 or editions[0].get('size',40)!=40 or editions[0].get('fields',[])!=[] or editions[0].get('calls',{})!={}:
        raise ValueError('Invalid complete callback setter edition')
    layout,pages,data_at=parse(blob);mapping=MAP_LOAD_LAYOUT[version,name]
    target=mapping[0]+mapping[3]-0x40c4+row['offset']+editions[0].get('offset_delta',0)
    images=[im for im in manifest['images'] if (im['version'],im['program'])==(version,name)]
    if len(images)!=1:raise ValueError('Missing callback setter image')
    pieces=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces']
            if manifest['assemblies'][p['assembly']]['source']=='src/game/'+source+'.asm']
    if len(pieces)!=1:raise ValueError('Missing unique alternate setter placement')
    piece,assembly=pieces[0]
    template=bytes.fromhex('5589e55389c3833800740485d2750b669cfa8913669d31c0eb05b8010000008d65fc5b5dc38d4000')
    if (not 0<=target<=min(layout.code_size,len(blob)-data_at)-40
            or piece['start']!=0 or piece['size']!=40 or assembly['size']!=40 or piece['offset']!=data_at+target
            or blob[data_at+target:data_at+target+40]!=template):
        raise ValueError('Complete alternate setter or canonical entry differs')
    require_no_intersecting_fixups(pages,target,40)
    return target




PORT_READER_CODE_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/read_port_byte.asm': (144608,
                                                                          8,
                                                                          'c2fea8efd05d30a531673734e1bbf8b5af3c162cfae6bbad9160aab020bb54fc'),
                                          'src/game/voice_support_35c58.asm': (219944,
                                                                               9,
                                                                               '2cfcf08c43044e1ff2f75d7ca28b346b5358a798452febc17a997033f4c9730b')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/read_port_byte.asm': (112896,
                                                                          8,
                                                                          'c2fea8efd05d30a531673734e1bbf8b5af3c162cfae6bbad9160aab020bb54fc'),
                                          'src/game/voice_support_35c58.asm': (188184,
                                                                               9,
                                                                               '2cfcf08c43044e1ff2f75d7ca28b346b5358a798452febc17a997033f4c9730b')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/read_port_byte.asm': (144976,
                                                                   8,
                                                                   'c2fea8efd05d30a531673734e1bbf8b5af3c162cfae6bbad9160aab020bb54fc'),
                                   'src/game/voice_support_35c58.asm': (220248,
                                                                        9,
                                                                        '2cfcf08c43044e1ff2f75d7ca28b346b5358a798452febc17a997033f4c9730b')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/read_port_byte.asm': (112976,
                                                                   8,
                                                                   'c2fea8efd05d30a531673734e1bbf8b5af3c162cfae6bbad9160aab020bb54fc'),
                                   'src/game/voice_support_35c58.asm': (188216,
                                                                        9,
                                                                        '2cfcf08c43044e1ff2f75d7ca28b346b5358a798452febc17a997033f4c9730b')}}
PORT_READER_SIZES={'read_port_byte':8,'voice_support_35c58':9}


def require_port_reader_editions(row):
    size=PORT_READER_SIZES[row['source']];editions=row.get('editions',[]);keys=[(e.get('version'),e.get('name')) for e in editions]
    if (type(row.get('size')) is not int or row['size']!=size or row.get('fields')!=[] or
            len(keys)!=4 or len(set(keys))!=4 or set(keys)!=set(PORT_READER_CODE_ANCHORS) or
            any(type(e.get('size',size)) is not int or e.get('size',size)!=size or e.get('fields',[])!=[] or e.get('calls',{})!={} for e in editions)):
        raise ValueError('Port readers require four unique complete editions without external operands')


def port_reader_context(blob,manifest,version,name):
    key=version,name;identity=TARGETS.get(key)
    if identity is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:raise ValueError('Port readers require a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):raise ValueError('Port reader image identity differs')
    layout,pages,data_at=parse(blob);starts={}
    for source,(at,size,digest) in PORT_READER_CODE_ANCHORS[key].items():
        rows=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(rows)!=1:raise ValueError('Missing unique complete port reader context')
        p,a=rows[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=data_at+at or not 0<=at<=min(layout.code_size,len(blob)-data_at)-size:raise ValueError('Sliced or displaced port reader context')
        if hashlib.sha256(blob[data_at+at:data_at+at+size]).hexdigest()!=digest:raise ValueError('Complete port reader context differs')
        require_canonical_page_fixups(pages,at,size,{})
        starts[source]=at
    return starts


def qualify_port_reader(fragment,row,edition,start,version,name,blob):
    from omf_leaf import PORT_READER_TEMPLATES
    from build_c import inline_assembly_ranges,c_byte_kinds
    entry=REPLACEMENTS['src/game/'+row['source']+'.asm'];size=PORT_READER_SIZES[row['source']]
    kinds=c_byte_kinds(entry)
    if (type(fragment) is not bytes or fragment!=PORT_READER_TEMPLATES[entry['symbol']] or len(fragment)!=size or
            inline_assembly_ranges(entry) or kinds.count(1)!=size):
        raise ValueError('Wrong complete port reader or inline attribution')
    manifest=game_manifest()
    starts=port_reader_context(blob,manifest,version,name)
    if start!=starts['src/game/'+row['source']+'.asm']:raise ValueError('Displaced port reader public')


CALLBACK_SETTER_CODE_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/set_voice_callback.asm': (218204,
                                                                              40,
                                                                              '8f640d557a0710f0abf9231f2422eb5da925409b2c33a12599b9aae98645e3c2'),
                                          'src/game/set_voice_callback_alternate.asm': (218244,
                                                                                        40,
                                                                                        '8f640d557a0710f0abf9231f2422eb5da925409b2c33a12599b9aae98645e3c2'),
                                          'src/game/voice_support_355dc.asm': (218284,
                                                                               56,
                                                                               'ef7ead1aea845d1307998db12a0e75b038f752976213b3d7b841bebe75f1ae79'),
                                          'src/game/voice_support_35614.asm': (218340,
                                                                               56,
                                                                               'e63aabbe4afecd27ff320f89fbf61bfc52ab367c572d649afcb27d005b19969a'),
                                          'src/game/voice_support_3564c.asm': (218396,
                                                                               56,
                                                                               'e7eaedae1799b020e75721fa28d11d5e65ea7f7d08d10253e45e54d39dd564c8'),
                                          'src/game/voice_support_35684.asm': (218452,
                                                                               68,
                                                                               '6918f16d2ce32909163bfa97299c3ad19d54668c1becc012476f2478647827b6'),
                                          'src/game/voice_support_356c8.asm': (218520,
                                                                               32,
                                                                               '2c096ac42d13ca6f3a5450d5f1d1c751ab5c317c3246fd728039bd04e5de6cbc'),
                                          'src/game/voice_support_356e8.asm': (218552,
                                                                               32,
                                                                               'aad02b12d69012c6028675ae755563559587073bca1d9af2626921873c31954f'),
                                          'src/game/voice_support_35708.asm': (218584,
                                                                               32,
                                                                               '066caffb432f066b6c5b01691c0ffb12235ee9555290dd48a3e8227b9e1c20ad')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/set_voice_callback.asm': (186444,
                                                                              40,
                                                                              '8f640d557a0710f0abf9231f2422eb5da925409b2c33a12599b9aae98645e3c2'),
                                          'src/game/set_voice_callback_alternate.asm': (186484,
                                                                                        40,
                                                                                        '8f640d557a0710f0abf9231f2422eb5da925409b2c33a12599b9aae98645e3c2'),
                                          'src/game/voice_support_355dc.asm': (186524,
                                                                               56,
                                                                               'd3ac3da47996639862e1cfba90f585c08322121db7eed70998f7dae339b63612'),
                                          'src/game/voice_support_35614.asm': (186580,
                                                                               56,
                                                                               'd7e2d2c36c9e302b2e0b202c8e307e8f8a881110bc8bbb31f7e6c1498828a8bf'),
                                          'src/game/voice_support_3564c.asm': (186636,
                                                                               56,
                                                                               '759951f79beab3bbf0c77cf7e45ce84feb2ba1a14860b74dfbdee65a49bc1926'),
                                          'src/game/voice_support_35684.asm': (186692,
                                                                               68,
                                                                               '3b54073b36a48335eb9b4fdbf7513aa16aa1f7acd21685ee2fffb05ab801265e'),
                                          'src/game/voice_support_356c8.asm': (186760,
                                                                               32,
                                                                               '8b6596d5d3a09d4afc35c93d02f3114331f713655263853f65111ddba3c486f1'),
                                          'src/game/voice_support_356e8.asm': (186792,
                                                                               32,
                                                                               'acd4f06be63888c0e7c2a2c8081a01515990b41a28214564e6c882014f926e81'),
                                          'src/game/voice_support_35708.asm': (186824,
                                                                               32,
                                                                               '5d7dd34579a2c14082181e440f32ccb6dafa6f69243c9289d81fa1dee576434d')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/set_voice_callback.asm': (218508,
                                                                       40,
                                                                       '8f640d557a0710f0abf9231f2422eb5da925409b2c33a12599b9aae98645e3c2'),
                                   'src/game/set_voice_callback_alternate.asm': (218548,
                                                                                 40,
                                                                                 '8f640d557a0710f0abf9231f2422eb5da925409b2c33a12599b9aae98645e3c2'),
                                   'src/game/voice_support_355dc.asm': (218588,
                                                                        56,
                                                                        '69ab10bc87232d20539542f5431c117f9d890391dadc0b52405efcb665a39cf9'),
                                   'src/game/voice_support_35614.asm': (218644,
                                                                        56,
                                                                        '6dca29c1a67a1883444f828ff93bbdfcc87607ad2ee77485387db1135524fb04'),
                                   'src/game/voice_support_3564c.asm': (218700,
                                                                        56,
                                                                        'bb988079be0065483990a3ec297bb6eae6da411607c36941dbfcee7b091c2256'),
                                   'src/game/voice_support_35684.asm': (218756,
                                                                        68,
                                                                        '0d8f84a5894f7d72f7775b4f2944a634f6dde3f5d485779e247b67e647182a91'),
                                   'src/game/voice_support_356c8.asm': (218824,
                                                                        32,
                                                                        '1cd714f3ef0e2bcef61ea62bc401d865386de58a35122ced6e3d0bfcd33d3f42'),
                                   'src/game/voice_support_356e8.asm': (218856,
                                                                        32,
                                                                        '625ef3f45fd3de853f281131fe0a6584517f9f493912dac0954b302accf34901'),
                                   'src/game/voice_support_35708.asm': (218888,
                                                                        32,
                                                                        '3a46d0500cfa7c22b6a1ff8b4315f7452dd0858c7262040372d343fc30c96462')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/set_voice_callback.asm': (186476,
                                                                       40,
                                                                       '8f640d557a0710f0abf9231f2422eb5da925409b2c33a12599b9aae98645e3c2'),
                                   'src/game/set_voice_callback_alternate.asm': (186516,
                                                                                 40,
                                                                                 '8f640d557a0710f0abf9231f2422eb5da925409b2c33a12599b9aae98645e3c2'),
                                   'src/game/voice_support_355dc.asm': (186556,
                                                                        56,
                                                                        'bb4cdadb307fdb9908b9c9c0337217220cfc056a918edf18c05b2edee18b3984'),
                                   'src/game/voice_support_35614.asm': (186612,
                                                                        56,
                                                                        '94d25364d526bdc275be51b4f5972e98f723a10421df991128c77ed52abad280'),
                                   'src/game/voice_support_3564c.asm': (186668,
                                                                        56,
                                                                        'a1d59abaf310f0e0d95f023b912d9e5024581a0ceb75fac356a0967f1db2e675'),
                                   'src/game/voice_support_35684.asm': (186724,
                                                                        68,
                                                                        'd92a4264f5fa3cc2012d9ea16f52f8faf167cf2a7568ebb4f09a4454485fbaac'),
                                   'src/game/voice_support_356c8.asm': (186792,
                                                                        32,
                                                                        'a5a2eef217d59fedbbb7a3356b8234b80a342e0bb1d1fd1e938a929567ec40b6'),
                                   'src/game/voice_support_356e8.asm': (186824,
                                                                        32,
                                                                        '216df20fc8d0f2569af8e563525606fef029166d78323f57112c71e71bdebbcf'),
                                   'src/game/voice_support_35708.asm': (186856,
                                                                        32,
                                                                        'b1f91bef18d26f29e634a32dd424c9b39465d793632681fea0ab0fc4ec6566c0')}}
CALLBACK_SETTER_SOURCES=('set_voice_callback','set_voice_callback_alternate')


def require_callback_setter_editions(row):
    editions=row.get('editions',[]);keys=[(e.get('version'),e.get('name')) for e in editions]
    if (row.get('source') not in CALLBACK_SETTER_SOURCES or type(row.get('size')) is not int or row['size']!=40 or
            row.get('fields')!=[] or len(keys)!=4 or len(set(keys))!=4 or set(keys)!=set(CALLBACK_SETTER_CODE_ANCHORS) or
            any(type(e.get('size',40)) is not int or e.get('size',40)!=40 or e.get('fields',[])!=[] or e.get('calls',{})!={} for e in editions)):
        raise ValueError('Callback setters require four unique complete editions without external operands')


def callback_setter_context(blob,manifest,version,name):
    from omf_leaf import VOICE_CALLBACK_WRAPPER_BINDINGS,VOICE_INSTALLER_BINDINGS
    caller_bindings={**VOICE_INSTALLER_BINDINGS,**VOICE_CALLBACK_WRAPPER_BINDINGS}
    key=version,name;identity=TARGETS.get(key)
    if identity is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:
        raise ValueError('Callback setters require a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):raise ValueError('Callback setter image identity differs')
    layout,pages,data_at=parse(blob);starts={};code={}
    base=voice_initializer_targets(blob,manifest,version,name)['STATE_32FC']
    for source,(at,size,digest) in CALLBACK_SETTER_CODE_ANCHORS[key].items():
        rows=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(rows)!=1:raise ValueError('Missing unique complete callback setter context')
        p,a=rows[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=data_at+at or not 0<=at<=min(layout.code_size,len(blob)-data_at)-size:
            raise ValueError('Sliced or displaced callback setter context')
        code[source]=blob[data_at+at:data_at+at+size]
        if hashlib.sha256(code[source]).hexdigest()!=digest:raise ValueError('Complete callback setter context differs')
        starts[source]=at
    for source,at in starts.items():
        expected={}
        if source.startswith('src/game/voice_support_'):
            role=Path(source).stem.removeprefix('voice_support_')
            for b in caller_bindings[role]:
                if b.kind=='abs32':
                    target=base+b.symbol_addend
                    if not 0<=b.symbol_addend<=40 or b.symbol_addend%4 or int.from_bytes(code[source][b.offset:b.offset+4],'little')!=target:
                        raise ValueError('Callback caller does not address its independent word slot')
                    expected[b.offset]=(2,target,2)
                else:
                    target=starts[b.target_source]
                    if int.from_bytes(code[source][b.offset:b.offset+4],'little',signed=True)!=target-(at+b.offset+4):
                        raise ValueError('Callback caller does not call the canonical setter entry')
        require_canonical_page_fixups(pages,at,len(code[source]),expected)
    return starts


def qualify_callback_setter(fragment,row,edition,start,version,name,blob):
    from omf_leaf import CALLBACK_STORE_TEMPLATE
    from build_c import inline_assembly_ranges,c_byte_kinds
    entry=REPLACEMENTS['src/game/'+row['source']+'.asm']
    kinds=c_byte_kinds(entry)
    if type(fragment) is not bytes or fragment!=CALLBACK_STORE_TEMPLATE or inline_assembly_ranges(entry)!=[[15,7]] or kinds.count(1)!=33 or kinds.count(3)!=7:
        raise ValueError('Wrong complete callback setter or inline attribution')
    manifest=game_manifest()
    starts=callback_setter_context(blob,manifest,version,name)
    if start!=starts['src/game/'+row['source']+'.asm']:raise ValueError('Displaced callback setter public')


VOICE_STARTUP_CODE_ANCHORS = {('retail-1.00', 'LAART000.DAT'): {'voice_support_35c70': [220272,
                                                           36,
                                                           '0c29ac24102bdc7294ca5d07faa741950726c91a198c92414978dbcbe163ea56'],
                                   'voice_support_35c94': [220308,
                                                           40,
                                                           '6b1c274c7aad6347b49e2b88668fc2274286487766610d517af5a1c7654d6bb2'],
                                   'voice_support_35ee4': [220900,
                                                           300,
                                                           'b4400c90babbf666dc7aca8e4600f8f106e03f3009d843dd9ed28f28c1bdec22'],
                                   'voice_support_355dc': [218588,
                                                           56,
                                                           '69ab10bc87232d20539542f5431c117f9d890391dadc0b52405efcb665a39cf9']},
 ('retail-1.00', 'LTART000.DAT'): {'voice_support_35c70': [188240,
                                                           36,
                                                           '5da55c32e57aff76d3c66f961389181ae751d8ce9378cf487feecb18799096a0'],
                                   'voice_support_35c94': [188276,
                                                           40,
                                                           '96708e67a8a1ac5c4215f819049f2ad668da7786a79a8fff8157a416a6559a3a'],
                                   'voice_support_35ee4': [188868,
                                                           300,
                                                           '65c8b46477bac512b315ace81281ce3fddbd104c38ad79c357530b63c17331c9'],
                                   'voice_support_355dc': [186556,
                                                           56,
                                                           'bb4cdadb307fdb9908b9c9c0337217220cfc056a918edf18c05b2edee18b3984']},
 ('patched-1994-11-04', 'LAART000.DAT'): {'voice_support_35c70': [219968,
                                                                  36,
                                                                  '1b933ae673e1038a737c791ecf2ce6bd0bbce3801f823310e21999bf65119670'],
                                          'voice_support_35c94': [220004,
                                                                  40,
                                                                  '93b138013d3b49745f91c212a0ceb419ff0f25a932a135d78bf880eb692af9b7'],
                                          'voice_support_35ee4': [220596,
                                                                  300,
                                                                  '437b478d007bbdf15413204dcfdc454128620c44debfcc86673ea9ac10d70602'],
                                          'voice_support_355dc': [218284,
                                                                  56,
                                                                  'ef7ead1aea845d1307998db12a0e75b038f752976213b3d7b841bebe75f1ae79']},
 ('patched-1994-11-04', 'LTART000.DAT'): {'voice_support_35c70': [188208,
                                                                  36,
                                                                  '06cc9a17d9c62fe476a6f4800f763d462b05b862106637a82713afab8fcfab95'],
                                          'voice_support_35c94': [188244,
                                                                  40,
                                                                  'ff9835843adf10c6275f7a86e595ba6b17734e0f5855d928c1783f5a7cb0d37e'],
                                          'voice_support_35ee4': [188836,
                                                                  300,
                                                                  '97e948930bc5724cc7f094bf987ab2999786678c9d736027059ebb76daedc825'],
                                          'voice_support_355dc': [186524,
                                                                  56,
                                                                  'd3ac3da47996639862e1cfba90f585c08322121db7eed70998f7dae339b63612']}}

def voice_startup_targets(blob,manifest,version,name):
    """Resolve startup state and complete foreign CODE entries independently."""
    if blob is None or hashlib.sha256(blob).hexdigest()!=TARGETS.get((version,name)):
        raise ValueError('Voice startup requires a pinned reference')
    layout,pages,data_at=parse(blob)
    base=voice_initializer_targets(blob,manifest,version,name)['STATE_32FC']-88
    note=music_note_record_base(blob,version,name)
    targets={'STATE_36EC':base+(1096 if name=='LAART000.DAT' else 1084),
             'STATE_336C':base+200,'STATE_F5DA9':note+621,'STATE_F5DAA':note+622}
    stored=(layout.data_pages-1)*4096+layout.final_page_size
    for symbol,width in [('STATE_36EC',1),('STATE_336C',4),('STATE_F5DA9',1),('STATE_F5DAA',1)]:
        target=targets[symbol]
        if target<0 or target+width>layout.data_size or (symbol in ('STATE_36EC','STATE_336C') and (target+width>stored or target>0xffff)) or (symbol in ('STATE_F5DA9','STATE_F5DAA') and target<stored):
            raise ValueError('Voice startup field outside its independent DATA/BSS bounds')
        require_no_intersecting_fixups(pages,layout.code_pages*4096+target,width)
    images=[im for im in manifest['images'] if (im['version'],im['program'])==(version,name)]
    if len(images)!=1:raise ValueError('Missing unique voice startup image')
    aliases={'voice_support_35c70':'FUNCTION_35C70','voice_support_35c94':'FUNCTION_35C94',
             'voice_support_35ee4':'CODE_35EE4','voice_support_355dc':'FUNCTION_355DC'}
    for source,(start,size,sha) in VOICE_STARTUP_CODE_ANCHORS[version,name].items():
        rows=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']=='src/game/'+source+'.asm']
        if len(rows)!=1:raise ValueError('Missing unique complete startup CODE anchor')
        piece,assembly=rows[0]
        if (not 0<=start<=min(layout.code_size,len(blob)-data_at)-size
                or piece['start']!=0 or piece['size']!=size or assembly['size']!=size or piece['offset']!=data_at+start
                or hashlib.sha256(blob[data_at+start:data_at+start+size]).hexdigest()!=sha):
            raise ValueError('Complete startup CODE anchor or entry differs')
        targets[aliases[source]]=start
    if set(targets)!=set(('STATE_36EC','STATE_336C','STATE_F5DA9','STATE_F5DAA',*aliases.values())):
        raise ValueError('Incomplete startup CODE roles')
    begin = complete_placement(images[0], manifest, "src/game/voice_support_35cbc.asm", 92) - data_at
    startup_callback(blob, pages, layout, data_at, images[0], manifest, 13, 0, begin)
    return targets


DMA_ERROR_DATA_ANCHORS = {('retail-1.00', 'LAART000.DAT'): (10092,
                                   2372,
                                   '68582b86a0c3ecb8e5557883d7dcdcf12f75897403cfc90640607f342d45b9da'),
 ('retail-1.00', 'LTART000.DAT'): (9992,
                                   2372,
                                   '0ca15880b5a1806702510ce97ce044b5c05fc22a96007de4decd857660370faa'),
 ('patched-1994-11-04', 'LAART000.DAT'): (18460,
                                          2372,
                                          '5dba9d25a0b53a6972f643ac602bcc5e98f189f511a71c42a2f6dd6a207c5209'),
 ('patched-1994-11-04', 'LTART000.DAT'): (18692,
                                          2372,
                                          '8aba961d4522f56a375ec59c18609e97a18f3af12cb3f13d6dbf0b2cee6e13dd')}

def dma_validator_targets(blob,manifest,version,name):
    """Anchor the complete eight-channel CODE table and separate DATA error word."""
    if blob is None or hashlib.sha256(blob).hexdigest()!=TARGETS.get((version,name)):
        raise ValueError('DMA validation requires a pinned reference')
    layout,pages,data_at=parse(blob)
    images=[im for im in manifest['images'] if (im['version'],im['program'])==(version,name)]
    if len(images)!=1:raise ValueError('Missing unique DMA image')
    def locate(source,size):
        rows=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(rows)!=1:raise ValueError('Missing unique complete DMA anchor')
        piece,assembly=rows[0]
        if piece['start']!=0 or piece['size']!=size or assembly['size']!=size:raise ValueError('Sliced or incomplete DMA anchor')
        return piece['offset']
    table=locate('src/game/dma_channel_descriptors.asm',256)-data_at
    if (table%4 or not 0<=table<=min(layout.code_size,len(blob)-data_at)-256
            or hashlib.sha256(blob[data_at+table:data_at+table+256]).hexdigest()!='e0831cc677e720e64523893974b6c63d036b186bfe403464bd2d7aba932916a2'):
        raise ValueError('Complete DMA table differs or exceeds CODE')
    require_no_intersecting_fixups(pages,table,256)
    start,size,sha=DMA_ERROR_DATA_ANCHORS[version,name]
    data_start=data_at+layout.code_pages*4096
    stored=(layout.data_pages-1)*4096+layout.final_page_size
    parent=locate('src/game/runtime_file_and_opl_data.asm',2372)
    if (size!=2372 or layout.data_pages<1 or not 1<=layout.final_page_size<=4096 or stored>layout.data_size
            or data_start+stored>len(blob) or start<0 or start+size>stored or parent!=data_start+start
            or hashlib.sha256(blob[parent:parent+size]).hexdigest()!=sha):
        raise ValueError('Complete DMA error parent differs or exceeds DATA')
    error=start+120
    if error%4 or error>0xffff or error+4>layout.data_size or blob[data_start+error:data_start+error+4]!=bytes(4):
        raise ValueError('DMA error outside aligned zero-initialized DATA')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+error,4)
    return {'DMA_CHANNELS':table,'DMA_ERROR':error}

MUSIC_OPERATION04_BACKEND_HASHES={('patched-1994-11-04', 'LAART000.DAT'): '0622dc554a0b2d79515365bdb4739ce3a74f6724463cae18b3779a96d3e0b8dc',
 ('patched-1994-11-04', 'LTART000.DAT'): '0c5bca74a876829ff2fdd2e68ca4c76d4633d65ba9fcf2c4a17f492228466c64',
 ('retail-1.00', 'LAART000.DAT'): 'a3bec8599ab72cf00357ec49f8df45ed9bb5210dc3e6a9a23f9b39e47bb8513f',
 ('retail-1.00', 'LTART000.DAT'): '8bd2dc0b059aaad5f3983277cf3d1dbd8ef0a457cb3a7a74d94dd3b92de468b9'}
MUSIC_OPERATION04_BACKEND_FIELDS=[{'delta': None,
  'sites': [42, 775, 1315, 1338, 1353, 1393, 2065],
  'symbol': 'STATE_1FEC',
  'target': 2,
  'width': 2},
 {'delta': None,
  'sites': [55, 710, 783, 1431, 1691, 1854, 1907, 2088, 2304],
  'symbol': 'STATE_EF1D0',
  'target': 2,
  'width': 4},
 {'delta': None,
  'sites': [147, 156, 698, 720, 735, 1913, 1923, 1938, 2310, 2328],
  'symbol': 'STATE_EF218',
  'target': 2,
  'width': 4},
 {'delta': None, 'sites': [203, 1658, 1993], 'symbol': 'STATE_EF21C', 'target': 2, 'width': 4},
 {'delta': 0, 'sites': [293], 'symbol': 'CODE_2B608', 'target': 1, 'width': 4},
 {'delta': None,
  'sites': [317,
            368,
            425,
            528,
            565,
            607,
            659,
            814,
            840,
            879,
            913,
            984,
            1019,
            1037,
            1055,
            1073,
            1094,
            1165,
            1201,
            1256,
            1361,
            1409,
            1482,
            1885,
            1971,
            2225,
            2253],
  'symbol': 'STATE_2000',
  'target': 2,
  'width': 2},
 {'delta': None, 'sites': [765, 1297, 1488], 'symbol': 'STATE_1FF4', 'target': 2, 'width': 2},
 {'delta': None, 'sites': [874, 951, 1133, 1228], 'symbol': 'STATE_EF1D8', 'target': 2, 'width': 4},
 {'delta': None, 'sites': [892, 1209, 1288, 1899], 'symbol': 'STATE_1FFC', 'target': 2, 'width': 2},
 {'delta': None, 'sites': [1116, 1437, 1696, 1849], 'symbol': 'STATE_EF1D4', 'target': 2, 'width': 4},
 {'delta': None,
  'sites': [1306, 1327, 1372, 1399, 1468, 2059],
  'symbol': 'STATE_1FF0',
  'target': 2,
  'width': 2},
 {'delta': None, 'sites': [1380, 2048], 'symbol': 'STATE_1FF8', 'target': 2, 'width': 2},
 {'delta': None, 'sites': [1425, 1448, 1740, 1788, 1806], 'symbol': 'STATE_1FE8', 'target': 2, 'width': 2},
 {'delta': 28, 'sites': [2033], 'symbol': 'CODE_2B624', 'target': 1, 'width': 4},
 {'delta': -248, 'sites': [2193], 'symbol': 'MIDI_PAYLOAD_LENGTHS', 'target': 1, 'width': 4},
 {'delta': 297, 'sites': [0], 'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4},
 {'delta': 353, 'sites': [4], 'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4},
 {'delta': 410, 'sites': [8], 'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4},
 {'delta': 467, 'sites': [12], 'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4},
 {'delta': 559, 'sites': [16], 'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4},
 {'delta': 601, 'sites': [20], 'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4},
 {'delta': 643, 'sites': [24], 'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4}]
MUSIC_OPERATION04_FIELDS=[{'delta': None, 'sites': [36], 'symbol': 'MUSIC_DEVICE', 'target': 2, 'width': 2},
 {'delta': 0, 'sites': [49], 'symbol': 'MUSIC_OPERATION_04_TABLE', 'target': 1, 'width': 4},
 {'delta': None, 'sites': [81, 99], 'symbol': 'MUSIC_ERROR', 'target': 2, 'width': 2},
 {'delta': 53, 'sites': [0], 'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4},
 {'delta': 53, 'sites': [4], 'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4},
 {'delta': 53, 'sites': [8], 'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4},
 {'delta': 53, 'sites': [12], 'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4},
 {'delta': 53, 'sites': [16], 'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4},
 {'delta': 53, 'sites': [20], 'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4},
 {'delta': 87, 'sites': [24], 'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4},
 {'delta': 87, 'sites': [28], 'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4}]

SELECT_MUSIC_HELPER_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/configure_music_callbacks_0.asm': (149068,
                                                                                       180,
                                                                                       '4c34468996125241b44b6e79da7b61a8fb643784003b4c3e4f00a86801d41aee'),
                                          'src/game/configure_music_callbacks_1.asm': (149248,
                                                                                       160,
                                                                                       '8b3f69932e3dc08b3fdfca71bcd230d4d396904f0b39f04a6abf5a12883b8a64'),
                                          'src/game/configure_music_callbacks_2.asm': (149408,
                                                                                       128,
                                                                                       'c0101c7539caa732f4e4bb65aedd6a79b7a7038340bbb48303e8ea8c4161cdfa')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/configure_music_callbacks_0.asm': (117356,
                                                                                       180,
                                                                                       'c3b7d8ff6a5881fb2c6742eff3a60a493b8f870738cc54b3e8a19fa4aadab6cc'),
                                          'src/game/configure_music_callbacks_1.asm': (117536,
                                                                                       160,
                                                                                       'd0996fdd0bfb9ac60009cf87bf75daad7b2d34bb53401383a6719c9f6599725e'),
                                          'src/game/configure_music_callbacks_2.asm': (117696,
                                                                                       128,
                                                                                       '6b3328e7b46f9923926ad84f28e5cf4c973f34d9a50903b10da913ac916fd2a5')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/configure_music_callbacks_0.asm': (149436,
                                                                                180,
                                                                                'eb62880a4d1a57be1f258ace4cfdc9791b446c2b30efebb38acd4c959efe7996'),
                                   'src/game/configure_music_callbacks_1.asm': (149616,
                                                                                160,
                                                                                'e8fbfef5fa21844974c6570938ffb6d63d39fcdadaa59e57007436321f549f9a'),
                                   'src/game/configure_music_callbacks_2.asm': (149776,
                                                                                128,
                                                                                '4bd2fe87685df753a8908c68e3032f6b5ac0138b082298a63688b849649eb776')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/configure_music_callbacks_0.asm': (117436,
                                                                                180,
                                                                                '8541707ef8c6bb2928a2a322859fdaf487b105e8603dd1390fa1e1e07239397e'),
                                   'src/game/configure_music_callbacks_1.asm': (117616,
                                                                                160,
                                                                                'aae7812ad12911a452a594de2bc15ec413aad547d017450db54823a502edd42c'),
                                   'src/game/configure_music_callbacks_2.asm': (117776,
                                                                                128,
                                                                                'a5f6d13e4820b846b34c5e22c1d274dbaec3a50cb166dc7330c2a70687d30a3c')}}
SELECT_MUSIC_HELPER_ROLES={'src/game/configure_music_callbacks_0.asm': ((27, 2, 2),
                                              (43, 1, 4),
                                              (50, 1, 4),
                                              (57, 1, 4),
                                              (64, 1, 4),
                                              (71, 1, 4),
                                              (126, 1, 4),
                                              (133, 1, 4),
                                              (168, 2, 2)),
 'src/game/configure_music_callbacks_1.asm': ((28, 2, 2),
                                              (36, 1, 4),
                                              (43, 1, 4),
                                              (50, 1, 4),
                                              (57, 1, 4),
                                              (64, 1, 4),
                                              (71, 1, 4),
                                              (78, 1, 4),
                                              (116, 1, 4),
                                              (123, 1, 4),
                                              (150, 2, 2)),
 'src/game/configure_music_callbacks_2.asm': ((27, 2, 2),
                                              (36, 1, 4),
                                              (43, 1, 4),
                                              (50, 1, 4),
                                              (57, 1, 4),
                                              (64, 1, 4),
                                              (71, 1, 4),
                                              (78, 1, 4),
                                              (117, 2, 2))}
SELECT_MUSIC_FIELDS=[{'delta': None, 'sites': [36], 'symbol': 'MUSIC_DEVICE', 'target': 2, 'width': 2},
 {'delta': 0, 'sites': [49], 'symbol': 'SELECT_MUSIC_DEVICE_TABLE', 'target': 1, 'width': 4},
 {'delta': 4600, 'sites': [54, 66, 78], 'symbol': 'MUSIC_CONFIGURATION', 'target': 2, 'width': 4},
 {'delta': None, 'sites': [101], 'symbol': 'MUSIC_ERROR', 'target': 2, 'width': 2},
 {'delta': 53, 'sites': [0], 'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4},
 {'delta': 53, 'sites': [4], 'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4},
 {'delta': 53, 'sites': [8], 'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4},
 {'delta': 65, 'sites': [12], 'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4},
 {'delta': 65, 'sites': [16], 'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4},
 {'delta': 77, 'sites': [20], 'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4},
 {'delta': 89, 'sites': [24], 'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4},
 {'delta': 89, 'sites': [28], 'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4}]

DISPATCH_ERROR_FIELDS=[{'delta': 0, 'sites': [44, 65], 'symbol': 'MUSIC_ERROR_MESSAGE_TABLE', 'target': 1, 'width': 4},
 {'delta': None, 'sites': [49], 'symbol': 'MUSIC_ERROR', 'target': 2, 'width': 2},
 {'delta': None, 'sites': [70], 'symbol': 'MUSIC_OK_MESSAGE', 'target': 2, 'width': 2},
 {'delta': None, 'sites': [76], 'symbol': 'MUSIC_DRIVER_ERROR_MESSAGE', 'target': 2, 'width': 2},
 {'delta': None, 'sites': [82], 'symbol': 'INVALID_MUSIC_DEVICE_MESSAGE', 'target': 2, 'width': 2},
 {'delta': None, 'sites': [88], 'symbol': 'INVALID_MUSIC_FILE_MESSAGE', 'target': 2, 'width': 2},
 {'delta': None, 'sites': [94], 'symbol': 'MUSIC_ERROR_MESSAGE_4', 'target': 2, 'width': 2},
 {'delta': None, 'sites': [100], 'symbol': 'MUSIC_ERROR_MESSAGE_5', 'target': 2, 'width': 2},
 {'delta': None, 'sites': [106], 'symbol': 'UNKNOWN_MUSIC_ERROR_MESSAGE', 'target': 2, 'width': 2},
 {'delta': 48, 'sites': [0], 'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4},
 {'delta': 48, 'sites': [4], 'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4},
 {'delta': 69, 'sites': [8], 'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4},
 {'delta': 75, 'sites': [12], 'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4},
 {'delta': 81, 'sites': [16], 'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4},
 {'delta': 87, 'sites': [20], 'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4},
 {'delta': 93, 'sites': [24], 'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4},
 {'delta': 99, 'sites': [28], 'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4}]
DISPATCH_ERROR_MESSAGES=[('MUSIC_OK_MESSAGE', 544, b'Music ok.\x00'),
 ('MUSIC_DRIVER_ERROR_MESSAGE', 556, b'Music sound card error.\x00'),
 ('INVALID_MUSIC_DEVICE_MESSAGE', 580, b'Invalid Music device.\x00'),
 ('INVALID_MUSIC_FILE_MESSAGE', 604, b'Error playing MIDI file.\x00'),
 ('MUSIC_ERROR_MESSAGE_4', 632, b'TaskMan error.\x00'),
 ('MUSIC_ERROR_MESSAGE_5', 648, b'Could not detect FM chip.\x00'),
 ('UNKNOWN_MUSIC_ERROR_MESSAGE', 676, b'Unknown Music error code.\x00')]








FX11_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (169573,
                                                                                        1344,
                                                                                        '62716a2b7240c3055c7d531d038c13b4741eabb1742bdb8f8026775fb5fcd8c9'),
                                          'src/game/audio_backend_dispatch_29ebd.asm': (171405,
                                                                                        3683,
                                                                                        'ec61539e825a4c24b84aca4d86df1f8d19486d9fc3c9561b5ae4abdcae7bbbbe'),
                                          'src/game/audio_backend_query_28820.asm': (165616,
                                                                                     1297,
                                                                                     'a61ca742720570d253b85e6bf09bb4aa874f9ba752ae5e6652c70717a8f0fb6f'),
                                          'src/game/audio_backend_query_2b1d0.asm': (176288,
                                                                                     832,
                                                                                     'd74070f4a474d870d260e31a70b37d7b57dc65010157acc0714f444b2350c066'),
                                          'src/game/fx_operation_11.asm': (148168,
                                                                           208,
                                                                           '5d47c50bdc92df3e6a520540862855ee54a7b8f6a55004e0e3051f78c03d5b11')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (137813,
                                                                                        1344,
                                                                                        'f4bde3ea4ae4cdad26615ba9d5fbfd8b32e9ed915ac30f90fce6f155033ce2a9'),
                                          'src/game/audio_backend_dispatch_29ebd.asm': (139645,
                                                                                        3683,
                                                                                        '0c7d4febbc7f675eee6a5280e812460d2dc8631ed2a6d708280fb9cf28c325a6'),
                                          'src/game/audio_backend_query_28820.asm': (133856,
                                                                                     1297,
                                                                                     'c67f57eff4fa2073cd916a4636440396e143f3de0dff4998ce55a2b0fd40e53d'),
                                          'src/game/audio_backend_query_2b1d0.asm': (144528,
                                                                                     832,
                                                                                     'b1239c0719c2d48f25a84cd9a4ee71e66e21bef3881507c26fe80d75da45873e'),
                                          'src/game/fx_operation_11.asm': (116456,
                                                                           208,
                                                                           '8a171e9874c69fda651229a908a5f043ddb576408337da9db7ead2126e987884')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (169877,
                                                                                 1344,
                                                                                 '786db2aedca1c8a1682a7ad5a1d36210fb866a020ed2dcd0acf9e5aea9acfdef'),
                                   'src/game/audio_backend_dispatch_29ebd.asm': (171709,
                                                                                 3683,
                                                                                 '5be43fb97a2cf5ea37a064ffb912f08566dd4090a54a0d192864435ea5ffb2a2'),
                                   'src/game/audio_backend_query_28820.asm': (165920,
                                                                              1297,
                                                                              'da92b1d216ec7c6ad78fbcbddbeb5a0b0a15cd053e8a8ead05a399ddd0bb3c7c'),
                                   'src/game/audio_backend_query_2b1d0.asm': (176592,
                                                                              832,
                                                                              'f5ffab3d9686fa04f4608591dbcc76406d8a9cf32c8b459fa9354291f2ad3070'),
                                   'src/game/fx_operation_11.asm': (148536,
                                                                    208,
                                                                    'fdba5a47be27464f4ded06d37e089cb16ad126b5c18c6ccddb491ba695e28512')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (137845,
                                                                                 1344,
                                                                                 '4ff7c8858a039e46432d07512238ba027043dda50dfc04e92b43a1172fde733c'),
                                   'src/game/audio_backend_dispatch_29ebd.asm': (139677,
                                                                                 3683,
                                                                                 '864652091b742a761963a01095ad3ff53b8a965dc59da75c2765a6b1c9f2069b'),
                                   'src/game/audio_backend_query_28820.asm': (133888,
                                                                              1297,
                                                                              'b247deb01a58409a0b6a140ad07db5c6b1ef2db3cd6c9966d01c8dcda430baa9'),
                                   'src/game/audio_backend_query_2b1d0.asm': (144560,
                                                                              832,
                                                                              'ae1c1aa695f1daae1e86fb848ea765c497e6f48fc6194d5d8ef49b1bfbdf0c7a'),
                                   'src/game/fx_operation_11.asm': (116536,
                                                                    208,
                                                                    '7d7219ece32573cfcea7ab1315597c557a84f6b802a79b07456afceb2482cbf5')}}
FX11_CONTEXT_FIELDS={
'src/game/audio_backend_dispatch_29795.asm': [
    {'symbol': 'STATE_1F7C', 'target': 2, 'width': 2, 'delta': None, 'sites': [25]},
    {'symbol': 'STATE_1F8C', 'target': 2, 'width': 2, 'delta': None, 'sites': [32]},
    {'symbol': 'STATE_EC7AC', 'target': 2, 'width': 4, 'delta': None, 'sites': [44]},
    {'symbol': 'STATE_1F94', 'target': 2, 'width': 2, 'delta': None, 'sites': [57, 168, 195, 348, 459, 566, 686, 733]},
    {'symbol': 'STATE_1F88', 'target': 2, 'width': 2, 'delta': None, 'sites': [72]},
    {'symbol': 'CODE_29795', 'target': 1, 'width': 4, 'delta': 0, 'sites': [85]},
    {'symbol': 'STATE_1F98', 'target': 2, 'width': 2, 'delta': None, 'sites': [200, 571]},
    {'symbol': 'STATE_1FA0', 'target': 2, 'width': 2, 'delta': None, 'sites': [216, 591, 801]},
    {'symbol': 'STATE_1F9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [221, 596, 722, 772, 796]},
    {'symbol': 'STATE_1FB0', 'target': 2, 'width': 2, 'delta': None, 'sites': [239, 254, 618, 629]},
    {'symbol': 'STATE_1FA8', 'target': 2, 'width': 2, 'delta': None, 'sites': [279, 303]},
    {'symbol': 'STATE_1FA4', 'target': 2, 'width': 2, 'delta': None, 'sites': [289, 309, 321, 326]},
    {'symbol': 'STATE_1F84', 'target': 2, 'width': 2, 'delta': None, 'sites': [295]},
    {'symbol': 'STATE_1FB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [373, 405, 450, 511, 554, 639, 672, 869, 933, 965, 1005, 1033, 1071, 1219]},
    {'symbol': 'STATE_1F6C', 'target': 2, 'width': 2, 'delta': None, 'sites': [389, 431, 492, 653, 854, 914, 1024]},
    {'symbol': 'STATE_1FAC', 'target': 2, 'width': 2, 'delta': None, 'sites': [830, 837, 848, 859, 896]},
    {'symbol': 'STATE_EEBF4', 'target': 2, 'width': 4, 'delta': None, 'sites': [995]},
    {'symbol': 'STATE_EC7EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1306]},
    {'symbol': 'STATE_EC7ED', 'target': 2, 'width': 4, 'delta': None, 'sites': [1314]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 89, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 100, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 111, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 122, 'sites': [12]},
],
'src/game/audio_backend_dispatch_29ebd.asm': [
    {'symbol': 'CODE_29EBD', 'target': 1, 'width': 4, 'delta': 0, 'sites': [234]},
    {'symbol': 'STATE_EEBF4', 'target': 2, 'width': 4, 'delta': None, 'sites': [407, 2966]},
    {'symbol': 'STATE_1F6C', 'target': 2, 'width': 2, 'delta': None, 'sites': [483, 866, 1631, 2096, 2235, 2268, 2319]},
    {'symbol': 'STATE_1FB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [502, 539, 843, 885, 1667, 1692, 1779, 1927, 1965, 1986, 2007, 2019, 2029, 2254, 2280]},
    {'symbol': 'STATE_1F98', 'target': 2, 'width': 2, 'delta': None, 'sites': [786, 1805, 2451]},
    {'symbol': 'STATE_1F94', 'target': 2, 'width': 2, 'delta': None, 'sites': [800, 1797, 2292, 2446]},
    {'symbol': 'STATE_EC7EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [958, 1445, 1454]},
    {'symbol': 'STATE_EC7ED', 'target': 2, 'width': 4, 'delta': None, 'sites': [965, 1475]},
    {'symbol': 'STATE_1F68', 'target': 2, 'width': 2, 'delta': None, 'sites': [1024, 1074, 1226, 1341, 1349]},
    {'symbol': 'STATE_1F88', 'target': 2, 'width': 2, 'delta': None, 'sites': [1057]},
    {'symbol': 'STATE_EEBEC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1149, 1191, 1743, 2954]},
    {'symbol': 'STATE_1F64', 'target': 2, 'width': 2, 'delta': None, 'sites': [1244]},
    {'symbol': 'STATE_EEBF0', 'target': 2, 'width': 4, 'delta': None, 'sites': [1288, 1316, 1709, 1721, 1737, 2948]},
    {'symbol': 'STATE_EC9CC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1460]},
    {'symbol': 'STATE_EC9EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1466]},
    {'symbol': 'STATE_EC80D', 'target': 2, 'width': 4, 'delta': None, 'sites': [1484]},
    {'symbol': 'STATE_EC9AD', 'target': 2, 'width': 4, 'delta': None, 'sites': [1491]},
    {'symbol': 'STATE_ECA0D', 'target': 2, 'width': 4, 'delta': None, 'sites': [1499]},
    {'symbol': 'STATE_1F74', 'target': 2, 'width': 2, 'delta': None, 'sites': [1574, 1602, 2199]},
    {'symbol': 'STATE_1FB0', 'target': 2, 'width': 2, 'delta': None, 'sites': [1608, 2081]},
    {'symbol': 'STATE_1F90', 'target': 2, 'width': 2, 'delta': None, 'sites': [1654, 1758, 1846, 2412, 2441]},
    {'symbol': 'STATE_EEC00', 'target': 2, 'width': 4, 'delta': None, 'sites': [1749, 2972]},
    {'symbol': 'STATE_1F78', 'target': 2, 'width': 2, 'delta': None, 'sites': [1790, 2436]},
    {'symbol': 'STATE_1F9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [1812, 1841, 2456]},
    {'symbol': 'STATE_1FA0', 'target': 2, 'width': 2, 'delta': None, 'sites': [1820, 1836, 2461]},
    {'symbol': 'STATE_EEBFC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1875, 2039, 2428, 2978]},
    {'symbol': 'STATE_1F70', 'target': 2, 'width': 2, 'delta': None, 'sites': [2075, 2313, 2361]},
    {'symbol': 'STATE_EEBF8', 'target': 2, 'width': 4, 'delta': None, 'sites': [2086, 2960]},
    {'symbol': 'STATE_1F84', 'target': 2, 'width': 2, 'delta': None, 'sites': [2143]},
    {'symbol': 'STATE_EC7AC', 'target': 2, 'width': 4, 'delta': None, 'sites': [2162, 2477]},
    {'symbol': 'STATE_1F7C', 'target': 2, 'width': 2, 'delta': None, 'sites': [2168]},
    {'symbol': 'STATE_EEC0C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2522, 2594, 2913]},
    {'symbol': 'STATE_EEC10', 'target': 2, 'width': 4, 'delta': None, 'sites': [2585, 2602, 2907]},
    {'symbol': 'STATE_EED14', 'target': 2, 'width': 4, 'delta': None, 'sites': [2626, 2700, 3021, 3467]},
    {'symbol': 'STATE_EED18', 'target': 2, 'width': 4, 'delta': None, 'sites': [2631, 3026]},
    {'symbol': 'STATE_EED10', 'target': 2, 'width': 4, 'delta': None, 'sites': [2647, 3016, 3043, 3574]},
    {'symbol': 'STATE_EED0C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2652, 3011, 3048, 3556, 3569]},
    {'symbol': 'STATE_1FC8', 'target': 2, 'width': 2, 'delta': None, 'sites': [2670, 2682]},
    {'symbol': 'STATE_1FCC', 'target': 2, 'width': 2, 'delta': None, 'sites': [2727, 2822, 2849, 3111, 3167, 3198, 3334, 3519, 3547]},
    {'symbol': 'STATE_EED2C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2772, 2869, 3038]},
    {'symbol': 'STATE_EED30', 'target': 2, 'width': 4, 'delta': None, 'sites': [2878]},
    {'symbol': 'STATE_EEC18', 'target': 2, 'width': 4, 'delta': None, 'sites': [2919]},
    {'symbol': 'STATE_EEC14', 'target': 2, 'width': 4, 'delta': None, 'sites': [2925]},
    {'symbol': 'STATE_EEBE8', 'target': 2, 'width': 4, 'delta': None, 'sites': [2936]},
    {'symbol': 'STATE_EEBE4', 'target': 2, 'width': 4, 'delta': None, 'sites': [2942]},
    {'symbol': 'STATE_EEC08', 'target': 2, 'width': 4, 'delta': None, 'sites': [2984]},
    {'symbol': 'STATE_EEC04', 'target': 2, 'width': 4, 'delta': None, 'sites': [2990]},
    {'symbol': 'STATE_EED1C', 'target': 2, 'width': 4, 'delta': None, 'sites': [3002]},
    {'symbol': 'STATE_D8C', 'target': 2, 'width': 2, 'delta': None, 'sites': [3231]},
    {'symbol': 'STATE_D94', 'target': 2, 'width': 2, 'delta': None, 'sites': [3237]},
    {'symbol': 'STATE_D9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [3245, 3251]},
    {'symbol': 'STATE_1FB8', 'target': 2, 'width': 2, 'delta': None, 'sites': [3303, 3389, 3404]},
    {'symbol': 'STATE_1FBC', 'target': 2, 'width': 2, 'delta': None, 'sites': [3443, 3494, 3602, 3620, 3631, 3655, 3661, 3669]},
    {'symbol': 'STATE_1FC0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3456]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 126, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 136, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 183, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 193, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 193, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': 193, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': 238, 'sites': [24]},
    {'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4, 'delta': 255, 'sites': [28]},
    {'symbol': 'TABLE_TARGET_8', 'target': 1, 'width': 4, 'delta': 193, 'sites': [32]},
    {'symbol': 'TABLE_TARGET_9', 'target': 1, 'width': 4, 'delta': 296, 'sites': [36]},
],
'src/game/audio_backend_query_28820.asm': [
    {'symbol': 'CODE_28820', 'target': 1, 'width': 4, 'delta': 0, 'sites': [32, 53]},
    {'symbol': 'STATE_1F3C', 'target': 2, 'width': 2, 'delta': None, 'sites': [37, 216, 429, 663, 1150, 1222, 1290]},
    {'symbol': 'STATE_BB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [58]},
    {'symbol': 'STATE_BC4', 'target': 2, 'width': 2, 'delta': None, 'sites': [64]},
    {'symbol': 'STATE_BEC', 'target': 2, 'width': 2, 'delta': None, 'sites': [70]},
    {'symbol': 'STATE_C14', 'target': 2, 'width': 2, 'delta': None, 'sites': [76]},
    {'symbol': 'STATE_1F34', 'target': 2, 'width': 2, 'delta': None, 'sites': [189, 378, 404, 615, 672, 683, 690, 701, 1036, 1050, 1106, 1172, 1244]},
    {'symbol': 'STATE_1F20', 'target': 2, 'width': 2, 'delta': None, 'sites': [197, 245, 416, 495, 732]},
    {'symbol': 'STATE_1F24', 'target': 2, 'width': 2, 'delta': None, 'sites': [251, 304, 321, 737]},
    {'symbol': 'STATE_EC780', 'target': 2, 'width': 4, 'delta': None, 'sites': [257, 364, 371, 723, 1062]},
    {'symbol': 'STATE_EC78C', 'target': 2, 'width': 4, 'delta': None, 'sites': [265, 645, 718]},
    {'symbol': 'STATE_1F28', 'target': 2, 'width': 2, 'delta': None, 'sites': [273, 287, 1081, 1217]},
    {'symbol': 'STATE_EC77C', 'target': 2, 'width': 4, 'delta': None, 'sites': [281, 746]},
    {'symbol': 'STATE_EC784', 'target': 2, 'width': 4, 'delta': None, 'sites': [346, 763]},
    {'symbol': 'STATE_1F2C', 'target': 2, 'width': 2, 'delta': None, 'sites': [468, 610, 629, 788]},
    {'symbol': 'STATE_EC788', 'target': 2, 'width': 4, 'delta': None, 'sites': [474, 605, 794]},
    {'symbol': 'STATE_1F38', 'target': 2, 'width': 2, 'delta': None, 'sites': [1095, 1142, 1212, 1236, 1280]},
    {'symbol': 'STATE_1F30', 'target': 2, 'width': 2, 'delta': None, 'sites': [1116, 1131, 1199, 1254, 1269]},
    {'symbol': 'CODE_2894C', 'target': 1, 'width': 4, 'delta': 300, 'sites': [1184]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 36, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 36, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 57, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 63, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 69, 'sites': [16]},
],
'src/game/audio_backend_query_2b1d0.asm': [
    {'symbol': 'CODE_2B1D0', 'target': 1, 'width': 4, 'delta': 0, 'sites': [32, 53]},
    {'symbol': 'STATE_1FE4', 'target': 2, 'width': 2, 'delta': None, 'sites': [37, 116, 482, 682, 764, 825]},
    {'symbol': 'STATE_DBC', 'target': 2, 'width': 2, 'delta': None, 'sites': [58]},
    {'symbol': 'STATE_DC8', 'target': 2, 'width': 2, 'delta': None, 'sites': [64]},
    {'symbol': 'STATE_DEC', 'target': 2, 'width': 2, 'delta': None, 'sites': [70]},
    {'symbol': 'STATE_E14', 'target': 2, 'width': 2, 'delta': None, 'sites': [76]},
    {'symbol': 'STATE_1FDC', 'target': 2, 'width': 2, 'delta': None, 'sites': [89, 207, 443, 492, 503, 510, 521, 579, 594, 651, 714, 792]},
    {'symbol': 'STATE_1FD0', 'target': 2, 'width': 2, 'delta': None, 'sites': [97, 147, 305, 341, 357, 572]},
    {'symbol': 'STATE_EF1C0', 'target': 2, 'width': 4, 'delta': None, 'sites': [153, 429, 436, 536, 551, 606]},
    {'symbol': 'STATE_EF1C8', 'target': 2, 'width': 4, 'delta': None, 'sites': [159, 464, 557]},
    {'symbol': 'STATE_EF1C4', 'target': 2, 'width': 4, 'delta': None, 'sites': [167, 363, 371]},
    {'symbol': 'STATE_1FD4', 'target': 2, 'width': 2, 'delta': None, 'sites': [175, 189, 625, 752]},
    {'symbol': 'STATE_EF1BC', 'target': 2, 'width': 4, 'delta': None, 'sites': [183, 566]},
    {'symbol': 'STATE_EF1CC', 'target': 2, 'width': 4, 'delta': None, 'sites': [218, 319, 542]},
    {'symbol': 'STATE_EEFBC', 'target': 2, 'width': 4, 'delta': None, 'sites': [230]},
    {'symbol': 'STATE_EEFB2', 'target': 2, 'width': 4, 'delta': None, 'sites': [247]},
    {'symbol': 'STATE_EEFB4', 'target': 2, 'width': 4, 'delta': None, 'sites': [256]},
    {'symbol': 'STATE_EEFB6', 'target': 2, 'width': 4, 'delta': None, 'sites': [265]},
    {'symbol': 'STATE_EEFB8', 'target': 2, 'width': 4, 'delta': None, 'sites': [274]},
    {'symbol': 'STATE_EEFBA', 'target': 2, 'width': 4, 'delta': None, 'sites': [283, 336]},
    {'symbol': 'STATE_1FE0', 'target': 2, 'width': 2, 'delta': None, 'sites': [640, 674, 758, 784, 815]},
    {'symbol': 'STATE_1FD8', 'target': 2, 'width': 2, 'delta': None, 'sites': [661, 741, 802]},
    {'symbol': 'CODE_2B2FC', 'target': 1, 'width': 4, 'delta': 300, 'sites': [729]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 36, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 36, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 57, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 63, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 69, 'sites': [16]},
],
'src/game/fx_operation_11.asm': [
    {'symbol': 'FX_DEVICE', 'target': 2, 'width': 2, 'delta': None, 'sites': [39]},
    {'symbol': 'FX_OPERATION_11_TABLE', 'target': 1, 'width': 4, 'delta': 0, 'sites': [56]},
    {'symbol': 'FX_ERROR', 'target': 2, 'width': 2, 'delta': None, 'sites': [85, 116, 147, 178, 190]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 60, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 60, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 126, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 188, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 188, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': 95, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': 60, 'sites': [24]},
    {'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4, 'delta': 157, 'sites': [28]},
],
}
FX11_INTERIORS={'FUNCTION_29977': 482, 'FUNCTION_2A9AC': 2799, 'FUNCTION_288D8': 184, 'FUNCTION_2B224': 84}
FX11_TARGET_SOURCES={'FUNCTION_29977': 'src/game/audio_backend_dispatch_29795.asm', 'FUNCTION_2A9AC': 'src/game/audio_backend_dispatch_29ebd.asm', 'FUNCTION_288D8': 'src/game/audio_backend_query_28820.asm', 'FUNCTION_2B224': 'src/game/audio_backend_query_2b1d0.asm'}

def require_fx11_editions(row):
    editions=row.get('editions',[])
    keys=[(e.get('version'),e.get('name')) for e in editions]
    if (type(row.get('size')) is not int or row['size']!=208 or len(keys)!=4 or
            len(set(keys))!=4 or set(keys)!=set(FX11_ANCHORS) or
            any(type(e.get('size',row['size'])) is not int or e.get('size',row['size'])!=208 for e in editions)):
        raise ValueError('FX11 requires four unique complete 208-byte editions')


def fx11_context(blob,manifest,version,name,start):
    key=version,name;identity=TARGETS.get(key)
    if identity is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:
        raise ValueError('FX11 requires a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('FX11 manifest identity differs')
    layout,pages,data_at=parse(blob);bound=min(layout.code_size,len(blob)-data_at);starts={}
    for source,(at,size,digest) in FX11_ANCHORS[key].items():
        matches=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(matches)!=1:raise ValueError('FX11 requires unique full contexts')
        p,a=matches[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=data_at+at or not 0<=at<=bound-size:
            raise ValueError('Sliced or displaced FX11 context')
        code=blob[data_at+at:data_at+at+size]
        if hashlib.sha256(code).hexdigest()!=digest:raise ValueError('Complete FX11 context bytes differ')
        expected={}
        for field in FX11_CONTEXT_FIELDS[source]:
            for site in field['sites']:
                target=int.from_bytes(code[site:site+4],'little');obj=field['target'];width=field['width']
                limit=layout.code_size if obj==1 else layout.data_size
                if not 0<=target<=limit-4 or (width==2 and target>0xffff):raise ValueError('FX11 context target outside object')
                expected[site]=(obj,target,width)
        require_canonical_page_fixups(pages,at,size,expected);starts[source]=at
    if starts['src/game/fx_operation_11.asm']!=start:raise ValueError('Displaced FX11 public')
    heap=heap_tail_targets(blob,manifest,version,name)
    device=heap['HEAP_LAST_REGION']+20
    data_start=data_at+layout.code_pages*4096;stored=(layout.data_pages-1)*4096+layout.final_page_size
    if device%4 or not 0<=device<=min(stored,layout.data_size,0x10000)-4 or blob[data_start+device:data_start+device+4]!=bytes.fromhex('ffffffff'):
        raise ValueError('FX device is not the aligned initialized DATA slot')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+device,4)
    error=device+4
    if not 0<=error<=min(stored,layout.data_size,0x10000)-4 or blob[data_start+error:data_start+error+4]!=bytes(4):
        raise ValueError('FX error is not the initialized adjacent DATA slot')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+error,4)
    targets={'FX_DEVICE':device,'FX_ERROR':error}
    for define,delta in FX11_INTERIORS.items():
        parent=FX11_TARGET_SOURCES[define]
        targets[define]=starts[parent]+delta
    return targets


def fx11_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import Fx11Fragment,FX11_PUBLIC,FX11_TEMPLATE,FX11_BINDINGS
    entry=REPLACEMENTS['src/game/fx_operation_11.asm']
    if (type(fragment) is not Fx11Fragment or fragment.data!=FX11_TEMPLATE or fragment.bindings!=FX11_BINDINGS or
            fragment.internal_targets!=Fx11Fragment.internal_targets or entry.get('symbol')!=FX11_PUBLIC or entry.get('size')!=208 or
            entry.get('entry_offset')!=32 or entry.get('data_ranges')!=[[0,32]] or entry.get('kind','code')!='code' or defines.get('CODE_BASE')!=start):
        raise ValueError('Wrong complete FX11 fragment or attribution')
    if row['source']!='fx_operation_11' or row['size']!=208 or edition.get('size',208)!=208 or edition.get('fields',row['fields'])!=FX11_CONTEXT_FIELDS['src/game/fx_operation_11.asm']:
        raise ValueError('Wrong complete FX11 relocation layout')
    manifest=game_manifest()
    targets=fx11_context(blob,manifest,version,name,start);expected={};absolute=[];relative=[]
    for b in fragment.bindings:
        target=targets[b.define]
        if b.kind=='rel32':
            if edition.get('calls',{}).get(b.define)!=target-start or defines.get(b.define)!=target-start:raise ValueError('Wrong FX11 native call')
            relative.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,code_offset=target,interior_offset=FX11_INTERIORS[b.define]))
        else:
            if edition.get('values',{}).get(b.define)!=target or (b.define in defines and defines[b.define]!=target):raise ValueError('Wrong FX11 device target')
            defines[b.define]=target;expected[b.offset]=(2,target,2)
            absolute.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,target_object=2,target_offset=target,record_width=2))
    for site,delta in fragment.internal_targets:
        expected[site]=(1,start+delta,4)
        absolute.append(dict(offset=site,symbol='CODE_BASE',target_source='src/game/fx_operation_11.asm',target_object=1,target_offset=start+delta,record_width=4,internal=True))
    if 'FX_OPERATION_11_TABLE' in defines and defines['FX_OPERATION_11_TABLE']!=start:raise ValueError('Wrong FX11 table base')
    defines['FX_OPERATION_11_TABLE']=start
    _,pages,_=parse(blob);require_canonical_page_fixups(pages,start,208,expected)
    return expected,absolute,relative



FX05_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (169573,
                                                                                        1344,
                                                                                        '62716a2b7240c3055c7d531d038c13b4741eabb1742bdb8f8026775fb5fcd8c9'),
                                          'src/game/audio_backend_query_28820.asm': (165616,
                                                                                     1297,
                                                                                     'a61ca742720570d253b85e6bf09bb4aa874f9ba752ae5e6652c70717a8f0fb6f'),
                                          'src/game/fx_operation_05.asm': (147128,
                                                                           140,
                                                                           'a4de24147c83288ec7511ad544040f3e2308bd7d3ea12a7dcf218179da651cdf')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (137813,
                                                                                        1344,
                                                                                        'f4bde3ea4ae4cdad26615ba9d5fbfd8b32e9ed915ac30f90fce6f155033ce2a9'),
                                          'src/game/audio_backend_query_28820.asm': (133856,
                                                                                     1297,
                                                                                     'c67f57eff4fa2073cd916a4636440396e143f3de0dff4998ce55a2b0fd40e53d'),
                                          'src/game/fx_operation_05.asm': (115416,
                                                                           140,
                                                                           '4a503b99f0fa6e511f0d87ca633c7228f18a6b2ba023b8077daead371cb6e85c')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (169877,
                                                                                 1344,
                                                                                 '786db2aedca1c8a1682a7ad5a1d36210fb866a020ed2dcd0acf9e5aea9acfdef'),
                                   'src/game/audio_backend_query_28820.asm': (165920,
                                                                              1297,
                                                                              'da92b1d216ec7c6ad78fbcbddbeb5a0b0a15cd053e8a8ead05a399ddd0bb3c7c'),
                                   'src/game/fx_operation_05.asm': (147496,
                                                                    140,
                                                                    'ef4ef21ac88def9a172195e41a80f67f2658a4463d78b88a675e4648f943fe27')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (137845,
                                                                                 1344,
                                                                                 '4ff7c8858a039e46432d07512238ba027043dda50dfc04e92b43a1172fde733c'),
                                   'src/game/audio_backend_query_28820.asm': (133888,
                                                                              1297,
                                                                              'b247deb01a58409a0b6a140ad07db5c6b1ef2db3cd6c9966d01c8dcda430baa9'),
                                   'src/game/fx_operation_05.asm': (115496,
                                                                    140,
                                                                    '89a02f7a5f02f215841daae382fe8538e56be1ce570b8febe3e28d8b857044a9')}}
FX05_CONTEXT_FIELDS={
'src/game/audio_backend_dispatch_29795.asm': [
    {'symbol': 'STATE_1F7C', 'target': 2, 'width': 2, 'delta': None, 'sites': [25]},
    {'symbol': 'STATE_1F8C', 'target': 2, 'width': 2, 'delta': None, 'sites': [32]},
    {'symbol': 'STATE_EC7AC', 'target': 2, 'width': 4, 'delta': None, 'sites': [44]},
    {'symbol': 'STATE_1F94', 'target': 2, 'width': 2, 'delta': None, 'sites': [57, 168, 195, 348, 459, 566, 686, 733]},
    {'symbol': 'STATE_1F88', 'target': 2, 'width': 2, 'delta': None, 'sites': [72]},
    {'symbol': 'CODE_29795', 'target': 1, 'width': 4, 'delta': 0, 'sites': [85]},
    {'symbol': 'STATE_1F98', 'target': 2, 'width': 2, 'delta': None, 'sites': [200, 571]},
    {'symbol': 'STATE_1FA0', 'target': 2, 'width': 2, 'delta': None, 'sites': [216, 591, 801]},
    {'symbol': 'STATE_1F9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [221, 596, 722, 772, 796]},
    {'symbol': 'STATE_1FB0', 'target': 2, 'width': 2, 'delta': None, 'sites': [239, 254, 618, 629]},
    {'symbol': 'STATE_1FA8', 'target': 2, 'width': 2, 'delta': None, 'sites': [279, 303]},
    {'symbol': 'STATE_1FA4', 'target': 2, 'width': 2, 'delta': None, 'sites': [289, 309, 321, 326]},
    {'symbol': 'STATE_1F84', 'target': 2, 'width': 2, 'delta': None, 'sites': [295]},
    {'symbol': 'STATE_1FB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [373, 405, 450, 511, 554, 639, 672, 869, 933, 965, 1005, 1033, 1071, 1219]},
    {'symbol': 'STATE_1F6C', 'target': 2, 'width': 2, 'delta': None, 'sites': [389, 431, 492, 653, 854, 914, 1024]},
    {'symbol': 'STATE_1FAC', 'target': 2, 'width': 2, 'delta': None, 'sites': [830, 837, 848, 859, 896]},
    {'symbol': 'STATE_EEBF4', 'target': 2, 'width': 4, 'delta': None, 'sites': [995]},
    {'symbol': 'STATE_EC7EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1306]},
    {'symbol': 'STATE_EC7ED', 'target': 2, 'width': 4, 'delta': None, 'sites': [1314]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 89, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 100, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 111, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 122, 'sites': [12]},
],
'src/game/audio_backend_query_28820.asm': [
    {'symbol': 'CODE_28820', 'target': 1, 'width': 4, 'delta': 0, 'sites': [32, 53]},
    {'symbol': 'STATE_1F3C', 'target': 2, 'width': 2, 'delta': None, 'sites': [37, 216, 429, 663, 1150, 1222, 1290]},
    {'symbol': 'STATE_BB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [58]},
    {'symbol': 'STATE_BC4', 'target': 2, 'width': 2, 'delta': None, 'sites': [64]},
    {'symbol': 'STATE_BEC', 'target': 2, 'width': 2, 'delta': None, 'sites': [70]},
    {'symbol': 'STATE_C14', 'target': 2, 'width': 2, 'delta': None, 'sites': [76]},
    {'symbol': 'STATE_1F34', 'target': 2, 'width': 2, 'delta': None, 'sites': [189, 378, 404, 615, 672, 683, 690, 701, 1036, 1050, 1106, 1172, 1244]},
    {'symbol': 'STATE_1F20', 'target': 2, 'width': 2, 'delta': None, 'sites': [197, 245, 416, 495, 732]},
    {'symbol': 'STATE_1F24', 'target': 2, 'width': 2, 'delta': None, 'sites': [251, 304, 321, 737]},
    {'symbol': 'STATE_EC780', 'target': 2, 'width': 4, 'delta': None, 'sites': [257, 364, 371, 723, 1062]},
    {'symbol': 'STATE_EC78C', 'target': 2, 'width': 4, 'delta': None, 'sites': [265, 645, 718]},
    {'symbol': 'STATE_1F28', 'target': 2, 'width': 2, 'delta': None, 'sites': [273, 287, 1081, 1217]},
    {'symbol': 'STATE_EC77C', 'target': 2, 'width': 4, 'delta': None, 'sites': [281, 746]},
    {'symbol': 'STATE_EC784', 'target': 2, 'width': 4, 'delta': None, 'sites': [346, 763]},
    {'symbol': 'STATE_1F2C', 'target': 2, 'width': 2, 'delta': None, 'sites': [468, 610, 629, 788]},
    {'symbol': 'STATE_EC788', 'target': 2, 'width': 4, 'delta': None, 'sites': [474, 605, 794]},
    {'symbol': 'STATE_1F38', 'target': 2, 'width': 2, 'delta': None, 'sites': [1095, 1142, 1212, 1236, 1280]},
    {'symbol': 'STATE_1F30', 'target': 2, 'width': 2, 'delta': None, 'sites': [1116, 1131, 1199, 1254, 1269]},
    {'symbol': 'CODE_2894C', 'target': 1, 'width': 4, 'delta': 300, 'sites': [1184]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 36, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 36, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 57, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 63, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 69, 'sites': [16]},
],
'src/game/fx_operation_05.asm': [
    {'symbol': 'FX_DEVICE', 'target': 2, 'width': 2, 'delta': None, 'sites': [38]},
    {'symbol': 'FX_OPERATION_05_TABLE', 'target': 1, 'width': 4, 'delta': 0, 'sites': [53]},
    {'symbol': 'FX_ERROR', 'target': 2, 'width': 2, 'delta': None, 'sites': [81, 112, 131]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 57, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 57, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 88, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 119, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 119, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': 135, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': 57, 'sites': [24]},
    {'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4, 'delta': 135, 'sites': [28]},
],
}
FX05_INTERIORS={'FUNCTION_29B90': 1019, 'FUNCTION_289A8': 392}
FX05_TARGET_SOURCES={'FUNCTION_29B90': 'src/game/audio_backend_dispatch_29795.asm', 'FUNCTION_289A8': 'src/game/audio_backend_query_28820.asm'}

def require_fx05_editions(row):
    editions=row.get('editions',[])
    keys=[(e.get('version'),e.get('name')) for e in editions]
    if (type(row.get('size')) is not int or row['size']!=140 or len(keys)!=4 or
            len(set(keys))!=4 or set(keys)!=set(FX05_ANCHORS) or
            any(type(e.get('size',row['size'])) is not int or e.get('size',row['size'])!=140 for e in editions)):
        raise ValueError('FX05 requires four unique complete 140-byte editions')


def fx05_context(blob,manifest,version,name,start):
    key=version,name;identity=TARGETS.get(key)
    if identity is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:
        raise ValueError('FX05 requires a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('FX05 manifest identity differs')
    layout,pages,data_at=parse(blob);bound=min(layout.code_size,len(blob)-data_at);starts={}
    for source,(at,size,digest) in FX05_ANCHORS[key].items():
        matches=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(matches)!=1:raise ValueError('FX05 requires unique full contexts')
        p,a=matches[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=data_at+at or not 0<=at<=bound-size:
            raise ValueError('Sliced or displaced FX05 context')
        code=blob[data_at+at:data_at+at+size]
        if hashlib.sha256(code).hexdigest()!=digest:raise ValueError('Complete FX05 context bytes differ')
        expected={}
        for field in FX05_CONTEXT_FIELDS[source]:
            for site in field['sites']:
                target=int.from_bytes(code[site:site+4],'little');obj=field['target'];width=field['width']
                limit=layout.code_size if obj==1 else layout.data_size
                if not 0<=target<=limit-4 or (width==2 and target>0xffff):raise ValueError('FX05 context target outside object')
                expected[site]=(obj,target,width)
        require_canonical_page_fixups(pages,at,size,expected);starts[source]=at
    if starts['src/game/fx_operation_05.asm']!=start:raise ValueError('Displaced FX05 public')
    heap=heap_tail_targets(blob,manifest,version,name)
    device=heap['HEAP_LAST_REGION']+20
    data_start=data_at+layout.code_pages*4096;stored=(layout.data_pages-1)*4096+layout.final_page_size
    if device%4 or not 0<=device<=min(stored,layout.data_size,0x10000)-4 or blob[data_start+device:data_start+device+4]!=bytes.fromhex('ffffffff'):
        raise ValueError('FX device is not the aligned initialized DATA slot')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+device,4)
    error=device+4
    if not 0<=error<=min(stored,layout.data_size,0x10000)-4 or blob[data_start+error:data_start+error+4]!=bytes(4):
        raise ValueError('FX error is not the initialized adjacent DATA slot')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+error,4)
    targets={'FX_DEVICE':device,'FX_ERROR':error}
    for define,delta in FX05_INTERIORS.items():
        parent=FX05_TARGET_SOURCES[define]
        targets[define]=starts[parent]+delta
    return targets


def fx05_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import Fx05Fragment,FX05_PUBLIC,FX05_TEMPLATE,FX05_BINDINGS
    entry=REPLACEMENTS['src/game/fx_operation_05.asm']
    if (type(fragment) is not Fx05Fragment or fragment.data!=FX05_TEMPLATE or fragment.bindings!=FX05_BINDINGS or
            fragment.internal_targets!=Fx05Fragment.internal_targets or entry.get('symbol')!=FX05_PUBLIC or entry.get('size')!=140 or
            entry.get('entry_offset')!=32 or entry.get('data_ranges')!=[[0,32]] or entry.get('kind','code')!='code' or defines.get('CODE_BASE')!=start):
        raise ValueError('Wrong complete FX05 fragment or attribution')
    if row['source']!='fx_operation_05' or row['size']!=140 or edition.get('size',140)!=140 or edition.get('fields',row['fields'])!=FX05_CONTEXT_FIELDS['src/game/fx_operation_05.asm']:
        raise ValueError('Wrong complete FX05 relocation layout')
    manifest=game_manifest()
    targets=fx05_context(blob,manifest,version,name,start);expected={};absolute=[];relative=[]
    for b in fragment.bindings:
        target=targets[b.define]
        if b.kind=='rel32':
            if edition.get('calls',{}).get(b.define)!=target-start or defines.get(b.define)!=target-start:raise ValueError('Wrong FX05 native call')
            relative.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,code_offset=target,interior_offset=FX05_INTERIORS[b.define]))
        else:
            if edition.get('values',{}).get(b.define)!=target or (b.define in defines and defines[b.define]!=target):raise ValueError('Wrong FX05 device target')
            defines[b.define]=target;expected[b.offset]=(2,target,2)
            absolute.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,target_object=2,target_offset=target,record_width=2))
    for site,delta in fragment.internal_targets:
        expected[site]=(1,start+delta,4)
        absolute.append(dict(offset=site,symbol='CODE_BASE',target_source='src/game/fx_operation_05.asm',target_object=1,target_offset=start+delta,record_width=4,internal=True))
    if 'FX_OPERATION_05_TABLE' in defines and defines['FX_OPERATION_05_TABLE']!=start:raise ValueError('Wrong FX05 table base')
    defines['FX_OPERATION_05_TABLE']=start
    _,pages,_=parse(blob);require_canonical_page_fixups(pages,start,140,expected)
    return expected,absolute,relative



FX04_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/audio_backend_26954.asm': (157732,
                                                                               4608,
                                                                               '2ead5cc23d4d3ea3555efb39e1482171d5c7c4cb1a11cb2b44396fddd4a06038'),
                                          'src/game/audio_backend_dispatch_29ebd.asm': (171405,
                                                                                        3683,
                                                                                        'ec61539e825a4c24b84aca4d86df1f8d19486d9fc3c9561b5ae4abdcae7bbbbe'),
                                          'src/game/audio_backend_query_28820.asm': (165616,
                                                                                     1297,
                                                                                     'a61ca742720570d253b85e6bf09bb4aa874f9ba752ae5e6652c70717a8f0fb6f'),
                                          'src/game/fx_operation_04.asm': (147048,
                                                                           80,
                                                                           'ebc333153392795631624fc1569ca4da546b599389d83bbc24fee9bc161958cb')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/audio_backend_26954.asm': (125972,
                                                                               4608,
                                                                               'd56abd08f6bc97e579b2d9bb760ee3dfd6b4d347b99fb43d038e3f2f96b0093a'),
                                          'src/game/audio_backend_dispatch_29ebd.asm': (139645,
                                                                                        3683,
                                                                                        '0c7d4febbc7f675eee6a5280e812460d2dc8631ed2a6d708280fb9cf28c325a6'),
                                          'src/game/audio_backend_query_28820.asm': (133856,
                                                                                     1297,
                                                                                     'c67f57eff4fa2073cd916a4636440396e143f3de0dff4998ce55a2b0fd40e53d'),
                                          'src/game/fx_operation_04.asm': (115336,
                                                                           80,
                                                                           '1b43f95361c3ad6e4356257594c0e8c32db32dd57259c881b12009727a88ee00')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/audio_backend_26954.asm': (158036,
                                                                        4608,
                                                                        '087d464081b7c97785edba33a5c2e9171190cd11493850bd229016ff8f4ac99e'),
                                   'src/game/audio_backend_dispatch_29ebd.asm': (171709,
                                                                                 3683,
                                                                                 '5be43fb97a2cf5ea37a064ffb912f08566dd4090a54a0d192864435ea5ffb2a2'),
                                   'src/game/audio_backend_query_28820.asm': (165920,
                                                                              1297,
                                                                              'da92b1d216ec7c6ad78fbcbddbeb5a0b0a15cd053e8a8ead05a399ddd0bb3c7c'),
                                   'src/game/fx_operation_04.asm': (147416,
                                                                    80,
                                                                    '039aa446df380ce38c786c1a2e5dae4c84ae00475749faee3f63180f71f1bdd9')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/audio_backend_26954.asm': (126004,
                                                                        4608,
                                                                        'd7c0be604ee9f8f13406840826e0bdf41ea80960e5852f9321dda7b157ed7e7c'),
                                   'src/game/audio_backend_dispatch_29ebd.asm': (139677,
                                                                                 3683,
                                                                                 '864652091b742a761963a01095ad3ff53b8a965dc59da75c2765a6b1c9f2069b'),
                                   'src/game/audio_backend_query_28820.asm': (133888,
                                                                              1297,
                                                                              'b247deb01a58409a0b6a140ad07db5c6b1ef2db3cd6c9966d01c8dcda430baa9'),
                                   'src/game/fx_operation_04.asm': (115416,
                                                                    80,
                                                                    '51d2c9d470f8c6aaaa8d1f1abeb248b0a60dbfe91c059e9c23d3d98457bd0e03')}}
FX04_CONTEXT_FIELDS={
'src/game/audio_backend_26954.asm': [
    {'symbol': 'STATE_1EA0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3, 43, 1011, 1758, 3735, 3814, 3998, 4311, 4548]},
    {'symbol': 'AUDIO_IRQ_MASKS', 'target': 1, 'width': 4, 'delta': -356, 'sites': [24, 50, 1018, 1775]},
    {'symbol': 'STATE_EC738', 'target': 2, 'width': 4, 'delta': None, 'sites': [89, 214, 597, 1419, 1806, 4212]},
    {'symbol': 'STATE_1E98', 'target': 2, 'width': 2, 'delta': None, 'sites': [101, 113, 129, 163, 303, 326, 372, 517, 945, 957, 3796]},
    {'symbol': 'STATE_EC74E', 'target': 2, 'width': 4, 'delta': None, 'sites': [145, 3742, 4005, 4372, 4555]},
    {'symbol': 'STATE_EC74A', 'target': 2, 'width': 4, 'delta': None, 'sites': [150, 3748, 4011, 4358, 4561]},
    {'symbol': 'STATE_1EB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [174, 225, 1811]},
    {'symbol': 'STATE_EC73C', 'target': 2, 'width': 4, 'delta': None, 'sites': [180, 194, 208, 1175, 1279]},
    {'symbol': 'STATE_EC744', 'target': 2, 'width': 4, 'delta': None, 'sites': [188, 1191]},
    {'symbol': 'STATE_EC740', 'target': 2, 'width': 4, 'delta': None, 'sites': [203, 1083, 1169, 1714, 3776, 4039, 4168, 4460, 4587]},
    {'symbol': 'STATE_EC72C', 'target': 2, 'width': 4, 'delta': None, 'sites': [236, 245, 1768, 3961, 4162, 4593]},
    {'symbol': 'STATE_1EE0', 'target': 2, 'width': 2, 'delta': None, 'sites': [276, 352, 424, 550, 1127, 1155, 1224, 1260, 2077, 2244, 2413, 2580, 3284, 3394, 3619, 3692, 3881, 4258, 4296, 4338, 4395]},
    {'symbol': 'STATE_1E9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [572, 862, 3805, 3860]},
    {'symbol': 'AUDIO_BACKEND_CAPABILITIES', 'target': 1, 'width': 4, 'delta': -308, 'sites': [586]},
    {'symbol': 'STATE_1EBC', 'target': 2, 'width': 2, 'delta': None, 'sites': [613, 629, 651, 664, 716, 929, 1437]},
    {'symbol': 'STATE_1EC0', 'target': 2, 'width': 2, 'delta': None, 'sites': [723, 730, 762, 772, 777, 790, 811, 845, 990, 1430]},
    {'symbol': 'STATE_1EC1', 'target': 2, 'width': 2, 'delta': None, 'sites': [805]},
    {'symbol': 'AUDIO_FORMAT_CAPABILITIES', 'target': 1, 'width': 4, 'delta': -300, 'sites': [878, 905, 3900, 3928]},
    {'symbol': 'BYTES_PER_AUDIO_FRAME', 'target': 1, 'width': 4, 'delta': -324, 'sites': [918]},
    {'symbol': 'STATE_1EB8', 'target': 2, 'width': 2, 'delta': None, 'sites': [924, 1101, 1234, 1285, 1300, 1521, 1579]},
    {'symbol': 'STATE_1EC4', 'target': 2, 'width': 2, 'delta': None, 'sites': [1037, 1363, 1465, 1488, 1549, 1573, 1675, 4419]},
    {'symbol': 'STATE_EC734', 'target': 2, 'width': 4, 'delta': None, 'sites': [1077, 1205, 1369, 1494, 1639, 1661, 1709, 3768, 4031, 4151, 4454, 4581]},
    {'symbol': 'STATE_1EA8', 'target': 2, 'width': 2, 'delta': None, 'sites': [1109, 1242, 3832, 4235]},
    {'symbol': 'STATE_1EA4', 'target': 2, 'width': 2, 'delta': None, 'sites': [1116, 1249, 3823, 4273]},
    {'symbol': 'STATE_EC730', 'target': 2, 'width': 4, 'delta': None, 'sites': [1181]},
    {'symbol': 'STATE_1EC8', 'target': 2, 'width': 2, 'delta': None, 'sites': [1869, 1879, 1895, 1905, 1951, 1963, 2002, 2014, 2026, 2040, 2152, 2164, 2178, 2196, 2208, 2220, 2287, 2299, 2338, 2350, 2362, 2376, 2488, 2500, 2514, 2532, 2544, 2556, 2600, 2628, 2659, 2740, 2752, 2771, 2783, 2795, 2812, 2870, 2889, 2907, 2919, 2937, 2992, 3004, 3023, 3035, 3047, 3064, 3122, 3141, 3159, 3171, 3189]},
    {'symbol': 'STATE_1ECC', 'target': 2, 'width': 2, 'delta': None, 'sites': [1923, 2110, 2259, 2446, 2634, 2653, 2668, 2715, 2844, 2967, 3096, 4077, 4474]},
    {'symbol': 'CODE_26824', 'target': 1, 'width': 4, 'delta': -304, 'sites': [2684]},
    {'symbol': 'STATE_1ED8', 'target': 2, 'width': 2, 'delta': None, 'sites': [2763, 2800, 2881, 2900, 4111, 4128, 4504, 4517]},
    {'symbol': 'STATE_1EDC', 'target': 2, 'width': 2, 'delta': None, 'sites': [2823, 2930, 4143, 4533]},
    {'symbol': 'STATE_1ED0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3015, 3052, 3133, 3152]},
    {'symbol': 'STATE_1ED4', 'target': 2, 'width': 2, 'delta': None, 'sites': [3075, 3182]},
    {'symbol': 'STATE_AD0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3257]},
    {'symbol': 'STATE_14A0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3371, 3551]},
    {'symbol': 'STATE_AD8', 'target': 2, 'width': 2, 'delta': None, 'sites': [3467, 3592]},
    {'symbol': 'STATE_ADC', 'target': 2, 'width': 2, 'delta': None, 'sites': [3490, 3507, 3528, 3571]},
    {'symbol': 'STATE_1EB0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3712, 3787, 3975, 4050, 4390, 4599]},
    {'symbol': 'AUDIO_IRQ_VECTORS', 'target': 1, 'width': 4, 'delta': -388, 'sites': [3755, 4018, 4318, 4568]},
    {'symbol': 'STATE_1EAC', 'target': 2, 'width': 2, 'delta': None, 'sites': [3841]},
    {'symbol': 'CODE_2699C', 'target': 1, 'width': 4, 'delta': 72, 'sites': [4365]},
],
'src/game/audio_backend_dispatch_29ebd.asm': [
    {'symbol': 'CODE_29EBD', 'target': 1, 'width': 4, 'delta': 0, 'sites': [234]},
    {'symbol': 'STATE_EEBF4', 'target': 2, 'width': 4, 'delta': None, 'sites': [407, 2966]},
    {'symbol': 'STATE_1F6C', 'target': 2, 'width': 2, 'delta': None, 'sites': [483, 866, 1631, 2096, 2235, 2268, 2319]},
    {'symbol': 'STATE_1FB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [502, 539, 843, 885, 1667, 1692, 1779, 1927, 1965, 1986, 2007, 2019, 2029, 2254, 2280]},
    {'symbol': 'STATE_1F98', 'target': 2, 'width': 2, 'delta': None, 'sites': [786, 1805, 2451]},
    {'symbol': 'STATE_1F94', 'target': 2, 'width': 2, 'delta': None, 'sites': [800, 1797, 2292, 2446]},
    {'symbol': 'STATE_EC7EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [958, 1445, 1454]},
    {'symbol': 'STATE_EC7ED', 'target': 2, 'width': 4, 'delta': None, 'sites': [965, 1475]},
    {'symbol': 'STATE_1F68', 'target': 2, 'width': 2, 'delta': None, 'sites': [1024, 1074, 1226, 1341, 1349]},
    {'symbol': 'STATE_1F88', 'target': 2, 'width': 2, 'delta': None, 'sites': [1057]},
    {'symbol': 'STATE_EEBEC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1149, 1191, 1743, 2954]},
    {'symbol': 'STATE_1F64', 'target': 2, 'width': 2, 'delta': None, 'sites': [1244]},
    {'symbol': 'STATE_EEBF0', 'target': 2, 'width': 4, 'delta': None, 'sites': [1288, 1316, 1709, 1721, 1737, 2948]},
    {'symbol': 'STATE_EC9CC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1460]},
    {'symbol': 'STATE_EC9EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1466]},
    {'symbol': 'STATE_EC80D', 'target': 2, 'width': 4, 'delta': None, 'sites': [1484]},
    {'symbol': 'STATE_EC9AD', 'target': 2, 'width': 4, 'delta': None, 'sites': [1491]},
    {'symbol': 'STATE_ECA0D', 'target': 2, 'width': 4, 'delta': None, 'sites': [1499]},
    {'symbol': 'STATE_1F74', 'target': 2, 'width': 2, 'delta': None, 'sites': [1574, 1602, 2199]},
    {'symbol': 'STATE_1FB0', 'target': 2, 'width': 2, 'delta': None, 'sites': [1608, 2081]},
    {'symbol': 'STATE_1F90', 'target': 2, 'width': 2, 'delta': None, 'sites': [1654, 1758, 1846, 2412, 2441]},
    {'symbol': 'STATE_EEC00', 'target': 2, 'width': 4, 'delta': None, 'sites': [1749, 2972]},
    {'symbol': 'STATE_1F78', 'target': 2, 'width': 2, 'delta': None, 'sites': [1790, 2436]},
    {'symbol': 'STATE_1F9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [1812, 1841, 2456]},
    {'symbol': 'STATE_1FA0', 'target': 2, 'width': 2, 'delta': None, 'sites': [1820, 1836, 2461]},
    {'symbol': 'STATE_EEBFC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1875, 2039, 2428, 2978]},
    {'symbol': 'STATE_1F70', 'target': 2, 'width': 2, 'delta': None, 'sites': [2075, 2313, 2361]},
    {'symbol': 'STATE_EEBF8', 'target': 2, 'width': 4, 'delta': None, 'sites': [2086, 2960]},
    {'symbol': 'STATE_1F84', 'target': 2, 'width': 2, 'delta': None, 'sites': [2143]},
    {'symbol': 'STATE_EC7AC', 'target': 2, 'width': 4, 'delta': None, 'sites': [2162, 2477]},
    {'symbol': 'STATE_1F7C', 'target': 2, 'width': 2, 'delta': None, 'sites': [2168]},
    {'symbol': 'STATE_EEC0C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2522, 2594, 2913]},
    {'symbol': 'STATE_EEC10', 'target': 2, 'width': 4, 'delta': None, 'sites': [2585, 2602, 2907]},
    {'symbol': 'STATE_EED14', 'target': 2, 'width': 4, 'delta': None, 'sites': [2626, 2700, 3021, 3467]},
    {'symbol': 'STATE_EED18', 'target': 2, 'width': 4, 'delta': None, 'sites': [2631, 3026]},
    {'symbol': 'STATE_EED10', 'target': 2, 'width': 4, 'delta': None, 'sites': [2647, 3016, 3043, 3574]},
    {'symbol': 'STATE_EED0C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2652, 3011, 3048, 3556, 3569]},
    {'symbol': 'STATE_1FC8', 'target': 2, 'width': 2, 'delta': None, 'sites': [2670, 2682]},
    {'symbol': 'STATE_1FCC', 'target': 2, 'width': 2, 'delta': None, 'sites': [2727, 2822, 2849, 3111, 3167, 3198, 3334, 3519, 3547]},
    {'symbol': 'STATE_EED2C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2772, 2869, 3038]},
    {'symbol': 'STATE_EED30', 'target': 2, 'width': 4, 'delta': None, 'sites': [2878]},
    {'symbol': 'STATE_EEC18', 'target': 2, 'width': 4, 'delta': None, 'sites': [2919]},
    {'symbol': 'STATE_EEC14', 'target': 2, 'width': 4, 'delta': None, 'sites': [2925]},
    {'symbol': 'STATE_EEBE8', 'target': 2, 'width': 4, 'delta': None, 'sites': [2936]},
    {'symbol': 'STATE_EEBE4', 'target': 2, 'width': 4, 'delta': None, 'sites': [2942]},
    {'symbol': 'STATE_EEC08', 'target': 2, 'width': 4, 'delta': None, 'sites': [2984]},
    {'symbol': 'STATE_EEC04', 'target': 2, 'width': 4, 'delta': None, 'sites': [2990]},
    {'symbol': 'STATE_EED1C', 'target': 2, 'width': 4, 'delta': None, 'sites': [3002]},
    {'symbol': 'STATE_D8C', 'target': 2, 'width': 2, 'delta': None, 'sites': [3231]},
    {'symbol': 'STATE_D94', 'target': 2, 'width': 2, 'delta': None, 'sites': [3237]},
    {'symbol': 'STATE_D9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [3245, 3251]},
    {'symbol': 'STATE_1FB8', 'target': 2, 'width': 2, 'delta': None, 'sites': [3303, 3389, 3404]},
    {'symbol': 'STATE_1FBC', 'target': 2, 'width': 2, 'delta': None, 'sites': [3443, 3494, 3602, 3620, 3631, 3655, 3661, 3669]},
    {'symbol': 'STATE_1FC0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3456]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 126, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 136, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 183, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 193, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 193, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': 193, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': 238, 'sites': [24]},
    {'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4, 'delta': 255, 'sites': [28]},
    {'symbol': 'TABLE_TARGET_8', 'target': 1, 'width': 4, 'delta': 193, 'sites': [32]},
    {'symbol': 'TABLE_TARGET_9', 'target': 1, 'width': 4, 'delta': 296, 'sites': [36]},
],
'src/game/audio_backend_query_28820.asm': [
    {'symbol': 'CODE_28820', 'target': 1, 'width': 4, 'delta': 0, 'sites': [32, 53]},
    {'symbol': 'STATE_1F3C', 'target': 2, 'width': 2, 'delta': None, 'sites': [37, 216, 429, 663, 1150, 1222, 1290]},
    {'symbol': 'STATE_BB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [58]},
    {'symbol': 'STATE_BC4', 'target': 2, 'width': 2, 'delta': None, 'sites': [64]},
    {'symbol': 'STATE_BEC', 'target': 2, 'width': 2, 'delta': None, 'sites': [70]},
    {'symbol': 'STATE_C14', 'target': 2, 'width': 2, 'delta': None, 'sites': [76]},
    {'symbol': 'STATE_1F34', 'target': 2, 'width': 2, 'delta': None, 'sites': [189, 378, 404, 615, 672, 683, 690, 701, 1036, 1050, 1106, 1172, 1244]},
    {'symbol': 'STATE_1F20', 'target': 2, 'width': 2, 'delta': None, 'sites': [197, 245, 416, 495, 732]},
    {'symbol': 'STATE_1F24', 'target': 2, 'width': 2, 'delta': None, 'sites': [251, 304, 321, 737]},
    {'symbol': 'STATE_EC780', 'target': 2, 'width': 4, 'delta': None, 'sites': [257, 364, 371, 723, 1062]},
    {'symbol': 'STATE_EC78C', 'target': 2, 'width': 4, 'delta': None, 'sites': [265, 645, 718]},
    {'symbol': 'STATE_1F28', 'target': 2, 'width': 2, 'delta': None, 'sites': [273, 287, 1081, 1217]},
    {'symbol': 'STATE_EC77C', 'target': 2, 'width': 4, 'delta': None, 'sites': [281, 746]},
    {'symbol': 'STATE_EC784', 'target': 2, 'width': 4, 'delta': None, 'sites': [346, 763]},
    {'symbol': 'STATE_1F2C', 'target': 2, 'width': 2, 'delta': None, 'sites': [468, 610, 629, 788]},
    {'symbol': 'STATE_EC788', 'target': 2, 'width': 4, 'delta': None, 'sites': [474, 605, 794]},
    {'symbol': 'STATE_1F38', 'target': 2, 'width': 2, 'delta': None, 'sites': [1095, 1142, 1212, 1236, 1280]},
    {'symbol': 'STATE_1F30', 'target': 2, 'width': 2, 'delta': None, 'sites': [1116, 1131, 1199, 1254, 1269]},
    {'symbol': 'CODE_2894C', 'target': 1, 'width': 4, 'delta': 300, 'sites': [1184]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 36, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 36, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 57, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 63, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 69, 'sites': [16]},
],
'src/game/fx_operation_04.asm': [
    {'symbol': 'FX_DEVICE', 'target': 2, 'width': 2, 'delta': None, 'sites': [33]},
    {'symbol': 'FX_OPERATION_04_TABLE', 'target': 1, 'width': 4, 'delta': 0, 'sites': [46]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 50, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': None, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': None, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 68, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 68, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': None, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': None, 'sites': [24]},
    {'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4, 'delta': 68, 'sites': [28]},
],
}
FX04_INTERIORS={'FUNCTION_27374': 2592, 'FUNCTION_2A4FE': 1601, 'FUNCTION_270D4': 1920, 'TABLE_TARGET_1': 1601, 'TABLE_TARGET_2': 628, 'TABLE_TARGET_5': 3395, 'TABLE_TARGET_6': 1601}
FX04_TARGET_SOURCES={'FUNCTION_27374': 'src/game/audio_backend_26954.asm', 'FUNCTION_2A4FE': 'src/game/audio_backend_dispatch_29ebd.asm', 'FUNCTION_270D4': 'src/game/audio_backend_26954.asm', 'TABLE_TARGET_1': 'src/game/audio_backend_dispatch_29ebd.asm', 'TABLE_TARGET_2': 'src/game/audio_backend_query_28820.asm', 'TABLE_TARGET_5': 'src/game/audio_backend_dispatch_29ebd.asm', 'TABLE_TARGET_6': 'src/game/audio_backend_dispatch_29ebd.asm'}

def require_fx04_editions(row):
    editions=row.get('editions',[])
    keys=[(e.get('version'),e.get('name')) for e in editions]
    if (type(row.get('size')) is not int or row['size']!=80 or len(keys)!=4 or
            len(set(keys))!=4 or set(keys)!=set(FX04_ANCHORS) or
            any(type(e.get('size',row['size'])) is not int or e.get('size',row['size'])!=80 for e in editions)):
        raise ValueError('FX04 requires four unique complete 80-byte editions')


def fx04_context(blob,manifest,version,name,start):
    key=version,name;identity=TARGETS.get(key)
    if identity is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:
        raise ValueError('FX04 requires a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('FX04 manifest identity differs')
    layout,pages,data_at=parse(blob);bound=min(layout.code_size,len(blob)-data_at);starts={}
    for source,(at,size,digest) in FX04_ANCHORS[key].items():
        matches=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(matches)!=1:raise ValueError('FX04 requires unique full contexts')
        p,a=matches[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=data_at+at or not 0<=at<=bound-size:
            raise ValueError('Sliced or displaced FX04 context')
        code=blob[data_at+at:data_at+at+size]
        if hashlib.sha256(code).hexdigest()!=digest:raise ValueError('Complete FX04 context bytes differ')
        expected={}
        for field in FX04_CONTEXT_FIELDS[source]:
            for site in field['sites']:
                target=int.from_bytes(code[site:site+4],'little');obj=field['target'];width=field['width']
                limit=layout.code_size if obj==1 else layout.data_size
                if not 0<=target<=limit-4 or (width==2 and target>0xffff):raise ValueError('FX04 context target outside object')
                expected[site]=(obj,target,width)
        require_canonical_page_fixups(pages,at,size,expected);starts[source]=at
    if starts['src/game/fx_operation_04.asm']!=start:raise ValueError('Displaced FX04 public')
    heap=heap_tail_targets(blob,manifest,version,name)
    device=heap['HEAP_LAST_REGION']+20
    data_start=data_at+layout.code_pages*4096;stored=(layout.data_pages-1)*4096+layout.final_page_size
    if device%4 or not 0<=device<=min(stored,layout.data_size,0x10000)-4 or blob[data_start+device:data_start+device+4]!=bytes.fromhex('ffffffff'):
        raise ValueError('FX device is not the aligned initialized DATA slot')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+device,4)
    targets={'FX_DEVICE':device}
    for define,delta in FX04_INTERIORS.items():
        parent=FX04_TARGET_SOURCES[define]
        targets[define]=starts[parent]+delta
    return targets


def fx04_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import Fx04Fragment,FX04_PUBLIC,FX04_TEMPLATE,FX04_BINDINGS
    entry=REPLACEMENTS['src/game/fx_operation_04.asm']
    if (type(fragment) is not Fx04Fragment or fragment.data!=FX04_TEMPLATE or fragment.bindings!=FX04_BINDINGS or
            fragment.internal_targets!=Fx04Fragment.internal_targets or entry.get('symbol')!=FX04_PUBLIC or entry.get('size')!=80 or
            entry.get('entry_offset')!=32 or entry.get('data_ranges')!=[[0,32]] or entry.get('kind','code')!='code' or defines.get('CODE_BASE')!=start):
        raise ValueError('Wrong complete FX04 fragment or attribution')
    if row['source']!='fx_operation_04' or row['size']!=80 or edition.get('size',80)!=80 or edition.get('fields',row['fields'])!=FX04_CONTEXT_FIELDS['src/game/fx_operation_04.asm']:
        raise ValueError('Wrong complete FX04 relocation layout')
    manifest=game_manifest()
    targets=fx04_context(blob,manifest,version,name,start);expected={};absolute=[];relative=[]
    for b in fragment.bindings:
        target=targets[b.define]
        if b.kind=='rel32':
            if edition.get('calls',{}).get(b.define)!=target-start or defines.get(b.define)!=target-start:raise ValueError('Wrong FX04 native call')
            relative.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,code_offset=target,interior_offset=FX04_INTERIORS[b.define]))
        else:
            if edition.get('values',{}).get(b.define)!=target or (b.define in defines and defines[b.define]!=target):raise ValueError('Wrong FX04 device target')
            obj,width=(1,4) if b.define in FX04_INTERIORS else (2,2)
            defines[b.define]=target;expected[b.offset]=(obj,target,width)
            absolute.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,target_object=obj,target_offset=target,record_width=width))
    for site,delta in fragment.internal_targets:
        expected[site]=(1,start+delta,4)
        absolute.append(dict(offset=site,symbol='CODE_BASE',target_source='src/game/fx_operation_04.asm',target_object=1,target_offset=start+delta,record_width=4,internal=True))
    if 'FX_OPERATION_04_TABLE' in defines and defines['FX_OPERATION_04_TABLE']!=start:raise ValueError('Wrong FX04 table base')
    defines['FX_OPERATION_04_TABLE']=start
    _,pages,_=parse(blob);require_canonical_page_fixups(pages,start,80,expected)
    return expected,absolute,relative






VOICE_CONFIG_CODE_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/runtime_platform_36b20.asm': (223728,
                                                                                  140,
                                                                                  '90fd823e788c429b2ac0ce414d601a51fad3a3662e1198e580323cfea57c38b4'),
                                          'src/game/voice_support_35c70.asm': (219968,
                                                                               36,
                                                                               '1b933ae673e1038a737c791ecf2ce6bd0bbce3801f823310e21999bf65119670'),
                                          'src/game/voice_support_35c94.asm': (220004,
                                                                               40,
                                                                               '93b138013d3b49745f91c212a0ceb419ff0f25a932a135d78bf880eb692af9b7'),
                                          'src/game/voice_support_35cbc.asm': (220044,
                                                                               92,
                                                                               '70e8920200d20c31e8b42db9a0c244825da9f09240b041a3f28007287bc2e282')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/runtime_platform_36b20.asm': (191968,
                                                                                  140,
                                                                                  '6d10da187d9d7fdcd1cf422ba01496444179b617eeb719bd206e061200645a81'),
                                          'src/game/voice_support_35c70.asm': (188208,
                                                                               36,
                                                                               '06cc9a17d9c62fe476a6f4800f763d462b05b862106637a82713afab8fcfab95'),
                                          'src/game/voice_support_35c94.asm': (188244,
                                                                               40,
                                                                               'ff9835843adf10c6275f7a86e595ba6b17734e0f5855d928c1783f5a7cb0d37e'),
                                          'src/game/voice_support_35cbc.asm': (188284,
                                                                               92,
                                                                               'e250b370bd2aec1e29e5a2f13d6220b796f5ee42cf6675850712d9a4f711dae2')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/runtime_platform_36b20.asm': (224032,
                                                                           140,
                                                                           '7d95b567f637491eaea0bf571e6a1df7daab9236ecd849f370ce69104a6e73e8'),
                                   'src/game/voice_support_35c70.asm': (220272,
                                                                        36,
                                                                        '0c29ac24102bdc7294ca5d07faa741950726c91a198c92414978dbcbe163ea56'),
                                   'src/game/voice_support_35c94.asm': (220308,
                                                                        40,
                                                                        '6b1c274c7aad6347b49e2b88668fc2274286487766610d517af5a1c7654d6bb2'),
                                   'src/game/voice_support_35cbc.asm': (220348,
                                                                        92,
                                                                        '53927117fbf8a457805f7621857a61b6594b6449cddccd933ae720b16e40df72')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/runtime_platform_36b20.asm': (192000,
                                                                           140,
                                                                           'e6ff7135b14dfadf451b3b4c65a53f564bf7b4a4cd28879eab4efd330bf7e7ca'),
                                   'src/game/voice_support_35c70.asm': (188240,
                                                                        36,
                                                                        '5da55c32e57aff76d3c66f961389181ae751d8ce9378cf487feecb18799096a0'),
                                   'src/game/voice_support_35c94.asm': (188276,
                                                                        40,
                                                                        '96708e67a8a1ac5c4215f819049f2ad668da7786a79a8fff8157a416a6559a3a'),
                                   'src/game/voice_support_35cbc.asm': (188316,
                                                                        92,
                                                                        '7c873122647e7ceebf9763ac7260c0372defcee6cbf0d34521c982db2a45b087')}}
VOICE_CONFIG_FIELDS={'src/game/runtime_platform_36b20.asm': [{'delta': None,
                                          'sites': [14],
                                          'symbol': 'STATE_F5F7C',
                                          'target': 2,
                                          'width': 4},
                                         {'delta': None,
                                          'sites': [122],
                                          'symbol': 'STATE_33D0',
                                          'target': 2,
                                          'width': 2}],
 'src/game/voice_support_35c70.asm': [{'delta': None,
                                       'sites': [6],
                                       'symbol': 'STATE_32EE',
                                       'target': 2,
                                       'width': 2}],
 'src/game/voice_support_35c94.asm': [{'delta': None,
                                       'sites': [6],
                                       'symbol': 'STATE_32EE',
                                       'target': 2,
                                       'width': 2}],
 'src/game/voice_support_35cbc.asm': [{'delta': None,
                                       'sites': [5],
                                       'symbol': 'STATE_36EC',
                                       'target': 2,
                                       'width': 2},
                                      {'delta': None,
                                       'sites': [13],
                                       'symbol': 'STATE_F5DA9',
                                       'target': 2,
                                       'width': 4},
                                      {'delta': None,
                                       'sites': [38],
                                       'symbol': 'STATE_F5DAA',
                                       'target': 2,
                                       'width': 4},
                                      {'delta': 552,
                                       'sites': [61],
                                       'symbol': 'CODE_35EE4',
                                       'target': 1,
                                       'width': 4},
                                      {'delta': None,
                                       'sites': [84],
                                       'symbol': 'STATE_336C',
                                       'target': 2,
                                       'width': 2}]}

def require_voice_config_editions(row):
    size={'voice_support_35c70':36,'voice_support_35c94':40}[row['source']]
    editions=row.get('editions',[]);keys=[(e.get('version'),e.get('name')) for e in editions]
    if (type(row.get('size')) is not int or row['size']!=size or len(keys)!=4 or len(set(keys))!=4 or set(keys)!=set(VOICE_CONFIG_CODE_ANCHORS) or
            any(type(e.get('size',size)) is not int or e.get('size',size)!=size for e in editions)):
        raise ValueError('Voice configuration requires four unique complete editions')

def voice_config_context(blob,manifest,version,name):
    key=version,name;identity=TARGETS.get(key)
    if identity is None or blob is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:raise ValueError('Voice configuration requires a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):raise ValueError('Voice configuration manifest identity differs')
    layout,pages,data_at=parse(blob);stored=(layout.data_pages-1)*4096+layout.final_page_size
    parent,parent_size,_=VOICE_INIT_DATA_ANCHORS[key]
    index=voice_initializer_targets(blob,manifest,version,name)['STATE_32F8']-10
    if index!=parent+74 or not 0<=index<=min(stored,layout.data_size,0x10000)-256 or index+256>parent+parent_size:
        raise ValueError('Voice byte-index window is outside initialized parent')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+index,256)
    # Existing startup pins independently prove selector byte fields and public entries.
    startup=voice_startup_targets(blob,manifest,version,name)
    starts={};codes={}
    for source,(at,size,digest) in VOICE_CONFIG_CODE_ANCHORS[key].items():
        rows=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(rows)!=1:raise ValueError('Missing unique full voice configuration anchor')
        p,a=rows[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=data_at+at or not 0<=at<=min(layout.code_size,len(blob)-data_at)-size:raise ValueError('Sliced or displaced voice configuration anchor')
        code=blob[data_at+at:data_at+at+size]
        if hashlib.sha256(code).hexdigest()!=digest:raise ValueError('Complete voice configuration code differs')
        expected={}
        for f in VOICE_CONFIG_FIELDS[source]:
            for site in f['sites']:
                target=int.from_bytes(code[site:site+4],'little');limit=layout.code_size if f['target']==1 else layout.data_size
                if not 0<=target<limit or (f['width']==2 and target>0xffff):raise ValueError('Voice configuration context target outside object')
                expected[site]=(f['target'],target,f['width'])
        require_canonical_page_fixups(pages,at,size,expected);starts[source]=at;codes[source]=code
    helper=starts['src/game/runtime_platform_36b20.asm']
    for source,site,alias in [('src/game/voice_support_35c70.asm',22,'FUNCTION_35C70'),('src/game/voice_support_35c94.asm',25,'FUNCTION_35C94')]:
        code=codes[source]
        if int.from_bytes(code[6:10],'little')!=index or starts[source]!=startup[alias]:raise ValueError('Voice configuration lookup/public differs')
        if int.from_bytes(code[site:site+4],'little',signed=True)+starts[source]+site+4!=helper:raise ValueError('Voice configuration calls wrong helper')
    caller=codes['src/game/voice_support_35cbc.asm'];at=starts['src/game/voice_support_35cbc.asm']
    for site,source,zero,load in [(18,'src/game/voice_support_35c70.asm',10,12),(43,'src/game/voice_support_35c94.asm',35,37)]:
        if (caller[zero:zero+2]!=bytes.fromhex('31c0') or caller[load]!=0xa0 or
                int.from_bytes(caller[site:site+4],'little',signed=True)+at+site+4!=starts[source]):raise ValueError('Voice caller no longer zero-extends selector byte')
    return {'STATE_32EE':index,'FUNCTION_36B20':helper},starts

def voice_config_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import (VoiceConfigFirstFragment,VoiceConfigSecondFragment,VOICE_CONFIG_FIRST_TEMPLATE,VOICE_CONFIG_SECOND_TEMPLATE,VOICE_CONFIG_FIRST_BINDINGS,VOICE_CONFIG_SECOND_BINDINGS)
    first=row['source']=='voice_support_35c70';source='src/game/'+row['source']+'.asm'
    cls,data,bindings=(VoiceConfigFirstFragment,VOICE_CONFIG_FIRST_TEMPLATE,VOICE_CONFIG_FIRST_BINDINGS) if first else (VoiceConfigSecondFragment,VOICE_CONFIG_SECOND_TEMPLATE,VOICE_CONFIG_SECOND_BINDINGS)
    symbol='lot7p_voice_configure_first_' if first else 'lot7p_voice_configure_second_';entry=REPLACEMENTS[source];size=len(data)
    if (type(fragment) is not cls or fragment.data!=data or fragment.bindings!=bindings or entry.get('symbol')!=symbol or entry.get('size')!=size or
            entry.get('kind','code')!='code' or entry.get('entry_offset',0)!=0 or entry.get('data_ranges',[])!=[] or defines.get('CODE_BASE')!=start):raise ValueError('Wrong complete voice configuration fragment or attribution')
    if row['size']!=size or edition.get('size',size)!=size or edition.get('fields',row['fields'])!=VOICE_CONFIG_FIELDS[source]:raise ValueError('Wrong voice configuration relocation layout')
    manifest=game_manifest();targets,starts=voice_config_context(blob,manifest,version,name)
    if starts[source]!=start:raise ValueError('Displaced voice configuration public')
    b,call=bindings;target=targets[b.define];helper=targets[call.define]
    if edition.get('values',{}).get(b.define)!=target or (b.define in defines and defines[b.define]!=target):raise ValueError('Wrong voice index DATA target')
    if edition.get('calls',{}).get(call.define)!=helper-start or defines.get(call.define)!=helper-start:raise ValueError('Wrong voice channel call target')
    defines[b.define]=target
    return {6:(2,target,2)},[dict(offset=6,symbol=b.symbol,target_source=b.target_source,target_object=2,target_offset=target,record_width=2)],[dict(offset=call.offset,symbol=call.symbol,target_source=call.target_source,code_offset=helper,interior_offset=0)]

RUNTIME_SMALL_CODE_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/available_stack_bytes.asm': (190738,
                                                                                 9,
                                                                                 '836d427e2e7997826fbe5731649300711150364bff9288377e28066795c999db'),
                                          'src/game/check_stack_limit.asm': (155218,
                                                                             29,
                                                                             'aed5e70efbe4fb4daa3fb0acff810c85807b0b8c2f1e0f8740a7deb5cd3debd1'),
                                          'src/game/initialize_voice_runtime.asm': (193872,
                                                                                    216,
                                                                                    'e5f95ccc0d4e3e0d3cfa1007619148ea6f86c491dbfe73a5c4f78b24f47beb27'),
                                          'src/game/voice_operation_30140.asm': (196624,
                                                                                 16,
                                                                                 'ed6f06b069a680ffe8406ff5ddcb0d39ff739084c345cb6a7460f7e65ccf4eb3')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/available_stack_bytes.asm': (158978,
                                                                                 9,
                                                                                 'c8d640432823b9d8fbe61d7ea579cd75196c654a61b355e97d3f3618176bd289'),
                                          'src/game/check_stack_limit.asm': (123466,
                                                                             29,
                                                                             'a2fc6e0951bfb3f18b5d09150e893e734c7b6189735a31670dfe9a8eef5c7e1d'),
                                          'src/game/initialize_voice_runtime.asm': (162112,
                                                                                    216,
                                                                                    'db9188a0de31c90541ac8e3fc2671b976f432142734823468b7b2a7c4670db9a'),
                                          'src/game/voice_operation_30140.asm': (164864,
                                                                                 16,
                                                                                 'ef2e3e0fc4a19e35cebe2988a541536579c069eeb2cb19150f51a2fff7e28421')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/available_stack_bytes.asm': (191042,
                                                                          9,
                                                                          '56f5360abf1cc585a5da38074f9ff725464bd320ee551b31ae704f7435f8c143'),
                                   'src/game/check_stack_limit.asm': (155558,
                                                                      29,
                                                                      '71ce17a4247644c3c59bf8b780581f2c6e48cc6cb9f1a05e745e2c48cc259c3f'),
                                   'src/game/initialize_voice_runtime.asm': (194176,
                                                                             216,
                                                                             'd909a230675be4c62edccbc35594b11e88fffe1641e1e36fd35247465172fa95'),
                                   'src/game/voice_operation_30140.asm': (196928,
                                                                          16,
                                                                          'fba4f665e0b204e5805ae32396299425523972bb86a78040e1078ca72a062017')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/available_stack_bytes.asm': (159010,
                                                                          9,
                                                                          '613f3ac95faf8c30e71df68ef737ee59cdb54934f1976ea2b6f86344b9651931'),
                                   'src/game/check_stack_limit.asm': (123518,
                                                                      29,
                                                                      '2bd5039f4328f97f3b3038caa15fcc5144687a5c8c272831bdefbc6206a197e5'),
                                   'src/game/initialize_voice_runtime.asm': (162144,
                                                                             216,
                                                                             '568b5034f12a6314ef3e824d9d9070ec437aa9b2c68037426fb1d361bec9c61d'),
                                   'src/game/voice_operation_30140.asm': (164896,
                                                                          16,
                                                                          'df42e51d846c6175c4e2fc1cfd46adc0e660dde31c7e8cf266fb133fc707fa0a')}}
RUNTIME_SMALL_DATA_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): (16416,
                                          2044,
                                          'ddf9657bd43482f26565c5d105adfcc2a1bc883d053117bb330ab1a6011d3258'),
 ('patched-1994-11-04', 'LTART000.DAT'): (16648,
                                          2044,
                                          'ddf9657bd43482f26565c5d105adfcc2a1bc883d053117bb330ab1a6011d3258'),
 ('retail-1.00', 'LAART000.DAT'): (8048,
                                   2044,
                                   'ddf9657bd43482f26565c5d105adfcc2a1bc883d053117bb330ab1a6011d3258'),
 ('retail-1.00', 'LTART000.DAT'): (7948,
                                   2044,
                                   'ddf9657bd43482f26565c5d105adfcc2a1bc883d053117bb330ab1a6011d3258')}
RUNTIME_SMALL_FIELDS={'src/game/available_stack_bytes.asm': [{'delta': None,
                                         'sites': [4],
                                         'symbol': 'STACK_BOTTOM',
                                         'target': 2,
                                         'width': 2}],
 'src/game/check_stack_limit.asm': [{'delta': None,
                                     'sites': [10],
                                     'symbol': 'STACK_BOTTOM',
                                     'target': 2,
                                     'width': 2},
                                    {'delta': None,
                                     'sites': [22],
                                     'symbol': 'STACK_SELECTOR',
                                     'target': 2,
                                     'width': 2}],
 'src/game/initialize_voice_runtime.asm': [{'delta': None,
                                            'sites': [14],
                                            'symbol': 'VOICE_RUNTIME_ACTIVE',
                                            'target': 2,
                                            'width': 2},
                                           {'delta': None,
                                            'sites': [20],
                                            'symbol': 'VOICE_RUNTIME_FLAG_1',
                                            'target': 2,
                                            'width': 4},
                                           {'delta': None,
                                            'sites': [26],
                                            'symbol': 'VOICE_RUNTIME_FLAG_0',
                                            'target': 2,
                                            'width': 4},
                                           {'delta': None,
                                            'sites': [31],
                                            'symbol': 'VOICE_RECORDS',
                                            'target': 2,
                                            'width': 4},
                                           {'delta': None,
                                            'sites': [157],
                                            'symbol': 'VOICE_COUNT',
                                            'target': 2,
                                            'width': 4},
                                           {'delta': 3764,
                                            'sites': [166],
                                            'symbol': 'VOICE_TIMER_CALLBACK',
                                            'target': 1,
                                            'width': 4},
                                           {'delta': None,
                                            'sites': [173],
                                            'symbol': 'ACTIVE_VOICE_COUNT',
                                            'target': 2,
                                            'width': 4},
                                           {'delta': 4004,
                                            'sites': [187],
                                            'symbol': 'VOICE_INTERRUPT_CALLBACK',
                                            'target': 1,
                                            'width': 4}],
 'src/game/voice_operation_30140.asm': [{'delta': None,
                                         'sites': [6],
                                         'symbol': 'VOICE_RUNTIME_FLAG_1',
                                         'target': 2,
                                         'width': 4}]}

def require_runtime_small_editions(row):
    size={'available_stack_bytes':9,'voice_operation_30140':16}[row['source']]
    editions=row.get('editions',[]);keys=[(e.get('version'),e.get('name')) for e in editions]
    if (type(row.get('size')) is not int or row['size']!=size or len(keys)!=4 or len(set(keys))!=4 or set(keys)!=set(RUNTIME_SMALL_CODE_ANCHORS) or
            any(type(e.get('size',size)) is not int or e.get('size',size)!=size for e in editions)):
        raise ValueError('Runtime small leaves require four unique complete editions')

def runtime_small_context(blob,manifest,version,name):
    key=version,name;identity=TARGETS.get(key)
    if identity is None or blob is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:raise ValueError('Runtime small leaves require a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):raise ValueError('Runtime small manifest identity differs')
    layout,pages,data_at=parse(blob);stored=(layout.data_pages-1)*4096+layout.final_page_size;data_start=data_at+layout.code_pages*4096
    def piece(source,start,size,base,bound,digest):
        rows=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(rows)!=1:raise ValueError('Missing unique full runtime small anchor')
        p,a=rows[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=base+start or not 0<=start<=bound-size:raise ValueError('Sliced or displaced runtime small anchor')
        code=blob[base+start:base+start+size]
        if hashlib.sha256(code).hexdigest()!=digest:raise ValueError('Complete runtime small anchor differs')
        return code
    begin,size,digest=RUNTIME_SMALL_DATA_ANCHORS[key]
    data=piece('src/game/sound_driver_data.asm',begin,size,data_start,min(stored,layout.data_size,len(blob)-data_start),digest)
    require_no_intersecting_fixups(pages,layout.code_pages*4096+begin,size)
    stack=begin+2004
    if stack%4 or stack+4>min(stored,layout.data_size,0x10000) or data[2004:2008]!=bytes(4):raise ValueError('Stack bottom is not an aligned initialized word')
    starts={};codes={}
    for source,(at,size,digest) in RUNTIME_SMALL_CODE_ANCHORS[key].items():
        code=piece(source,at,size,data_at,min(layout.code_size,len(blob)-data_at),digest);codes[source]=code;starts[source]=at;expected={}
        for f in RUNTIME_SMALL_FIELDS[source]:
            for site in f['sites']:
                target=int.from_bytes(code[site:site+4],'little');limit=layout.code_size if f['target']==1 else layout.data_size
                if not 0<=target<limit or (f['width']==2 and target>0xffff):raise ValueError('Runtime small context target outside object')
                expected[site]=(f['target'],target,f['width'])
        require_canonical_page_fixups(pages,at,size,expected)
    if any(int.from_bytes(codes[s][o:o+4],'little')!=stack for s,o in [('src/game/available_stack_bytes.asm',4),('src/game/check_stack_limit.asm',10)]):
        raise ValueError('Stack bottom readers disagree with DATA anchor')
    init=codes['src/game/initialize_voice_runtime.asm'];records=int.from_bytes(init[31:35],'little')
    # Independent record-base operand and fixed BSS layout, corroborated by
    # both byte-store operands; no stored file bytes are invented for BSS.
    flag=records+7075
    if records%4 or records<stored or flag>=layout.data_size:raise ValueError('Voice flag is outside bounded BSS layout')
    if (int.from_bytes(init[20:24],'little')!=flag or int.from_bytes(init[26:30],'little')!=flag-1 or
            int.from_bytes(codes['src/game/voice_operation_30140.asm'][6:10],'little')!=flag):raise ValueError('Voice byte flag targets disagree')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+flag,1)
    return {'STACK_BOTTOM':stack,'VOICE_RUNTIME_FLAG_1':flag},starts

def runtime_small_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import StackDistanceFragment,VoiceFlagFragment,STACK_DISTANCE_TEMPLATE,VOICE_FLAG_TEMPLATE,STACK_DISTANCE_BINDINGS,VOICE_FLAG_BINDINGS
    stack=row['source']=='available_stack_bytes';source='src/game/'+row['source']+'.asm'
    cls,data,bindings=(StackDistanceFragment,STACK_DISTANCE_TEMPLATE,STACK_DISTANCE_BINDINGS) if stack else (VoiceFlagFragment,VOICE_FLAG_TEMPLATE,VOICE_FLAG_BINDINGS)
    symbol='lot7p_available_stack_bytes_' if stack else 'lot7p_set_voice_runtime_flag_1_';entry=REPLACEMENTS[source];size=len(data)
    if (type(fragment) is not cls or fragment.data!=data or fragment.bindings!=bindings or entry.get('symbol')!=symbol or entry.get('size')!=size or
            entry.get('kind','code')!='code' or entry.get('entry_offset',0)!=0 or entry.get('data_ranges',[])!=[] or defines.get('CODE_BASE')!=start):raise ValueError('Wrong runtime small fragment or attribution')
    if row['size']!=size or edition.get('size',size)!=size or edition.get('fields',row['fields'])!=RUNTIME_SMALL_FIELDS[source]:raise ValueError('Wrong runtime small relocation layout')
    manifest=game_manifest();targets,starts=runtime_small_context(blob,manifest,version,name)
    if starts[source]!=start:raise ValueError('Displaced runtime small public')
    b=bindings[0];target=targets[b.define];width=2 if stack else 4
    if edition.get('values',{}).get(b.define)!=target or (b.define in defines and defines[b.define]!=target):raise ValueError('Wrong runtime small DATA binding')
    defines[b.define]=target
    return {b.offset:(2,target,width)},[dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,target_object=2,target_offset=target,record_width=width)]

VOICE_CRITICAL_CODE_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/voice_support_35be8.asm': (219832,
                                                                               19,
                                                                               '450891f085684abed3abdc376fcc6b4e695f2f1bea366eead4acfb5698684316'),
                                          'src/game/voice_support_35bfb.asm': (219851,
                                                                               8,
                                                                               'a3c254a53467dd504f554fa34a9f16b5f375c43c53695e2fc3b7476c8e3b7d6e'),
                                          'src/game/voice_support_35c03.asm': (219859,
                                                                               30,
                                                                               'fbfd0628caed54ab2f43363e92eec03805410387c341f4670e2250b0dc2fc712'),
                                          'src/game/voice_support_35c22.asm': (219890,
                                                                               54,
                                                                               '676dcb94e06f9839fbe376cca9c576a5db68a452a559844ed2d981c2b234ae09')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/voice_support_35be8.asm': (188072,
                                                                               19,
                                                                               '1707c3a867671a7affb5781412d1a135581905c91e91f46d6aafca4dd0a619a7'),
                                          'src/game/voice_support_35bfb.asm': (188091,
                                                                               8,
                                                                               'b3a321c34343cef32c608cedf6864481e663157d2bcfdbfc62ec747a5815f95f'),
                                          'src/game/voice_support_35c03.asm': (188099,
                                                                               30,
                                                                               '70c95fce8b402da39a686177d03f8d94e0d511ffccb4c79a0decdc8e1bed3ab5'),
                                          'src/game/voice_support_35c22.asm': (188130,
                                                                               54,
                                                                               'cf822f4ccd4eb5d9fc1adbe59356a7e865e5bc405facb80d13d23bd1702f0286')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/voice_support_35be8.asm': (220136,
                                                                        19,
                                                                        '921233a53f5c1289d00f3174287495852b995c50ff771b06e50709f51bf574c8'),
                                   'src/game/voice_support_35bfb.asm': (220155,
                                                                        8,
                                                                        'aab731beabd123ae4c352275737ee092f450883aa51b35cf25146909b1b3cbe1'),
                                   'src/game/voice_support_35c03.asm': (220163,
                                                                        30,
                                                                        'f323c00a0321699c61565e6c0335e9d051da250cb77bd920bec55ec5754d2ba4'),
                                   'src/game/voice_support_35c22.asm': (220194,
                                                                        54,
                                                                        '3ab1e9c6068157bd69e6e79ebb6ea764d54a6c994df549baec67384bfe02482b')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/voice_support_35be8.asm': (188104,
                                                                        19,
                                                                        'a049b2c0c547eac64f279430592bed9caa428ca4e90198f790bb222c043ca8b3'),
                                   'src/game/voice_support_35bfb.asm': (188123,
                                                                        8,
                                                                        '99b07f924bbe360e37f147722286445d43a31e8f9636ff6466ff70a998745ff0'),
                                   'src/game/voice_support_35c03.asm': (188131,
                                                                        30,
                                                                        'ccba8e43116eec3ca8431699715ecc9142c414083159a15063e74b07956f44cd'),
                                   'src/game/voice_support_35c22.asm': (188162,
                                                                        54,
                                                                        '98586211b76b854926f53f6ebe98aa4a39ee49f498767c5ade03b674e38f30a1')}}
VOICE_CRITICAL_FIELDS={
 'src/game/voice_support_35be8.asm':[(3,'STATE_332C',2),(12,'VOICE_CRITICAL_DEPTH',4)],
 'src/game/voice_support_35bfb.asm':[(3,'VOICE_CRITICAL_DEPTH',4)],
 'src/game/voice_support_35c03.asm':[(6,'VOICE_CRITICAL_DEPTH',4)],
 'src/game/voice_support_35c22.asm':[(6,'VOICE_CRITICAL_DEPTH',4),(13,'VOICE_CRITICAL_DEPTH',4),(26,'VOICE_PENDING_FLAGS',4),(39,'VOICE_PENDING_FLAGS',4)],
}

def require_voice_critical_editions(row):
    size={'voice_support_35be8':19,'voice_support_35bfb':8}[row['source']]
    editions=row.get('editions',[]);keys=[(e.get('version'),e.get('name')) for e in editions]
    if (type(row.get('size')) is not int or row['size']!=size or len(keys)!=4 or len(set(keys))!=4 or set(keys)!=set(VOICE_CRITICAL_CODE_ANCHORS) or
            any(type(e.get('size',size)) is not int or e.get('size',size)!=size for e in editions)):
        raise ValueError('Voice critical state requires four unique complete editions')

def voice_critical_context(blob,manifest,version,name):
    key=version,name;identity=TARGETS.get(key)
    if identity is None or blob is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:
        raise ValueError('Voice critical state requires a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):raise ValueError('Voice critical manifest identity differs')
    layout,pages,data_at=parse(blob);stored=(layout.data_pages-1)*4096+layout.final_page_size
    # Reuse the complete initialized-data and independent note-record BSS pins.
    init=voice_initializer_targets(blob,manifest,version,name)
    state=init['STATE_32F8']+52;depth=init['STATE_F5DBC']-24
    if (state%2 or not 0<=state<=min(stored,layout.data_size,0x10000)-2 or
            blob[data_at+layout.code_pages*4096+state:data_at+layout.code_pages*4096+state+2]!=bytes(2)):
        raise ValueError('Voice reset state is not an initialized word')
    if depth%2 or not stored+2<=depth<=layout.data_size-2:raise ValueError('Voice critical depth is not a bounded BSS word')
    for target in (state,depth):require_no_intersecting_fixups(pages,layout.code_pages*4096+target,2)
    require_no_intersecting_fixups(pages,layout.code_pages*4096+depth-2,1)
    targets={'STATE_332C':state,'VOICE_CRITICAL_DEPTH':depth,'VOICE_PENDING_FLAGS':depth-2};starts={}
    for source,(at,size,digest) in VOICE_CRITICAL_CODE_ANCHORS[key].items():
        rows=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(rows)!=1:raise ValueError('Missing unique complete voice critical context')
        p,a=rows[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=data_at+at or not 0<=at<=min(layout.code_size,len(blob)-data_at)-size:
            raise ValueError('Sliced or displaced voice critical context')
        code=blob[data_at+at:data_at+at+size]
        if hashlib.sha256(code).hexdigest()!=digest:raise ValueError('Complete voice critical code differs')
        expected={o:(2,targets[d],width) for o,d,width in VOICE_CRITICAL_FIELDS[source]}
        for site,(_,target,_) in expected.items():
            if int.from_bytes(code[site:site+4],'little')!=target:raise ValueError('Voice critical reader target differs')
        require_canonical_page_fixups(pages,at,size,expected);starts[source]=at
    enter=starts['src/game/voice_support_35c03.asm'];increment=starts['src/game/voice_support_35bfb.asm']
    if int.from_bytes(blob[data_at+enter+14:data_at+enter+18],'little',signed=True)+enter+18!=increment:
        raise ValueError('Voice critical enter calls the wrong increment entry')
    return targets,starts

def voice_critical_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import (VoiceResetFragment,VoiceIncrementFragment,VOICE_RESET_TEMPLATE,VOICE_INCREMENT_TEMPLATE,VOICE_RESET_BINDINGS,VOICE_INCREMENT_BINDINGS)
    source='src/game/'+row['source']+'.asm';reset=row['source']=='voice_support_35be8'
    cls,data,bindings=(VoiceResetFragment,VOICE_RESET_TEMPLATE,VOICE_RESET_BINDINGS) if reset else (VoiceIncrementFragment,VOICE_INCREMENT_TEMPLATE,VOICE_INCREMENT_BINDINGS)
    entry=REPLACEMENTS[source];size=len(data)
    symbol='lot7p_reset_voice_critical_state_' if reset else 'lot7p_increment_voice_critical_depth_'
    if (type(fragment) is not cls or fragment.data!=data or fragment.bindings!=bindings or entry.get('size')!=size or entry.get('symbol')!=symbol or
            entry.get('kind','code')!='code' or entry.get('entry_offset',0)!=0 or entry.get('data_ranges',[])!=[] or defines.get('CODE_BASE')!=start):
        raise ValueError('Wrong complete voice critical fragment or attribution')
    fields=[dict(symbol=d,target=2,width=width,delta=None,sites=[o]) for o,d,width in VOICE_CRITICAL_FIELDS[source]]
    if row.get('size')!=size or edition.get('size',size)!=size or edition.get('fields',row['fields'])!=fields:raise ValueError('Wrong voice critical relocation layout')
    manifest=game_manifest();targets,starts=voice_critical_context(blob,manifest,version,name)
    if starts[source]!=start:raise ValueError('Displaced voice critical public')
    expected={};absolute=[]
    for b in bindings:
        target=targets[b.define];width=2 if b.define=='STATE_332C' else 4
        if edition.get('values',{}).get(b.define)!=target or (b.define in defines and defines[b.define]!=target):raise ValueError('Wrong voice critical DATA binding')
        defines[b.define]=target;expected[b.offset]=(2,target,width)
        absolute.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,target_object=2,target_offset=target,record_width=width))
    return expected,absolute

FX09_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (169573,
                                                                                        1344,
                                                                                        '62716a2b7240c3055c7d531d038c13b4741eabb1742bdb8f8026775fb5fcd8c9'),
                                          'src/game/audio_backend_dispatch_29ebd.asm': (171405,
                                                                                        3683,
                                                                                        'ec61539e825a4c24b84aca4d86df1f8d19486d9fc3c9561b5ae4abdcae7bbbbe'),
                                          'src/game/audio_backend_query_28820.asm': (165616,
                                                                                     1297,
                                                                                     'a61ca742720570d253b85e6bf09bb4aa874f9ba752ae5e6652c70717a8f0fb6f'),
                                          'src/game/fx_operation_09.asm': (147928,
                                                                           156,
                                                                           'b1ec63e02463507030df45334084f7eaec82ca78852e62d66dcd415e0df1a22c')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (137813,
                                                                                        1344,
                                                                                        'f4bde3ea4ae4cdad26615ba9d5fbfd8b32e9ed915ac30f90fce6f155033ce2a9'),
                                          'src/game/audio_backend_dispatch_29ebd.asm': (139645,
                                                                                        3683,
                                                                                        '0c7d4febbc7f675eee6a5280e812460d2dc8631ed2a6d708280fb9cf28c325a6'),
                                          'src/game/audio_backend_query_28820.asm': (133856,
                                                                                     1297,
                                                                                     'c67f57eff4fa2073cd916a4636440396e143f3de0dff4998ce55a2b0fd40e53d'),
                                          'src/game/fx_operation_09.asm': (116216,
                                                                           156,
                                                                           '778dfadea81fc2b948dc343ecff37787e4d933d4b122b022aee1d3adaa6ed312')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (169877,
                                                                                 1344,
                                                                                 '786db2aedca1c8a1682a7ad5a1d36210fb866a020ed2dcd0acf9e5aea9acfdef'),
                                   'src/game/audio_backend_dispatch_29ebd.asm': (171709,
                                                                                 3683,
                                                                                 '5be43fb97a2cf5ea37a064ffb912f08566dd4090a54a0d192864435ea5ffb2a2'),
                                   'src/game/audio_backend_query_28820.asm': (165920,
                                                                              1297,
                                                                              'da92b1d216ec7c6ad78fbcbddbeb5a0b0a15cd053e8a8ead05a399ddd0bb3c7c'),
                                   'src/game/fx_operation_09.asm': (148296,
                                                                    156,
                                                                    '782332851ebb88a50e044acb157470129e6976f7dd36aee123109b4845f1eaac')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (137845,
                                                                                 1344,
                                                                                 '4ff7c8858a039e46432d07512238ba027043dda50dfc04e92b43a1172fde733c'),
                                   'src/game/audio_backend_dispatch_29ebd.asm': (139677,
                                                                                 3683,
                                                                                 '864652091b742a761963a01095ad3ff53b8a965dc59da75c2765a6b1c9f2069b'),
                                   'src/game/audio_backend_query_28820.asm': (133888,
                                                                              1297,
                                                                              'b247deb01a58409a0b6a140ad07db5c6b1ef2db3cd6c9966d01c8dcda430baa9'),
                                   'src/game/fx_operation_09.asm': (116296,
                                                                    156,
                                                                    '28b8de6d31bbbb4c2f97e68553622a92069e2b2b7fc9643cf68597db8468de86')}}
FX09_CONTEXT_FIELDS={
'src/game/audio_backend_dispatch_29795.asm': [
    {'symbol': 'STATE_1F7C', 'target': 2, 'width': 2, 'delta': None, 'sites': [25]},
    {'symbol': 'STATE_1F8C', 'target': 2, 'width': 2, 'delta': None, 'sites': [32]},
    {'symbol': 'STATE_EC7AC', 'target': 2, 'width': 4, 'delta': None, 'sites': [44]},
    {'symbol': 'STATE_1F94', 'target': 2, 'width': 2, 'delta': None, 'sites': [57, 168, 195, 348, 459, 566, 686, 733]},
    {'symbol': 'STATE_1F88', 'target': 2, 'width': 2, 'delta': None, 'sites': [72]},
    {'symbol': 'CODE_29795', 'target': 1, 'width': 4, 'delta': 0, 'sites': [85]},
    {'symbol': 'STATE_1F98', 'target': 2, 'width': 2, 'delta': None, 'sites': [200, 571]},
    {'symbol': 'STATE_1FA0', 'target': 2, 'width': 2, 'delta': None, 'sites': [216, 591, 801]},
    {'symbol': 'STATE_1F9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [221, 596, 722, 772, 796]},
    {'symbol': 'STATE_1FB0', 'target': 2, 'width': 2, 'delta': None, 'sites': [239, 254, 618, 629]},
    {'symbol': 'STATE_1FA8', 'target': 2, 'width': 2, 'delta': None, 'sites': [279, 303]},
    {'symbol': 'STATE_1FA4', 'target': 2, 'width': 2, 'delta': None, 'sites': [289, 309, 321, 326]},
    {'symbol': 'STATE_1F84', 'target': 2, 'width': 2, 'delta': None, 'sites': [295]},
    {'symbol': 'STATE_1FB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [373, 405, 450, 511, 554, 639, 672, 869, 933, 965, 1005, 1033, 1071, 1219]},
    {'symbol': 'STATE_1F6C', 'target': 2, 'width': 2, 'delta': None, 'sites': [389, 431, 492, 653, 854, 914, 1024]},
    {'symbol': 'STATE_1FAC', 'target': 2, 'width': 2, 'delta': None, 'sites': [830, 837, 848, 859, 896]},
    {'symbol': 'STATE_EEBF4', 'target': 2, 'width': 4, 'delta': None, 'sites': [995]},
    {'symbol': 'STATE_EC7EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1306]},
    {'symbol': 'STATE_EC7ED', 'target': 2, 'width': 4, 'delta': None, 'sites': [1314]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 89, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 100, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 111, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 122, 'sites': [12]},
],
'src/game/audio_backend_dispatch_29ebd.asm': [
    {'symbol': 'CODE_29EBD', 'target': 1, 'width': 4, 'delta': 0, 'sites': [234]},
    {'symbol': 'STATE_EEBF4', 'target': 2, 'width': 4, 'delta': None, 'sites': [407, 2966]},
    {'symbol': 'STATE_1F6C', 'target': 2, 'width': 2, 'delta': None, 'sites': [483, 866, 1631, 2096, 2235, 2268, 2319]},
    {'symbol': 'STATE_1FB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [502, 539, 843, 885, 1667, 1692, 1779, 1927, 1965, 1986, 2007, 2019, 2029, 2254, 2280]},
    {'symbol': 'STATE_1F98', 'target': 2, 'width': 2, 'delta': None, 'sites': [786, 1805, 2451]},
    {'symbol': 'STATE_1F94', 'target': 2, 'width': 2, 'delta': None, 'sites': [800, 1797, 2292, 2446]},
    {'symbol': 'STATE_EC7EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [958, 1445, 1454]},
    {'symbol': 'STATE_EC7ED', 'target': 2, 'width': 4, 'delta': None, 'sites': [965, 1475]},
    {'symbol': 'STATE_1F68', 'target': 2, 'width': 2, 'delta': None, 'sites': [1024, 1074, 1226, 1341, 1349]},
    {'symbol': 'STATE_1F88', 'target': 2, 'width': 2, 'delta': None, 'sites': [1057]},
    {'symbol': 'STATE_EEBEC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1149, 1191, 1743, 2954]},
    {'symbol': 'STATE_1F64', 'target': 2, 'width': 2, 'delta': None, 'sites': [1244]},
    {'symbol': 'STATE_EEBF0', 'target': 2, 'width': 4, 'delta': None, 'sites': [1288, 1316, 1709, 1721, 1737, 2948]},
    {'symbol': 'STATE_EC9CC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1460]},
    {'symbol': 'STATE_EC9EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1466]},
    {'symbol': 'STATE_EC80D', 'target': 2, 'width': 4, 'delta': None, 'sites': [1484]},
    {'symbol': 'STATE_EC9AD', 'target': 2, 'width': 4, 'delta': None, 'sites': [1491]},
    {'symbol': 'STATE_ECA0D', 'target': 2, 'width': 4, 'delta': None, 'sites': [1499]},
    {'symbol': 'STATE_1F74', 'target': 2, 'width': 2, 'delta': None, 'sites': [1574, 1602, 2199]},
    {'symbol': 'STATE_1FB0', 'target': 2, 'width': 2, 'delta': None, 'sites': [1608, 2081]},
    {'symbol': 'STATE_1F90', 'target': 2, 'width': 2, 'delta': None, 'sites': [1654, 1758, 1846, 2412, 2441]},
    {'symbol': 'STATE_EEC00', 'target': 2, 'width': 4, 'delta': None, 'sites': [1749, 2972]},
    {'symbol': 'STATE_1F78', 'target': 2, 'width': 2, 'delta': None, 'sites': [1790, 2436]},
    {'symbol': 'STATE_1F9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [1812, 1841, 2456]},
    {'symbol': 'STATE_1FA0', 'target': 2, 'width': 2, 'delta': None, 'sites': [1820, 1836, 2461]},
    {'symbol': 'STATE_EEBFC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1875, 2039, 2428, 2978]},
    {'symbol': 'STATE_1F70', 'target': 2, 'width': 2, 'delta': None, 'sites': [2075, 2313, 2361]},
    {'symbol': 'STATE_EEBF8', 'target': 2, 'width': 4, 'delta': None, 'sites': [2086, 2960]},
    {'symbol': 'STATE_1F84', 'target': 2, 'width': 2, 'delta': None, 'sites': [2143]},
    {'symbol': 'STATE_EC7AC', 'target': 2, 'width': 4, 'delta': None, 'sites': [2162, 2477]},
    {'symbol': 'STATE_1F7C', 'target': 2, 'width': 2, 'delta': None, 'sites': [2168]},
    {'symbol': 'STATE_EEC0C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2522, 2594, 2913]},
    {'symbol': 'STATE_EEC10', 'target': 2, 'width': 4, 'delta': None, 'sites': [2585, 2602, 2907]},
    {'symbol': 'STATE_EED14', 'target': 2, 'width': 4, 'delta': None, 'sites': [2626, 2700, 3021, 3467]},
    {'symbol': 'STATE_EED18', 'target': 2, 'width': 4, 'delta': None, 'sites': [2631, 3026]},
    {'symbol': 'STATE_EED10', 'target': 2, 'width': 4, 'delta': None, 'sites': [2647, 3016, 3043, 3574]},
    {'symbol': 'STATE_EED0C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2652, 3011, 3048, 3556, 3569]},
    {'symbol': 'STATE_1FC8', 'target': 2, 'width': 2, 'delta': None, 'sites': [2670, 2682]},
    {'symbol': 'STATE_1FCC', 'target': 2, 'width': 2, 'delta': None, 'sites': [2727, 2822, 2849, 3111, 3167, 3198, 3334, 3519, 3547]},
    {'symbol': 'STATE_EED2C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2772, 2869, 3038]},
    {'symbol': 'STATE_EED30', 'target': 2, 'width': 4, 'delta': None, 'sites': [2878]},
    {'symbol': 'STATE_EEC18', 'target': 2, 'width': 4, 'delta': None, 'sites': [2919]},
    {'symbol': 'STATE_EEC14', 'target': 2, 'width': 4, 'delta': None, 'sites': [2925]},
    {'symbol': 'STATE_EEBE8', 'target': 2, 'width': 4, 'delta': None, 'sites': [2936]},
    {'symbol': 'STATE_EEBE4', 'target': 2, 'width': 4, 'delta': None, 'sites': [2942]},
    {'symbol': 'STATE_EEC08', 'target': 2, 'width': 4, 'delta': None, 'sites': [2984]},
    {'symbol': 'STATE_EEC04', 'target': 2, 'width': 4, 'delta': None, 'sites': [2990]},
    {'symbol': 'STATE_EED1C', 'target': 2, 'width': 4, 'delta': None, 'sites': [3002]},
    {'symbol': 'STATE_D8C', 'target': 2, 'width': 2, 'delta': None, 'sites': [3231]},
    {'symbol': 'STATE_D94', 'target': 2, 'width': 2, 'delta': None, 'sites': [3237]},
    {'symbol': 'STATE_D9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [3245, 3251]},
    {'symbol': 'STATE_1FB8', 'target': 2, 'width': 2, 'delta': None, 'sites': [3303, 3389, 3404]},
    {'symbol': 'STATE_1FBC', 'target': 2, 'width': 2, 'delta': None, 'sites': [3443, 3494, 3602, 3620, 3631, 3655, 3661, 3669]},
    {'symbol': 'STATE_1FC0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3456]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 126, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 136, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 183, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 193, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 193, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': 193, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': 238, 'sites': [24]},
    {'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4, 'delta': 255, 'sites': [28]},
    {'symbol': 'TABLE_TARGET_8', 'target': 1, 'width': 4, 'delta': 193, 'sites': [32]},
    {'symbol': 'TABLE_TARGET_9', 'target': 1, 'width': 4, 'delta': 296, 'sites': [36]},
],
'src/game/audio_backend_query_28820.asm': [
    {'symbol': 'CODE_28820', 'target': 1, 'width': 4, 'delta': 0, 'sites': [32, 53]},
    {'symbol': 'STATE_1F3C', 'target': 2, 'width': 2, 'delta': None, 'sites': [37, 216, 429, 663, 1150, 1222, 1290]},
    {'symbol': 'STATE_BB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [58]},
    {'symbol': 'STATE_BC4', 'target': 2, 'width': 2, 'delta': None, 'sites': [64]},
    {'symbol': 'STATE_BEC', 'target': 2, 'width': 2, 'delta': None, 'sites': [70]},
    {'symbol': 'STATE_C14', 'target': 2, 'width': 2, 'delta': None, 'sites': [76]},
    {'symbol': 'STATE_1F34', 'target': 2, 'width': 2, 'delta': None, 'sites': [189, 378, 404, 615, 672, 683, 690, 701, 1036, 1050, 1106, 1172, 1244]},
    {'symbol': 'STATE_1F20', 'target': 2, 'width': 2, 'delta': None, 'sites': [197, 245, 416, 495, 732]},
    {'symbol': 'STATE_1F24', 'target': 2, 'width': 2, 'delta': None, 'sites': [251, 304, 321, 737]},
    {'symbol': 'STATE_EC780', 'target': 2, 'width': 4, 'delta': None, 'sites': [257, 364, 371, 723, 1062]},
    {'symbol': 'STATE_EC78C', 'target': 2, 'width': 4, 'delta': None, 'sites': [265, 645, 718]},
    {'symbol': 'STATE_1F28', 'target': 2, 'width': 2, 'delta': None, 'sites': [273, 287, 1081, 1217]},
    {'symbol': 'STATE_EC77C', 'target': 2, 'width': 4, 'delta': None, 'sites': [281, 746]},
    {'symbol': 'STATE_EC784', 'target': 2, 'width': 4, 'delta': None, 'sites': [346, 763]},
    {'symbol': 'STATE_1F2C', 'target': 2, 'width': 2, 'delta': None, 'sites': [468, 610, 629, 788]},
    {'symbol': 'STATE_EC788', 'target': 2, 'width': 4, 'delta': None, 'sites': [474, 605, 794]},
    {'symbol': 'STATE_1F38', 'target': 2, 'width': 2, 'delta': None, 'sites': [1095, 1142, 1212, 1236, 1280]},
    {'symbol': 'STATE_1F30', 'target': 2, 'width': 2, 'delta': None, 'sites': [1116, 1131, 1199, 1254, 1269]},
    {'symbol': 'CODE_2894C', 'target': 1, 'width': 4, 'delta': 300, 'sites': [1184]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 36, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 36, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 57, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 63, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 69, 'sites': [16]},
],
'src/game/fx_operation_09.asm': [
    {'symbol': 'FX_DEVICE', 'target': 2, 'width': 2, 'delta': None, 'sites': [38]},
    {'symbol': 'FX_OPERATION_09_TABLE', 'target': 1, 'width': 4, 'delta': 0, 'sites': [53]},
    {'symbol': 'FX_ERROR', 'target': 2, 'width': 2, 'delta': None, 'sites': [80, 127, 146]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 57, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 57, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 97, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 134, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 134, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': 87, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': 57, 'sites': [24]},
    {'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4, 'delta': 150, 'sites': [28]},
],
}
FX09_INTERIORS={'FUNCTION_29C68': 1235, 'FUNCTION_2AB24': 3175, 'FUNCTION_289A8': 392}
FX09_TARGET_SOURCES={'FUNCTION_29C68': 'src/game/audio_backend_dispatch_29795.asm', 'FUNCTION_2AB24': 'src/game/audio_backend_dispatch_29ebd.asm', 'FUNCTION_289A8': 'src/game/audio_backend_query_28820.asm'}

def require_fx09_editions(row):
    editions=row.get('editions',[])
    keys=[(e.get('version'),e.get('name')) for e in editions]
    if (type(row.get('size')) is not int or row['size']!=156 or len(keys)!=4 or
            len(set(keys))!=4 or set(keys)!=set(FX09_ANCHORS) or
            any(type(e.get('size',row['size'])) is not int or e.get('size',row['size'])!=156 for e in editions)):
        raise ValueError('FX09 requires four unique complete 156-byte editions')


def fx09_context(blob,manifest,version,name,start):
    key=version,name;identity=TARGETS.get(key)
    if identity is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:
        raise ValueError('FX09 requires a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('FX09 manifest identity differs')
    layout,pages,data_at=parse(blob);bound=min(layout.code_size,len(blob)-data_at);starts={}
    for source,(at,size,digest) in FX09_ANCHORS[key].items():
        matches=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(matches)!=1:raise ValueError('FX09 requires unique full contexts')
        p,a=matches[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=data_at+at or not 0<=at<=bound-size:
            raise ValueError('Sliced or displaced FX09 context')
        code=blob[data_at+at:data_at+at+size]
        if hashlib.sha256(code).hexdigest()!=digest:raise ValueError('Complete FX09 context bytes differ')
        expected={}
        for field in FX09_CONTEXT_FIELDS[source]:
            for site in field['sites']:
                target=int.from_bytes(code[site:site+4],'little');obj=field['target'];width=field['width']
                limit=layout.code_size if obj==1 else layout.data_size
                if not 0<=target<=limit-4 or (width==2 and target>0xffff):raise ValueError('FX09 context target outside object')
                expected[site]=(obj,target,width)
        require_canonical_page_fixups(pages,at,size,expected);starts[source]=at
    if starts['src/game/fx_operation_09.asm']!=start:raise ValueError('Displaced FX09 public')
    heap=heap_tail_targets(blob,manifest,version,name)
    device=heap['HEAP_LAST_REGION']+20
    data_start=data_at+layout.code_pages*4096;stored=(layout.data_pages-1)*4096+layout.final_page_size
    if device%4 or not 0<=device<=min(stored,layout.data_size,0x10000)-4 or blob[data_start+device:data_start+device+4]!=bytes.fromhex('ffffffff'):
        raise ValueError('FX device is not the aligned initialized DATA slot')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+device,4)
    error=device+4
    if not 0<=error<=min(stored,layout.data_size,0x10000)-4 or blob[data_start+error:data_start+error+4]!=bytes(4):
        raise ValueError('FX error is not the initialized adjacent DATA slot')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+error,4)
    targets={'FX_DEVICE':device,'FX_ERROR':error}
    for define,delta in FX09_INTERIORS.items():
        parent=FX09_TARGET_SOURCES[define]
        targets[define]=starts[parent]+delta
    return targets


def fx09_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import Fx09Fragment,FX09_PUBLIC,FX09_TEMPLATE,FX09_BINDINGS
    entry=REPLACEMENTS['src/game/fx_operation_09.asm']
    if (type(fragment) is not Fx09Fragment or fragment.data!=FX09_TEMPLATE or fragment.bindings!=FX09_BINDINGS or
            fragment.internal_targets!=Fx09Fragment.internal_targets or entry.get('symbol')!=FX09_PUBLIC or entry.get('size')!=156 or
            entry.get('entry_offset')!=32 or entry.get('data_ranges')!=[[0,32]] or entry.get('kind','code')!='code' or defines.get('CODE_BASE')!=start):
        raise ValueError('Wrong complete FX09 fragment or attribution')
    if row['source']!='fx_operation_09' or row['size']!=156 or edition.get('size',156)!=156 or edition.get('fields',row['fields'])!=FX09_CONTEXT_FIELDS['src/game/fx_operation_09.asm']:
        raise ValueError('Wrong complete FX09 relocation layout')
    manifest=game_manifest()
    targets=fx09_context(blob,manifest,version,name,start);expected={};absolute=[];relative=[]
    for b in fragment.bindings:
        target=targets[b.define]
        if b.kind=='rel32':
            if edition.get('calls',{}).get(b.define)!=target-start or defines.get(b.define)!=target-start:raise ValueError('Wrong FX09 native call')
            relative.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,code_offset=target,interior_offset=FX09_INTERIORS[b.define]))
        else:
            if edition.get('values',{}).get(b.define)!=target or (b.define in defines and defines[b.define]!=target):raise ValueError('Wrong FX09 device target')
            defines[b.define]=target;expected[b.offset]=(2,target,2)
            absolute.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,target_object=2,target_offset=target,record_width=2))
    for site,delta in fragment.internal_targets:
        expected[site]=(1,start+delta,4)
        absolute.append(dict(offset=site,symbol='CODE_BASE',target_source='src/game/fx_operation_09.asm',target_object=1,target_offset=start+delta,record_width=4,internal=True))
    if 'FX_OPERATION_09_TABLE' in defines and defines['FX_OPERATION_09_TABLE']!=start:raise ValueError('Wrong FX09 table base')
    defines['FX_OPERATION_09_TABLE']=start
    _,pages,_=parse(blob);require_canonical_page_fixups(pages,start,156,expected)
    return expected,absolute,relative



FX01_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/audio_backend_dispatch_29ebd.asm': (171405,
                                                                                        3683,
                                                                                        'ec61539e825a4c24b84aca4d86df1f8d19486d9fc3c9561b5ae4abdcae7bbbbe'),
                                          'src/game/audio_backend_dispatch_2ad20.asm': (175088,
                                                                                        1198,
                                                                                        'e2af7c1ade704959bb9ceae79f17ade51a295f015e190680d65045bca0a218d6'),
                                          'src/game/audio_backend_query_28820.asm': (165616,
                                                                                     1297,
                                                                                     'a61ca742720570d253b85e6bf09bb4aa874f9ba752ae5e6652c70717a8f0fb6f'),
                                          'src/game/audio_backend_query_2b1d0.asm': (176288,
                                                                                     832,
                                                                                     'd74070f4a474d870d260e31a70b37d7b57dc65010157acc0714f444b2350c066'),
                                          'src/game/fx_operation_01.asm': (146696,
                                                                           136,
                                                                           'c880d71ffdd08057e8b7322552dfff7b248e5592fc23d184761f1ed7d134d93e')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/audio_backend_dispatch_29ebd.asm': (139645,
                                                                                        3683,
                                                                                        '0c7d4febbc7f675eee6a5280e812460d2dc8631ed2a6d708280fb9cf28c325a6'),
                                          'src/game/audio_backend_dispatch_2ad20.asm': (143328,
                                                                                        1198,
                                                                                        '9b1981b4f89e44278808dcfd7d1a6d735d32e1c436dbb201878a3a359809248a'),
                                          'src/game/audio_backend_query_28820.asm': (133856,
                                                                                     1297,
                                                                                     'c67f57eff4fa2073cd916a4636440396e143f3de0dff4998ce55a2b0fd40e53d'),
                                          'src/game/audio_backend_query_2b1d0.asm': (144528,
                                                                                     832,
                                                                                     'b1239c0719c2d48f25a84cd9a4ee71e66e21bef3881507c26fe80d75da45873e'),
                                          'src/game/fx_operation_01.asm': (114984,
                                                                           136,
                                                                           'b5eea47ce6098fc9cd7b0b4ef2e988310e0c334ac3d4d35441543674c8947acc')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/audio_backend_dispatch_29ebd.asm': (171709,
                                                                                 3683,
                                                                                 '5be43fb97a2cf5ea37a064ffb912f08566dd4090a54a0d192864435ea5ffb2a2'),
                                   'src/game/audio_backend_dispatch_2ad20.asm': (175392,
                                                                                 1198,
                                                                                 'bd2f6f89865ecbd3f731f921220405019c5129b46aa4aa1e5e4ecdad69bbfaba'),
                                   'src/game/audio_backend_query_28820.asm': (165920,
                                                                              1297,
                                                                              'da92b1d216ec7c6ad78fbcbddbeb5a0b0a15cd053e8a8ead05a399ddd0bb3c7c'),
                                   'src/game/audio_backend_query_2b1d0.asm': (176592,
                                                                              832,
                                                                              'f5ffab3d9686fa04f4608591dbcc76406d8a9cf32c8b459fa9354291f2ad3070'),
                                   'src/game/fx_operation_01.asm': (147064,
                                                                    136,
                                                                    '5e359c631f7d1976d5861d44f60a699ffe8230a6a8c3d40402aaecab74812cab')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/audio_backend_dispatch_29ebd.asm': (139677,
                                                                                 3683,
                                                                                 '864652091b742a761963a01095ad3ff53b8a965dc59da75c2765a6b1c9f2069b'),
                                   'src/game/audio_backend_dispatch_2ad20.asm': (143360,
                                                                                 1198,
                                                                                 '27139d3c3c025f2360cca5c0f82cad3d4791fc8a36bb3233b738cee80f25b5cb'),
                                   'src/game/audio_backend_query_28820.asm': (133888,
                                                                              1297,
                                                                              'b247deb01a58409a0b6a140ad07db5c6b1ef2db3cd6c9966d01c8dcda430baa9'),
                                   'src/game/audio_backend_query_2b1d0.asm': (144560,
                                                                              832,
                                                                              'ae1c1aa695f1daae1e86fb848ea765c497e6f48fc6194d5d8ef49b1bfbdf0c7a'),
                                   'src/game/fx_operation_01.asm': (115064,
                                                                    136,
                                                                    'e74529544428b0b972e25ff8f50b07f78b0aa534690c68f451458ab27772b3f4')}}
FX01_CONTEXT_FIELDS={
'src/game/audio_backend_dispatch_29ebd.asm': [
    {'symbol': 'CODE_29EBD', 'target': 1, 'width': 4, 'delta': 0, 'sites': [234]},
    {'symbol': 'STATE_EEBF4', 'target': 2, 'width': 4, 'delta': None, 'sites': [407, 2966]},
    {'symbol': 'STATE_1F6C', 'target': 2, 'width': 2, 'delta': None, 'sites': [483, 866, 1631, 2096, 2235, 2268, 2319]},
    {'symbol': 'STATE_1FB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [502, 539, 843, 885, 1667, 1692, 1779, 1927, 1965, 1986, 2007, 2019, 2029, 2254, 2280]},
    {'symbol': 'STATE_1F98', 'target': 2, 'width': 2, 'delta': None, 'sites': [786, 1805, 2451]},
    {'symbol': 'STATE_1F94', 'target': 2, 'width': 2, 'delta': None, 'sites': [800, 1797, 2292, 2446]},
    {'symbol': 'STATE_EC7EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [958, 1445, 1454]},
    {'symbol': 'STATE_EC7ED', 'target': 2, 'width': 4, 'delta': None, 'sites': [965, 1475]},
    {'symbol': 'STATE_1F68', 'target': 2, 'width': 2, 'delta': None, 'sites': [1024, 1074, 1226, 1341, 1349]},
    {'symbol': 'STATE_1F88', 'target': 2, 'width': 2, 'delta': None, 'sites': [1057]},
    {'symbol': 'STATE_EEBEC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1149, 1191, 1743, 2954]},
    {'symbol': 'STATE_1F64', 'target': 2, 'width': 2, 'delta': None, 'sites': [1244]},
    {'symbol': 'STATE_EEBF0', 'target': 2, 'width': 4, 'delta': None, 'sites': [1288, 1316, 1709, 1721, 1737, 2948]},
    {'symbol': 'STATE_EC9CC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1460]},
    {'symbol': 'STATE_EC9EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1466]},
    {'symbol': 'STATE_EC80D', 'target': 2, 'width': 4, 'delta': None, 'sites': [1484]},
    {'symbol': 'STATE_EC9AD', 'target': 2, 'width': 4, 'delta': None, 'sites': [1491]},
    {'symbol': 'STATE_ECA0D', 'target': 2, 'width': 4, 'delta': None, 'sites': [1499]},
    {'symbol': 'STATE_1F74', 'target': 2, 'width': 2, 'delta': None, 'sites': [1574, 1602, 2199]},
    {'symbol': 'STATE_1FB0', 'target': 2, 'width': 2, 'delta': None, 'sites': [1608, 2081]},
    {'symbol': 'STATE_1F90', 'target': 2, 'width': 2, 'delta': None, 'sites': [1654, 1758, 1846, 2412, 2441]},
    {'symbol': 'STATE_EEC00', 'target': 2, 'width': 4, 'delta': None, 'sites': [1749, 2972]},
    {'symbol': 'STATE_1F78', 'target': 2, 'width': 2, 'delta': None, 'sites': [1790, 2436]},
    {'symbol': 'STATE_1F9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [1812, 1841, 2456]},
    {'symbol': 'STATE_1FA0', 'target': 2, 'width': 2, 'delta': None, 'sites': [1820, 1836, 2461]},
    {'symbol': 'STATE_EEBFC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1875, 2039, 2428, 2978]},
    {'symbol': 'STATE_1F70', 'target': 2, 'width': 2, 'delta': None, 'sites': [2075, 2313, 2361]},
    {'symbol': 'STATE_EEBF8', 'target': 2, 'width': 4, 'delta': None, 'sites': [2086, 2960]},
    {'symbol': 'STATE_1F84', 'target': 2, 'width': 2, 'delta': None, 'sites': [2143]},
    {'symbol': 'STATE_EC7AC', 'target': 2, 'width': 4, 'delta': None, 'sites': [2162, 2477]},
    {'symbol': 'STATE_1F7C', 'target': 2, 'width': 2, 'delta': None, 'sites': [2168]},
    {'symbol': 'STATE_EEC0C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2522, 2594, 2913]},
    {'symbol': 'STATE_EEC10', 'target': 2, 'width': 4, 'delta': None, 'sites': [2585, 2602, 2907]},
    {'symbol': 'STATE_EED14', 'target': 2, 'width': 4, 'delta': None, 'sites': [2626, 2700, 3021, 3467]},
    {'symbol': 'STATE_EED18', 'target': 2, 'width': 4, 'delta': None, 'sites': [2631, 3026]},
    {'symbol': 'STATE_EED10', 'target': 2, 'width': 4, 'delta': None, 'sites': [2647, 3016, 3043, 3574]},
    {'symbol': 'STATE_EED0C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2652, 3011, 3048, 3556, 3569]},
    {'symbol': 'STATE_1FC8', 'target': 2, 'width': 2, 'delta': None, 'sites': [2670, 2682]},
    {'symbol': 'STATE_1FCC', 'target': 2, 'width': 2, 'delta': None, 'sites': [2727, 2822, 2849, 3111, 3167, 3198, 3334, 3519, 3547]},
    {'symbol': 'STATE_EED2C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2772, 2869, 3038]},
    {'symbol': 'STATE_EED30', 'target': 2, 'width': 4, 'delta': None, 'sites': [2878]},
    {'symbol': 'STATE_EEC18', 'target': 2, 'width': 4, 'delta': None, 'sites': [2919]},
    {'symbol': 'STATE_EEC14', 'target': 2, 'width': 4, 'delta': None, 'sites': [2925]},
    {'symbol': 'STATE_EEBE8', 'target': 2, 'width': 4, 'delta': None, 'sites': [2936]},
    {'symbol': 'STATE_EEBE4', 'target': 2, 'width': 4, 'delta': None, 'sites': [2942]},
    {'symbol': 'STATE_EEC08', 'target': 2, 'width': 4, 'delta': None, 'sites': [2984]},
    {'symbol': 'STATE_EEC04', 'target': 2, 'width': 4, 'delta': None, 'sites': [2990]},
    {'symbol': 'STATE_EED1C', 'target': 2, 'width': 4, 'delta': None, 'sites': [3002]},
    {'symbol': 'STATE_D8C', 'target': 2, 'width': 2, 'delta': None, 'sites': [3231]},
    {'symbol': 'STATE_D94', 'target': 2, 'width': 2, 'delta': None, 'sites': [3237]},
    {'symbol': 'STATE_D9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [3245, 3251]},
    {'symbol': 'STATE_1FB8', 'target': 2, 'width': 2, 'delta': None, 'sites': [3303, 3389, 3404]},
    {'symbol': 'STATE_1FBC', 'target': 2, 'width': 2, 'delta': None, 'sites': [3443, 3494, 3602, 3620, 3631, 3655, 3661, 3669]},
    {'symbol': 'STATE_1FC0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3456]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 126, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 136, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 183, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 193, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 193, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': 193, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': 238, 'sites': [24]},
    {'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4, 'delta': 255, 'sites': [28]},
    {'symbol': 'TABLE_TARGET_8', 'target': 1, 'width': 4, 'delta': 193, 'sites': [32]},
    {'symbol': 'TABLE_TARGET_9', 'target': 1, 'width': 4, 'delta': 296, 'sites': [36]},
],
'src/game/audio_backend_dispatch_2ad20.asm': [
    {'symbol': 'CODE_2AD20', 'target': 1, 'width': 4, 'delta': 0, 'sites': [150]},
    {'symbol': 'STATE_1FCC', 'target': 2, 'width': 2, 'delta': None, 'sites': [479, 1007]},
    {'symbol': 'STATE_DA4', 'target': 2, 'width': 2, 'delta': None, 'sites': [562]},
    {'symbol': 'STATE_DAC', 'target': 2, 'width': 2, 'delta': None, 'sites': [568]},
    {'symbol': 'STATE_DB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [576, 582]},
    {'symbol': 'CODE_2A880', 'target': 1, 'width': 4, 'delta': -1184, 'sites': [626]},
    {'symbol': 'STATE_F348C', 'target': 2, 'width': 4, 'delta': None, 'sites': [635]},
    {'symbol': 'STATE_1FB8', 'target': 2, 'width': 2, 'delta': None, 'sites': [662]},
    {'symbol': 'STATE_EED10', 'target': 2, 'width': 4, 'delta': None, 'sites': [710, 940, 1019]},
    {'symbol': 'STATE_EED0C', 'target': 2, 'width': 4, 'delta': None, 'sites': [715, 934, 1030]},
    {'symbol': 'STATE_EED18', 'target': 2, 'width': 4, 'delta': None, 'sites': [762, 952]},
    {'symbol': 'STATE_EED14', 'target': 2, 'width': 4, 'delta': None, 'sites': [767, 946]},
    {'symbol': 'STATE_EEC10', 'target': 2, 'width': 4, 'delta': None, 'sites': [786, 836]},
    {'symbol': 'STATE_EEC0C', 'target': 2, 'width': 4, 'delta': None, 'sites': [797, 842]},
    {'symbol': 'STATE_EEC18', 'target': 2, 'width': 4, 'delta': None, 'sites': [848]},
    {'symbol': 'STATE_EEC14', 'target': 2, 'width': 4, 'delta': None, 'sites': [854]},
    {'symbol': 'STATE_EEBE8', 'target': 2, 'width': 4, 'delta': None, 'sites': [863]},
    {'symbol': 'STATE_EEBE4', 'target': 2, 'width': 4, 'delta': None, 'sites': [869]},
    {'symbol': 'STATE_EEBF0', 'target': 2, 'width': 4, 'delta': None, 'sites': [875]},
    {'symbol': 'STATE_EEBEC', 'target': 2, 'width': 4, 'delta': None, 'sites': [881]},
    {'symbol': 'STATE_EEBF8', 'target': 2, 'width': 4, 'delta': None, 'sites': [887]},
    {'symbol': 'STATE_EEBF4', 'target': 2, 'width': 4, 'delta': None, 'sites': [893]},
    {'symbol': 'STATE_EEC00', 'target': 2, 'width': 4, 'delta': None, 'sites': [899]},
    {'symbol': 'STATE_EEBFC', 'target': 2, 'width': 4, 'delta': None, 'sites': [905]},
    {'symbol': 'STATE_EEC08', 'target': 2, 'width': 4, 'delta': None, 'sites': [911]},
    {'symbol': 'STATE_EEC04', 'target': 2, 'width': 4, 'delta': None, 'sites': [917]},
    {'symbol': 'STATE_EED24', 'target': 2, 'width': 4, 'delta': None, 'sites': [958]},
    {'symbol': 'STATE_EED28', 'target': 2, 'width': 4, 'delta': None, 'sites': [974, 988]},
    {'symbol': 'STATE_EED2C', 'target': 2, 'width': 4, 'delta': None, 'sites': [982]},
    {'symbol': 'STATE_EED1C', 'target': 2, 'width': 4, 'delta': None, 'sites': [1014]},
    {'symbol': 'STATE_1FC8', 'target': 2, 'width': 2, 'delta': None, 'sites': [1061, 1151]},
    {'symbol': 'STATE_1FC4', 'target': 2, 'width': 2, 'delta': None, 'sites': [1074, 1098, 1157, 1171, 1192]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 154, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 166, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 220, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 228, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 228, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': 228, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': 235, 'sites': [24]},
    {'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4, 'delta': 257, 'sites': [28]},
    {'symbol': 'TABLE_TARGET_8', 'target': 1, 'width': 4, 'delta': 228, 'sites': [32]},
    {'symbol': 'TABLE_TARGET_9', 'target': 1, 'width': 4, 'delta': 301, 'sites': [36]},
],
'src/game/audio_backend_query_28820.asm': [
    {'symbol': 'CODE_28820', 'target': 1, 'width': 4, 'delta': 0, 'sites': [32, 53]},
    {'symbol': 'STATE_1F3C', 'target': 2, 'width': 2, 'delta': None, 'sites': [37, 216, 429, 663, 1150, 1222, 1290]},
    {'symbol': 'STATE_BB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [58]},
    {'symbol': 'STATE_BC4', 'target': 2, 'width': 2, 'delta': None, 'sites': [64]},
    {'symbol': 'STATE_BEC', 'target': 2, 'width': 2, 'delta': None, 'sites': [70]},
    {'symbol': 'STATE_C14', 'target': 2, 'width': 2, 'delta': None, 'sites': [76]},
    {'symbol': 'STATE_1F34', 'target': 2, 'width': 2, 'delta': None, 'sites': [189, 378, 404, 615, 672, 683, 690, 701, 1036, 1050, 1106, 1172, 1244]},
    {'symbol': 'STATE_1F20', 'target': 2, 'width': 2, 'delta': None, 'sites': [197, 245, 416, 495, 732]},
    {'symbol': 'STATE_1F24', 'target': 2, 'width': 2, 'delta': None, 'sites': [251, 304, 321, 737]},
    {'symbol': 'STATE_EC780', 'target': 2, 'width': 4, 'delta': None, 'sites': [257, 364, 371, 723, 1062]},
    {'symbol': 'STATE_EC78C', 'target': 2, 'width': 4, 'delta': None, 'sites': [265, 645, 718]},
    {'symbol': 'STATE_1F28', 'target': 2, 'width': 2, 'delta': None, 'sites': [273, 287, 1081, 1217]},
    {'symbol': 'STATE_EC77C', 'target': 2, 'width': 4, 'delta': None, 'sites': [281, 746]},
    {'symbol': 'STATE_EC784', 'target': 2, 'width': 4, 'delta': None, 'sites': [346, 763]},
    {'symbol': 'STATE_1F2C', 'target': 2, 'width': 2, 'delta': None, 'sites': [468, 610, 629, 788]},
    {'symbol': 'STATE_EC788', 'target': 2, 'width': 4, 'delta': None, 'sites': [474, 605, 794]},
    {'symbol': 'STATE_1F38', 'target': 2, 'width': 2, 'delta': None, 'sites': [1095, 1142, 1212, 1236, 1280]},
    {'symbol': 'STATE_1F30', 'target': 2, 'width': 2, 'delta': None, 'sites': [1116, 1131, 1199, 1254, 1269]},
    {'symbol': 'CODE_2894C', 'target': 1, 'width': 4, 'delta': 300, 'sites': [1184]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 36, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 36, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 57, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 63, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 69, 'sites': [16]},
],
'src/game/audio_backend_query_2b1d0.asm': [
    {'symbol': 'CODE_2B1D0', 'target': 1, 'width': 4, 'delta': 0, 'sites': [32, 53]},
    {'symbol': 'STATE_1FE4', 'target': 2, 'width': 2, 'delta': None, 'sites': [37, 116, 482, 682, 764, 825]},
    {'symbol': 'STATE_DBC', 'target': 2, 'width': 2, 'delta': None, 'sites': [58]},
    {'symbol': 'STATE_DC8', 'target': 2, 'width': 2, 'delta': None, 'sites': [64]},
    {'symbol': 'STATE_DEC', 'target': 2, 'width': 2, 'delta': None, 'sites': [70]},
    {'symbol': 'STATE_E14', 'target': 2, 'width': 2, 'delta': None, 'sites': [76]},
    {'symbol': 'STATE_1FDC', 'target': 2, 'width': 2, 'delta': None, 'sites': [89, 207, 443, 492, 503, 510, 521, 579, 594, 651, 714, 792]},
    {'symbol': 'STATE_1FD0', 'target': 2, 'width': 2, 'delta': None, 'sites': [97, 147, 305, 341, 357, 572]},
    {'symbol': 'STATE_EF1C0', 'target': 2, 'width': 4, 'delta': None, 'sites': [153, 429, 436, 536, 551, 606]},
    {'symbol': 'STATE_EF1C8', 'target': 2, 'width': 4, 'delta': None, 'sites': [159, 464, 557]},
    {'symbol': 'STATE_EF1C4', 'target': 2, 'width': 4, 'delta': None, 'sites': [167, 363, 371]},
    {'symbol': 'STATE_1FD4', 'target': 2, 'width': 2, 'delta': None, 'sites': [175, 189, 625, 752]},
    {'symbol': 'STATE_EF1BC', 'target': 2, 'width': 4, 'delta': None, 'sites': [183, 566]},
    {'symbol': 'STATE_EF1CC', 'target': 2, 'width': 4, 'delta': None, 'sites': [218, 319, 542]},
    {'symbol': 'STATE_EEFBC', 'target': 2, 'width': 4, 'delta': None, 'sites': [230]},
    {'symbol': 'STATE_EEFB2', 'target': 2, 'width': 4, 'delta': None, 'sites': [247]},
    {'symbol': 'STATE_EEFB4', 'target': 2, 'width': 4, 'delta': None, 'sites': [256]},
    {'symbol': 'STATE_EEFB6', 'target': 2, 'width': 4, 'delta': None, 'sites': [265]},
    {'symbol': 'STATE_EEFB8', 'target': 2, 'width': 4, 'delta': None, 'sites': [274]},
    {'symbol': 'STATE_EEFBA', 'target': 2, 'width': 4, 'delta': None, 'sites': [283, 336]},
    {'symbol': 'STATE_1FE0', 'target': 2, 'width': 2, 'delta': None, 'sites': [640, 674, 758, 784, 815]},
    {'symbol': 'STATE_1FD8', 'target': 2, 'width': 2, 'delta': None, 'sites': [661, 741, 802]},
    {'symbol': 'CODE_2B2FC', 'target': 1, 'width': 4, 'delta': 300, 'sites': [729]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 36, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 36, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 57, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 63, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 69, 'sites': [16]},
],
'src/game/fx_operation_01.asm': [
    {'symbol': 'FX_DEVICE', 'target': 2, 'width': 2, 'delta': None, 'sites': [35]},
    {'symbol': 'FX_OPERATION_01_TABLE', 'target': 1, 'width': 4, 'delta': 0, 'sites': [50]},
    {'symbol': 'FX_ERROR', 'target': 2, 'width': 2, 'delta': None, 'sites': [77, 118]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 54, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 54, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 96, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 116, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 116, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': 86, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': 54, 'sites': [24]},
    {'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4, 'delta': 106, 'sites': [28]},
],
}
FX01_INTERIORS={'FUNCTION_2A770': 2227, 'FUNCTION_2B1B0': 1168, 'FUNCTION_28CF0': 1232, 'FUNCTION_2B4DC': 780}
FX01_TARGET_SOURCES={'FUNCTION_2A770': 'src/game/audio_backend_dispatch_29ebd.asm', 'FUNCTION_2B1B0': 'src/game/audio_backend_dispatch_2ad20.asm', 'FUNCTION_28CF0': 'src/game/audio_backend_query_28820.asm', 'FUNCTION_2B4DC': 'src/game/audio_backend_query_2b1d0.asm'}

def require_fx01_editions(row):
    editions=row.get('editions',[])
    keys=[(e.get('version'),e.get('name')) for e in editions]
    if (type(row.get('size')) is not int or row['size']!=136 or len(keys)!=4 or
            len(set(keys))!=4 or set(keys)!=set(FX01_ANCHORS) or
            any(type(e.get('size',row['size'])) is not int or e.get('size',row['size'])!=136 for e in editions)):
        raise ValueError('FX01 requires four unique complete 136-byte editions')


def fx01_context(blob,manifest,version,name,start):
    key=version,name;identity=TARGETS.get(key)
    if identity is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:
        raise ValueError('FX01 requires a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('FX01 manifest identity differs')
    layout,pages,data_at=parse(blob);bound=min(layout.code_size,len(blob)-data_at);starts={}
    for source,(at,size,digest) in FX01_ANCHORS[key].items():
        matches=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(matches)!=1:raise ValueError('FX01 requires unique full contexts')
        p,a=matches[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=data_at+at or not 0<=at<=bound-size:
            raise ValueError('Sliced or displaced FX01 context')
        code=blob[data_at+at:data_at+at+size]
        if hashlib.sha256(code).hexdigest()!=digest:raise ValueError('Complete FX01 context bytes differ')
        expected={}
        for field in FX01_CONTEXT_FIELDS[source]:
            for site in field['sites']:
                target=int.from_bytes(code[site:site+4],'little');obj=field['target'];width=field['width']
                limit=layout.code_size if obj==1 else layout.data_size
                if not 0<=target<=limit-4 or (width==2 and target>0xffff):raise ValueError('FX01 context target outside object')
                expected[site]=(obj,target,width)
        require_canonical_page_fixups(pages,at,size,expected);starts[source]=at
    if starts['src/game/fx_operation_01.asm']!=start:raise ValueError('Displaced FX01 public')
    heap=heap_tail_targets(blob,manifest,version,name)
    device=heap['HEAP_LAST_REGION']+20
    data_start=data_at+layout.code_pages*4096;stored=(layout.data_pages-1)*4096+layout.final_page_size
    if device%4 or not 0<=device<=min(stored,layout.data_size,0x10000)-4 or blob[data_start+device:data_start+device+4]!=bytes.fromhex('ffffffff'):
        raise ValueError('FX device is not the aligned initialized DATA slot')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+device,4)
    error=device+4
    if not 0<=error<=min(stored,layout.data_size,0x10000)-4 or blob[data_start+error:data_start+error+4]!=bytes(4):
        raise ValueError('FX error is not the initialized adjacent DATA slot')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+error,4)
    targets={'FX_DEVICE':device,'FX_ERROR':error}
    for define,delta in FX01_INTERIORS.items():
        parent=FX01_TARGET_SOURCES[define]
        targets[define]=starts[parent]+delta
    return targets


def fx01_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import Fx01Fragment,FX01_PUBLIC,FX01_TEMPLATE,FX01_BINDINGS
    entry=REPLACEMENTS['src/game/fx_operation_01.asm']
    if (type(fragment) is not Fx01Fragment or fragment.data!=FX01_TEMPLATE or fragment.bindings!=FX01_BINDINGS or
            fragment.internal_targets!=Fx01Fragment.internal_targets or entry.get('symbol')!=FX01_PUBLIC or entry.get('size')!=136 or
            entry.get('entry_offset')!=32 or entry.get('data_ranges')!=[[0,32]] or entry.get('kind','code')!='code' or defines.get('CODE_BASE')!=start):
        raise ValueError('Wrong complete FX01 fragment or attribution')
    if row['source']!='fx_operation_01' or row['size']!=136 or edition.get('size',136)!=136 or edition.get('fields',row['fields'])!=FX01_CONTEXT_FIELDS['src/game/fx_operation_01.asm']:
        raise ValueError('Wrong complete FX01 relocation layout')
    manifest=game_manifest()
    targets=fx01_context(blob,manifest,version,name,start);expected={};absolute=[];relative=[]
    for b in fragment.bindings:
        target=targets[b.define]
        if b.kind=='rel32':
            if edition.get('calls',{}).get(b.define)!=target-start or defines.get(b.define)!=target-start:raise ValueError('Wrong FX01 native call')
            relative.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,code_offset=target,interior_offset=FX01_INTERIORS[b.define]))
        else:
            if edition.get('values',{}).get(b.define)!=target or (b.define in defines and defines[b.define]!=target):raise ValueError('Wrong FX01 device target')
            defines[b.define]=target;expected[b.offset]=(2,target,2)
            absolute.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,target_object=2,target_offset=target,record_width=2))
    for site,delta in fragment.internal_targets:
        expected[site]=(1,start+delta,4)
        absolute.append(dict(offset=site,symbol='CODE_BASE',target_source='src/game/fx_operation_01.asm',target_object=1,target_offset=start+delta,record_width=4,internal=True))
    if 'FX_OPERATION_01_TABLE' in defines and defines['FX_OPERATION_01_TABLE']!=start:raise ValueError('Wrong FX01 table base')
    defines['FX_OPERATION_01_TABLE']=start
    _,pages,_=parse(blob);require_canonical_page_fixups(pages,start,136,expected)
    return expected,absolute,relative


FX12_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (169573,
                                                                                        1344,
                                                                                        '62716a2b7240c3055c7d531d038c13b4741eabb1742bdb8f8026775fb5fcd8c9'),
                                          'src/game/audio_backend_dispatch_29ebd.asm': (171405,
                                                                                        3683,
                                                                                        'ec61539e825a4c24b84aca4d86df1f8d19486d9fc3c9561b5ae4abdcae7bbbbe'),
                                          'src/game/fx_operation_12.asm': (148376,
                                                                           123,
                                                                           'fb733bd3e5d8a0235749ac79ad66dc7aa62e6d58c35689817baea9784dfd94c8')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (137813,
                                                                                        1344,
                                                                                        'f4bde3ea4ae4cdad26615ba9d5fbfd8b32e9ed915ac30f90fce6f155033ce2a9'),
                                          'src/game/audio_backend_dispatch_29ebd.asm': (139645,
                                                                                        3683,
                                                                                        '0c7d4febbc7f675eee6a5280e812460d2dc8631ed2a6d708280fb9cf28c325a6'),
                                          'src/game/fx_operation_12.asm': (116664,
                                                                           123,
                                                                           'efd3975b29187c73a613ac2c6c8d6f567d13ef700834af185897c05780754dad')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (169877,
                                                                                 1344,
                                                                                 '786db2aedca1c8a1682a7ad5a1d36210fb866a020ed2dcd0acf9e5aea9acfdef'),
                                   'src/game/audio_backend_dispatch_29ebd.asm': (171709,
                                                                                 3683,
                                                                                 '5be43fb97a2cf5ea37a064ffb912f08566dd4090a54a0d192864435ea5ffb2a2'),
                                   'src/game/fx_operation_12.asm': (148744,
                                                                    123,
                                                                    '73aa7ccb8da0acbe394df63205dc80c6f422f2a7a66b6f4c3248ce78c3c61158')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (137845,
                                                                                 1344,
                                                                                 '4ff7c8858a039e46432d07512238ba027043dda50dfc04e92b43a1172fde733c'),
                                   'src/game/audio_backend_dispatch_29ebd.asm': (139677,
                                                                                 3683,
                                                                                 '864652091b742a761963a01095ad3ff53b8a965dc59da75c2765a6b1c9f2069b'),
                                   'src/game/fx_operation_12.asm': (116744,
                                                                    123,
                                                                    '0d640ef8abb7dfaf3a3ba83ca092e50cccffacd2c7dbdc84c2aa815933d664ee')}}
FX12_CONTEXT_FIELDS={
'src/game/audio_backend_dispatch_29795.asm': [
    {'symbol': 'STATE_1F7C', 'target': 2, 'width': 2, 'delta': None, 'sites': [25]},
    {'symbol': 'STATE_1F8C', 'target': 2, 'width': 2, 'delta': None, 'sites': [32]},
    {'symbol': 'STATE_EC7AC', 'target': 2, 'width': 4, 'delta': None, 'sites': [44]},
    {'symbol': 'STATE_1F94', 'target': 2, 'width': 2, 'delta': None, 'sites': [57, 168, 195, 348, 459, 566, 686, 733]},
    {'symbol': 'STATE_1F88', 'target': 2, 'width': 2, 'delta': None, 'sites': [72]},
    {'symbol': 'CODE_29795', 'target': 1, 'width': 4, 'delta': 0, 'sites': [85]},
    {'symbol': 'STATE_1F98', 'target': 2, 'width': 2, 'delta': None, 'sites': [200, 571]},
    {'symbol': 'STATE_1FA0', 'target': 2, 'width': 2, 'delta': None, 'sites': [216, 591, 801]},
    {'symbol': 'STATE_1F9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [221, 596, 722, 772, 796]},
    {'symbol': 'STATE_1FB0', 'target': 2, 'width': 2, 'delta': None, 'sites': [239, 254, 618, 629]},
    {'symbol': 'STATE_1FA8', 'target': 2, 'width': 2, 'delta': None, 'sites': [279, 303]},
    {'symbol': 'STATE_1FA4', 'target': 2, 'width': 2, 'delta': None, 'sites': [289, 309, 321, 326]},
    {'symbol': 'STATE_1F84', 'target': 2, 'width': 2, 'delta': None, 'sites': [295]},
    {'symbol': 'STATE_1FB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [373, 405, 450, 511, 554, 639, 672, 869, 933, 965, 1005, 1033, 1071, 1219]},
    {'symbol': 'STATE_1F6C', 'target': 2, 'width': 2, 'delta': None, 'sites': [389, 431, 492, 653, 854, 914, 1024]},
    {'symbol': 'STATE_1FAC', 'target': 2, 'width': 2, 'delta': None, 'sites': [830, 837, 848, 859, 896]},
    {'symbol': 'STATE_EEBF4', 'target': 2, 'width': 4, 'delta': None, 'sites': [995]},
    {'symbol': 'STATE_EC7EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1306]},
    {'symbol': 'STATE_EC7ED', 'target': 2, 'width': 4, 'delta': None, 'sites': [1314]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 89, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 100, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 111, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 122, 'sites': [12]},
],
'src/game/audio_backend_dispatch_29ebd.asm': [
    {'symbol': 'CODE_29EBD', 'target': 1, 'width': 4, 'delta': 0, 'sites': [234]},
    {'symbol': 'STATE_EEBF4', 'target': 2, 'width': 4, 'delta': None, 'sites': [407, 2966]},
    {'symbol': 'STATE_1F6C', 'target': 2, 'width': 2, 'delta': None, 'sites': [483, 866, 1631, 2096, 2235, 2268, 2319]},
    {'symbol': 'STATE_1FB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [502, 539, 843, 885, 1667, 1692, 1779, 1927, 1965, 1986, 2007, 2019, 2029, 2254, 2280]},
    {'symbol': 'STATE_1F98', 'target': 2, 'width': 2, 'delta': None, 'sites': [786, 1805, 2451]},
    {'symbol': 'STATE_1F94', 'target': 2, 'width': 2, 'delta': None, 'sites': [800, 1797, 2292, 2446]},
    {'symbol': 'STATE_EC7EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [958, 1445, 1454]},
    {'symbol': 'STATE_EC7ED', 'target': 2, 'width': 4, 'delta': None, 'sites': [965, 1475]},
    {'symbol': 'STATE_1F68', 'target': 2, 'width': 2, 'delta': None, 'sites': [1024, 1074, 1226, 1341, 1349]},
    {'symbol': 'STATE_1F88', 'target': 2, 'width': 2, 'delta': None, 'sites': [1057]},
    {'symbol': 'STATE_EEBEC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1149, 1191, 1743, 2954]},
    {'symbol': 'STATE_1F64', 'target': 2, 'width': 2, 'delta': None, 'sites': [1244]},
    {'symbol': 'STATE_EEBF0', 'target': 2, 'width': 4, 'delta': None, 'sites': [1288, 1316, 1709, 1721, 1737, 2948]},
    {'symbol': 'STATE_EC9CC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1460]},
    {'symbol': 'STATE_EC9EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1466]},
    {'symbol': 'STATE_EC80D', 'target': 2, 'width': 4, 'delta': None, 'sites': [1484]},
    {'symbol': 'STATE_EC9AD', 'target': 2, 'width': 4, 'delta': None, 'sites': [1491]},
    {'symbol': 'STATE_ECA0D', 'target': 2, 'width': 4, 'delta': None, 'sites': [1499]},
    {'symbol': 'STATE_1F74', 'target': 2, 'width': 2, 'delta': None, 'sites': [1574, 1602, 2199]},
    {'symbol': 'STATE_1FB0', 'target': 2, 'width': 2, 'delta': None, 'sites': [1608, 2081]},
    {'symbol': 'STATE_1F90', 'target': 2, 'width': 2, 'delta': None, 'sites': [1654, 1758, 1846, 2412, 2441]},
    {'symbol': 'STATE_EEC00', 'target': 2, 'width': 4, 'delta': None, 'sites': [1749, 2972]},
    {'symbol': 'STATE_1F78', 'target': 2, 'width': 2, 'delta': None, 'sites': [1790, 2436]},
    {'symbol': 'STATE_1F9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [1812, 1841, 2456]},
    {'symbol': 'STATE_1FA0', 'target': 2, 'width': 2, 'delta': None, 'sites': [1820, 1836, 2461]},
    {'symbol': 'STATE_EEBFC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1875, 2039, 2428, 2978]},
    {'symbol': 'STATE_1F70', 'target': 2, 'width': 2, 'delta': None, 'sites': [2075, 2313, 2361]},
    {'symbol': 'STATE_EEBF8', 'target': 2, 'width': 4, 'delta': None, 'sites': [2086, 2960]},
    {'symbol': 'STATE_1F84', 'target': 2, 'width': 2, 'delta': None, 'sites': [2143]},
    {'symbol': 'STATE_EC7AC', 'target': 2, 'width': 4, 'delta': None, 'sites': [2162, 2477]},
    {'symbol': 'STATE_1F7C', 'target': 2, 'width': 2, 'delta': None, 'sites': [2168]},
    {'symbol': 'STATE_EEC0C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2522, 2594, 2913]},
    {'symbol': 'STATE_EEC10', 'target': 2, 'width': 4, 'delta': None, 'sites': [2585, 2602, 2907]},
    {'symbol': 'STATE_EED14', 'target': 2, 'width': 4, 'delta': None, 'sites': [2626, 2700, 3021, 3467]},
    {'symbol': 'STATE_EED18', 'target': 2, 'width': 4, 'delta': None, 'sites': [2631, 3026]},
    {'symbol': 'STATE_EED10', 'target': 2, 'width': 4, 'delta': None, 'sites': [2647, 3016, 3043, 3574]},
    {'symbol': 'STATE_EED0C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2652, 3011, 3048, 3556, 3569]},
    {'symbol': 'STATE_1FC8', 'target': 2, 'width': 2, 'delta': None, 'sites': [2670, 2682]},
    {'symbol': 'STATE_1FCC', 'target': 2, 'width': 2, 'delta': None, 'sites': [2727, 2822, 2849, 3111, 3167, 3198, 3334, 3519, 3547]},
    {'symbol': 'STATE_EED2C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2772, 2869, 3038]},
    {'symbol': 'STATE_EED30', 'target': 2, 'width': 4, 'delta': None, 'sites': [2878]},
    {'symbol': 'STATE_EEC18', 'target': 2, 'width': 4, 'delta': None, 'sites': [2919]},
    {'symbol': 'STATE_EEC14', 'target': 2, 'width': 4, 'delta': None, 'sites': [2925]},
    {'symbol': 'STATE_EEBE8', 'target': 2, 'width': 4, 'delta': None, 'sites': [2936]},
    {'symbol': 'STATE_EEBE4', 'target': 2, 'width': 4, 'delta': None, 'sites': [2942]},
    {'symbol': 'STATE_EEC08', 'target': 2, 'width': 4, 'delta': None, 'sites': [2984]},
    {'symbol': 'STATE_EEC04', 'target': 2, 'width': 4, 'delta': None, 'sites': [2990]},
    {'symbol': 'STATE_EED1C', 'target': 2, 'width': 4, 'delta': None, 'sites': [3002]},
    {'symbol': 'STATE_D8C', 'target': 2, 'width': 2, 'delta': None, 'sites': [3231]},
    {'symbol': 'STATE_D94', 'target': 2, 'width': 2, 'delta': None, 'sites': [3237]},
    {'symbol': 'STATE_D9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [3245, 3251]},
    {'symbol': 'STATE_1FB8', 'target': 2, 'width': 2, 'delta': None, 'sites': [3303, 3389, 3404]},
    {'symbol': 'STATE_1FBC', 'target': 2, 'width': 2, 'delta': None, 'sites': [3443, 3494, 3602, 3620, 3631, 3655, 3661, 3669]},
    {'symbol': 'STATE_1FC0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3456]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 126, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 136, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 183, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 193, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 193, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': 193, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': 238, 'sites': [24]},
    {'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4, 'delta': 255, 'sites': [28]},
    {'symbol': 'TABLE_TARGET_8', 'target': 1, 'width': 4, 'delta': 193, 'sites': [32]},
    {'symbol': 'TABLE_TARGET_9', 'target': 1, 'width': 4, 'delta': 296, 'sites': [36]},
],
'src/game/fx_operation_12.asm': [
    {'symbol': 'FX_DEVICE', 'target': 2, 'width': 2, 'delta': None, 'sites': [35]},
    {'symbol': 'FX_OPERATION_12_TABLE', 'target': 1, 'width': 4, 'delta': 0, 'sites': [48]},
    {'symbol': 'FX_ERROR', 'target': 2, 'width': 2, 'delta': None, 'sites': [73, 101, 110]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 52, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 52, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 118, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 108, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 108, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': 80, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': 52, 'sites': [24]},
    {'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4, 'delta': 118, 'sites': [28]},
],
}
FX12_INTERIORS={'FUNCTION_29940': 427, 'FUNCTION_2A9E8': 2859}
FX12_TARGET_SOURCES={'FUNCTION_29940': 'src/game/audio_backend_dispatch_29795.asm', 'FUNCTION_2A9E8': 'src/game/audio_backend_dispatch_29ebd.asm'}

def require_fx12_editions(row):
    editions=row.get('editions',[])
    keys=[(e.get('version'),e.get('name')) for e in editions]
    if (type(row.get('size')) is not int or row['size']!=123 or len(keys)!=4 or
            len(set(keys))!=4 or set(keys)!=set(FX12_ANCHORS) or
            any(type(e.get('size',row['size'])) is not int or e.get('size',row['size'])!=123 for e in editions)):
        raise ValueError('FX12 requires four unique complete 123-byte editions')


def fx12_context(blob,manifest,version,name,start):
    key=version,name;identity=TARGETS.get(key)
    if identity is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:
        raise ValueError('FX12 requires a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('FX12 manifest identity differs')
    layout,pages,data_at=parse(blob);bound=min(layout.code_size,len(blob)-data_at);starts={}
    for source,(at,size,digest) in FX12_ANCHORS[key].items():
        matches=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(matches)!=1:raise ValueError('FX12 requires unique full contexts')
        p,a=matches[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=data_at+at or not 0<=at<=bound-size:
            raise ValueError('Sliced or displaced FX12 context')
        code=blob[data_at+at:data_at+at+size]
        if hashlib.sha256(code).hexdigest()!=digest:raise ValueError('Complete FX12 context bytes differ')
        expected={}
        for field in FX12_CONTEXT_FIELDS[source]:
            for site in field['sites']:
                target=int.from_bytes(code[site:site+4],'little');obj=field['target'];width=field['width']
                limit=layout.code_size if obj==1 else layout.data_size
                if not 0<=target<=limit-4 or (width==2 and target>0xffff):raise ValueError('FX12 context target outside object')
                expected[site]=(obj,target,width)
        require_canonical_page_fixups(pages,at,size,expected);starts[source]=at
    if starts['src/game/fx_operation_12.asm']!=start:raise ValueError('Displaced FX12 public')
    heap=heap_tail_targets(blob,manifest,version,name)
    device=heap['HEAP_LAST_REGION']+20
    data_start=data_at+layout.code_pages*4096;stored=(layout.data_pages-1)*4096+layout.final_page_size
    if device%4 or not 0<=device<=min(stored,layout.data_size,0x10000)-4 or blob[data_start+device:data_start+device+4]!=bytes.fromhex('ffffffff'):
        raise ValueError('FX device is not the aligned initialized DATA slot')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+device,4)
    error=device+4
    if not 0<=error<=min(stored,layout.data_size,0x10000)-4 or blob[data_start+error:data_start+error+4]!=bytes(4):
        raise ValueError('FX error is not the initialized adjacent DATA slot')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+error,4)
    targets={'FX_DEVICE':device,'FX_ERROR':error}
    for define,delta in FX12_INTERIORS.items():
        parent=FX12_TARGET_SOURCES[define]
        targets[define]=starts[parent]+delta
    return targets


def fx12_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import Fx12Fragment,FX12_PUBLIC,FX12_TEMPLATE,FX12_BINDINGS
    entry=REPLACEMENTS['src/game/fx_operation_12.asm']
    if (type(fragment) is not Fx12Fragment or fragment.data!=FX12_TEMPLATE or fragment.bindings!=FX12_BINDINGS or
            fragment.internal_targets!=Fx12Fragment.internal_targets or entry.get('symbol')!=FX12_PUBLIC or entry.get('size')!=123 or
            entry.get('entry_offset')!=32 or entry.get('data_ranges')!=[[0,32]] or entry.get('kind','code')!='code' or defines.get('CODE_BASE')!=start):
        raise ValueError('Wrong complete FX12 fragment or attribution')
    if row['source']!='fx_operation_12' or row['size']!=123 or edition.get('size',123)!=123 or edition.get('fields',row['fields'])!=FX12_CONTEXT_FIELDS['src/game/fx_operation_12.asm']:
        raise ValueError('Wrong complete FX12 relocation layout')
    manifest=game_manifest()
    targets=fx12_context(blob,manifest,version,name,start);expected={};absolute=[];relative=[]
    for b in fragment.bindings:
        target=targets[b.define]
        if b.kind=='rel32':
            if edition.get('calls',{}).get(b.define)!=target-start or defines.get(b.define)!=target-start:raise ValueError('Wrong FX12 native call')
            relative.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,code_offset=target,interior_offset=FX12_INTERIORS[b.define]))
        else:
            if edition.get('values',{}).get(b.define)!=target or (b.define in defines and defines[b.define]!=target):raise ValueError('Wrong FX12 device target')
            defines[b.define]=target;expected[b.offset]=(2,target,2)
            absolute.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,target_object=2,target_offset=target,record_width=2))
    for site,delta in fragment.internal_targets:
        expected[site]=(1,start+delta,4)
        absolute.append(dict(offset=site,symbol='CODE_BASE',target_source='src/game/fx_operation_12.asm',target_object=1,target_offset=start+delta,record_width=4,internal=True))
    if 'FX_OPERATION_12_TABLE' in defines and defines['FX_OPERATION_12_TABLE']!=start:raise ValueError('Wrong FX12 table base')
    defines['FX_OPERATION_12_TABLE']=start
    _,pages,_=parse(blob);require_canonical_page_fixups(pages,start,123,expected)
    return expected,absolute,relative


FX10_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (169573,
                                                                                        1344,
                                                                                        '62716a2b7240c3055c7d531d038c13b4741eabb1742bdb8f8026775fb5fcd8c9'),
                                          'src/game/audio_backend_dispatch_29ebd.asm': (171405,
                                                                                        3683,
                                                                                        'ec61539e825a4c24b84aca4d86df1f8d19486d9fc3c9561b5ae4abdcae7bbbbe'),
                                          'src/game/audio_backend_query_28820.asm': (165616,
                                                                                     1297,
                                                                                     'a61ca742720570d253b85e6bf09bb4aa874f9ba752ae5e6652c70717a8f0fb6f'),
                                          'src/game/audio_backend_query_2b1d0.asm': (176288,
                                                                                     832,
                                                                                     'd74070f4a474d870d260e31a70b37d7b57dc65010157acc0714f444b2350c066'),
                                          'src/game/fx_operation_10.asm': (148084,
                                                                           84,
                                                                           '90755d5190b814cb2acff4ac709fc4e46589ee0cc054ddfe642a6ea3385cd52c')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (137813,
                                                                                        1344,
                                                                                        'f4bde3ea4ae4cdad26615ba9d5fbfd8b32e9ed915ac30f90fce6f155033ce2a9'),
                                          'src/game/audio_backend_dispatch_29ebd.asm': (139645,
                                                                                        3683,
                                                                                        '0c7d4febbc7f675eee6a5280e812460d2dc8631ed2a6d708280fb9cf28c325a6'),
                                          'src/game/audio_backend_query_28820.asm': (133856,
                                                                                     1297,
                                                                                     'c67f57eff4fa2073cd916a4636440396e143f3de0dff4998ce55a2b0fd40e53d'),
                                          'src/game/audio_backend_query_2b1d0.asm': (144528,
                                                                                     832,
                                                                                     'b1239c0719c2d48f25a84cd9a4ee71e66e21bef3881507c26fe80d75da45873e'),
                                          'src/game/fx_operation_10.asm': (116372,
                                                                           84,
                                                                           '4aefd8e8b119e939d33aa25a320bf4008cfac16b9dbb6232704bfee7f1b507d7')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (169877,
                                                                                 1344,
                                                                                 '786db2aedca1c8a1682a7ad5a1d36210fb866a020ed2dcd0acf9e5aea9acfdef'),
                                   'src/game/audio_backend_dispatch_29ebd.asm': (171709,
                                                                                 3683,
                                                                                 '5be43fb97a2cf5ea37a064ffb912f08566dd4090a54a0d192864435ea5ffb2a2'),
                                   'src/game/audio_backend_query_28820.asm': (165920,
                                                                              1297,
                                                                              'da92b1d216ec7c6ad78fbcbddbeb5a0b0a15cd053e8a8ead05a399ddd0bb3c7c'),
                                   'src/game/audio_backend_query_2b1d0.asm': (176592,
                                                                              832,
                                                                              'f5ffab3d9686fa04f4608591dbcc76406d8a9cf32c8b459fa9354291f2ad3070'),
                                   'src/game/fx_operation_10.asm': (148452,
                                                                    84,
                                                                    'bd794e76b3a406667d52ff51e2e71ebfe3bfa41e905605a95ffc391f2b9f29ed')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/audio_backend_dispatch_29795.asm': (137845,
                                                                                 1344,
                                                                                 '4ff7c8858a039e46432d07512238ba027043dda50dfc04e92b43a1172fde733c'),
                                   'src/game/audio_backend_dispatch_29ebd.asm': (139677,
                                                                                 3683,
                                                                                 '864652091b742a761963a01095ad3ff53b8a965dc59da75c2765a6b1c9f2069b'),
                                   'src/game/audio_backend_query_28820.asm': (133888,
                                                                              1297,
                                                                              'b247deb01a58409a0b6a140ad07db5c6b1ef2db3cd6c9966d01c8dcda430baa9'),
                                   'src/game/audio_backend_query_2b1d0.asm': (144560,
                                                                              832,
                                                                              'ae1c1aa695f1daae1e86fb848ea765c497e6f48fc6194d5d8ef49b1bfbdf0c7a'),
                                   'src/game/fx_operation_10.asm': (116452,
                                                                    84,
                                                                    'c27c75cc64ebe7870fd5f585183133602456d539ea50fbc2af07728aaa61367f')}}
FX10_CONTEXT_FIELDS={
'src/game/audio_backend_dispatch_29795.asm': [
    {'symbol': 'STATE_1F7C', 'target': 2, 'width': 2, 'delta': None, 'sites': [25]},
    {'symbol': 'STATE_1F8C', 'target': 2, 'width': 2, 'delta': None, 'sites': [32]},
    {'symbol': 'STATE_EC7AC', 'target': 2, 'width': 4, 'delta': None, 'sites': [44]},
    {'symbol': 'STATE_1F94', 'target': 2, 'width': 2, 'delta': None, 'sites': [57, 168, 195, 348, 459, 566, 686, 733]},
    {'symbol': 'STATE_1F88', 'target': 2, 'width': 2, 'delta': None, 'sites': [72]},
    {'symbol': 'CODE_29795', 'target': 1, 'width': 4, 'delta': 0, 'sites': [85]},
    {'symbol': 'STATE_1F98', 'target': 2, 'width': 2, 'delta': None, 'sites': [200, 571]},
    {'symbol': 'STATE_1FA0', 'target': 2, 'width': 2, 'delta': None, 'sites': [216, 591, 801]},
    {'symbol': 'STATE_1F9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [221, 596, 722, 772, 796]},
    {'symbol': 'STATE_1FB0', 'target': 2, 'width': 2, 'delta': None, 'sites': [239, 254, 618, 629]},
    {'symbol': 'STATE_1FA8', 'target': 2, 'width': 2, 'delta': None, 'sites': [279, 303]},
    {'symbol': 'STATE_1FA4', 'target': 2, 'width': 2, 'delta': None, 'sites': [289, 309, 321, 326]},
    {'symbol': 'STATE_1F84', 'target': 2, 'width': 2, 'delta': None, 'sites': [295]},
    {'symbol': 'STATE_1FB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [373, 405, 450, 511, 554, 639, 672, 869, 933, 965, 1005, 1033, 1071, 1219]},
    {'symbol': 'STATE_1F6C', 'target': 2, 'width': 2, 'delta': None, 'sites': [389, 431, 492, 653, 854, 914, 1024]},
    {'symbol': 'STATE_1FAC', 'target': 2, 'width': 2, 'delta': None, 'sites': [830, 837, 848, 859, 896]},
    {'symbol': 'STATE_EEBF4', 'target': 2, 'width': 4, 'delta': None, 'sites': [995]},
    {'symbol': 'STATE_EC7EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1306]},
    {'symbol': 'STATE_EC7ED', 'target': 2, 'width': 4, 'delta': None, 'sites': [1314]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 89, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 100, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 111, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 122, 'sites': [12]},
],
'src/game/audio_backend_dispatch_29ebd.asm': [
    {'symbol': 'CODE_29EBD', 'target': 1, 'width': 4, 'delta': 0, 'sites': [234]},
    {'symbol': 'STATE_EEBF4', 'target': 2, 'width': 4, 'delta': None, 'sites': [407, 2966]},
    {'symbol': 'STATE_1F6C', 'target': 2, 'width': 2, 'delta': None, 'sites': [483, 866, 1631, 2096, 2235, 2268, 2319]},
    {'symbol': 'STATE_1FB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [502, 539, 843, 885, 1667, 1692, 1779, 1927, 1965, 1986, 2007, 2019, 2029, 2254, 2280]},
    {'symbol': 'STATE_1F98', 'target': 2, 'width': 2, 'delta': None, 'sites': [786, 1805, 2451]},
    {'symbol': 'STATE_1F94', 'target': 2, 'width': 2, 'delta': None, 'sites': [800, 1797, 2292, 2446]},
    {'symbol': 'STATE_EC7EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [958, 1445, 1454]},
    {'symbol': 'STATE_EC7ED', 'target': 2, 'width': 4, 'delta': None, 'sites': [965, 1475]},
    {'symbol': 'STATE_1F68', 'target': 2, 'width': 2, 'delta': None, 'sites': [1024, 1074, 1226, 1341, 1349]},
    {'symbol': 'STATE_1F88', 'target': 2, 'width': 2, 'delta': None, 'sites': [1057]},
    {'symbol': 'STATE_EEBEC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1149, 1191, 1743, 2954]},
    {'symbol': 'STATE_1F64', 'target': 2, 'width': 2, 'delta': None, 'sites': [1244]},
    {'symbol': 'STATE_EEBF0', 'target': 2, 'width': 4, 'delta': None, 'sites': [1288, 1316, 1709, 1721, 1737, 2948]},
    {'symbol': 'STATE_EC9CC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1460]},
    {'symbol': 'STATE_EC9EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1466]},
    {'symbol': 'STATE_EC80D', 'target': 2, 'width': 4, 'delta': None, 'sites': [1484]},
    {'symbol': 'STATE_EC9AD', 'target': 2, 'width': 4, 'delta': None, 'sites': [1491]},
    {'symbol': 'STATE_ECA0D', 'target': 2, 'width': 4, 'delta': None, 'sites': [1499]},
    {'symbol': 'STATE_1F74', 'target': 2, 'width': 2, 'delta': None, 'sites': [1574, 1602, 2199]},
    {'symbol': 'STATE_1FB0', 'target': 2, 'width': 2, 'delta': None, 'sites': [1608, 2081]},
    {'symbol': 'STATE_1F90', 'target': 2, 'width': 2, 'delta': None, 'sites': [1654, 1758, 1846, 2412, 2441]},
    {'symbol': 'STATE_EEC00', 'target': 2, 'width': 4, 'delta': None, 'sites': [1749, 2972]},
    {'symbol': 'STATE_1F78', 'target': 2, 'width': 2, 'delta': None, 'sites': [1790, 2436]},
    {'symbol': 'STATE_1F9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [1812, 1841, 2456]},
    {'symbol': 'STATE_1FA0', 'target': 2, 'width': 2, 'delta': None, 'sites': [1820, 1836, 2461]},
    {'symbol': 'STATE_EEBFC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1875, 2039, 2428, 2978]},
    {'symbol': 'STATE_1F70', 'target': 2, 'width': 2, 'delta': None, 'sites': [2075, 2313, 2361]},
    {'symbol': 'STATE_EEBF8', 'target': 2, 'width': 4, 'delta': None, 'sites': [2086, 2960]},
    {'symbol': 'STATE_1F84', 'target': 2, 'width': 2, 'delta': None, 'sites': [2143]},
    {'symbol': 'STATE_EC7AC', 'target': 2, 'width': 4, 'delta': None, 'sites': [2162, 2477]},
    {'symbol': 'STATE_1F7C', 'target': 2, 'width': 2, 'delta': None, 'sites': [2168]},
    {'symbol': 'STATE_EEC0C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2522, 2594, 2913]},
    {'symbol': 'STATE_EEC10', 'target': 2, 'width': 4, 'delta': None, 'sites': [2585, 2602, 2907]},
    {'symbol': 'STATE_EED14', 'target': 2, 'width': 4, 'delta': None, 'sites': [2626, 2700, 3021, 3467]},
    {'symbol': 'STATE_EED18', 'target': 2, 'width': 4, 'delta': None, 'sites': [2631, 3026]},
    {'symbol': 'STATE_EED10', 'target': 2, 'width': 4, 'delta': None, 'sites': [2647, 3016, 3043, 3574]},
    {'symbol': 'STATE_EED0C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2652, 3011, 3048, 3556, 3569]},
    {'symbol': 'STATE_1FC8', 'target': 2, 'width': 2, 'delta': None, 'sites': [2670, 2682]},
    {'symbol': 'STATE_1FCC', 'target': 2, 'width': 2, 'delta': None, 'sites': [2727, 2822, 2849, 3111, 3167, 3198, 3334, 3519, 3547]},
    {'symbol': 'STATE_EED2C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2772, 2869, 3038]},
    {'symbol': 'STATE_EED30', 'target': 2, 'width': 4, 'delta': None, 'sites': [2878]},
    {'symbol': 'STATE_EEC18', 'target': 2, 'width': 4, 'delta': None, 'sites': [2919]},
    {'symbol': 'STATE_EEC14', 'target': 2, 'width': 4, 'delta': None, 'sites': [2925]},
    {'symbol': 'STATE_EEBE8', 'target': 2, 'width': 4, 'delta': None, 'sites': [2936]},
    {'symbol': 'STATE_EEBE4', 'target': 2, 'width': 4, 'delta': None, 'sites': [2942]},
    {'symbol': 'STATE_EEC08', 'target': 2, 'width': 4, 'delta': None, 'sites': [2984]},
    {'symbol': 'STATE_EEC04', 'target': 2, 'width': 4, 'delta': None, 'sites': [2990]},
    {'symbol': 'STATE_EED1C', 'target': 2, 'width': 4, 'delta': None, 'sites': [3002]},
    {'symbol': 'STATE_D8C', 'target': 2, 'width': 2, 'delta': None, 'sites': [3231]},
    {'symbol': 'STATE_D94', 'target': 2, 'width': 2, 'delta': None, 'sites': [3237]},
    {'symbol': 'STATE_D9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [3245, 3251]},
    {'symbol': 'STATE_1FB8', 'target': 2, 'width': 2, 'delta': None, 'sites': [3303, 3389, 3404]},
    {'symbol': 'STATE_1FBC', 'target': 2, 'width': 2, 'delta': None, 'sites': [3443, 3494, 3602, 3620, 3631, 3655, 3661, 3669]},
    {'symbol': 'STATE_1FC0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3456]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 126, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 136, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 183, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 193, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 193, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': 193, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': 238, 'sites': [24]},
    {'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4, 'delta': 255, 'sites': [28]},
    {'symbol': 'TABLE_TARGET_8', 'target': 1, 'width': 4, 'delta': 193, 'sites': [32]},
    {'symbol': 'TABLE_TARGET_9', 'target': 1, 'width': 4, 'delta': 296, 'sites': [36]},
],
'src/game/audio_backend_query_28820.asm': [
    {'symbol': 'CODE_28820', 'target': 1, 'width': 4, 'delta': 0, 'sites': [32, 53]},
    {'symbol': 'STATE_1F3C', 'target': 2, 'width': 2, 'delta': None, 'sites': [37, 216, 429, 663, 1150, 1222, 1290]},
    {'symbol': 'STATE_BB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [58]},
    {'symbol': 'STATE_BC4', 'target': 2, 'width': 2, 'delta': None, 'sites': [64]},
    {'symbol': 'STATE_BEC', 'target': 2, 'width': 2, 'delta': None, 'sites': [70]},
    {'symbol': 'STATE_C14', 'target': 2, 'width': 2, 'delta': None, 'sites': [76]},
    {'symbol': 'STATE_1F34', 'target': 2, 'width': 2, 'delta': None, 'sites': [189, 378, 404, 615, 672, 683, 690, 701, 1036, 1050, 1106, 1172, 1244]},
    {'symbol': 'STATE_1F20', 'target': 2, 'width': 2, 'delta': None, 'sites': [197, 245, 416, 495, 732]},
    {'symbol': 'STATE_1F24', 'target': 2, 'width': 2, 'delta': None, 'sites': [251, 304, 321, 737]},
    {'symbol': 'STATE_EC780', 'target': 2, 'width': 4, 'delta': None, 'sites': [257, 364, 371, 723, 1062]},
    {'symbol': 'STATE_EC78C', 'target': 2, 'width': 4, 'delta': None, 'sites': [265, 645, 718]},
    {'symbol': 'STATE_1F28', 'target': 2, 'width': 2, 'delta': None, 'sites': [273, 287, 1081, 1217]},
    {'symbol': 'STATE_EC77C', 'target': 2, 'width': 4, 'delta': None, 'sites': [281, 746]},
    {'symbol': 'STATE_EC784', 'target': 2, 'width': 4, 'delta': None, 'sites': [346, 763]},
    {'symbol': 'STATE_1F2C', 'target': 2, 'width': 2, 'delta': None, 'sites': [468, 610, 629, 788]},
    {'symbol': 'STATE_EC788', 'target': 2, 'width': 4, 'delta': None, 'sites': [474, 605, 794]},
    {'symbol': 'STATE_1F38', 'target': 2, 'width': 2, 'delta': None, 'sites': [1095, 1142, 1212, 1236, 1280]},
    {'symbol': 'STATE_1F30', 'target': 2, 'width': 2, 'delta': None, 'sites': [1116, 1131, 1199, 1254, 1269]},
    {'symbol': 'CODE_2894C', 'target': 1, 'width': 4, 'delta': 300, 'sites': [1184]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 36, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 36, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 57, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 63, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 69, 'sites': [16]},
],
'src/game/audio_backend_query_2b1d0.asm': [
    {'symbol': 'CODE_2B1D0', 'target': 1, 'width': 4, 'delta': 0, 'sites': [32, 53]},
    {'symbol': 'STATE_1FE4', 'target': 2, 'width': 2, 'delta': None, 'sites': [37, 116, 482, 682, 764, 825]},
    {'symbol': 'STATE_DBC', 'target': 2, 'width': 2, 'delta': None, 'sites': [58]},
    {'symbol': 'STATE_DC8', 'target': 2, 'width': 2, 'delta': None, 'sites': [64]},
    {'symbol': 'STATE_DEC', 'target': 2, 'width': 2, 'delta': None, 'sites': [70]},
    {'symbol': 'STATE_E14', 'target': 2, 'width': 2, 'delta': None, 'sites': [76]},
    {'symbol': 'STATE_1FDC', 'target': 2, 'width': 2, 'delta': None, 'sites': [89, 207, 443, 492, 503, 510, 521, 579, 594, 651, 714, 792]},
    {'symbol': 'STATE_1FD0', 'target': 2, 'width': 2, 'delta': None, 'sites': [97, 147, 305, 341, 357, 572]},
    {'symbol': 'STATE_EF1C0', 'target': 2, 'width': 4, 'delta': None, 'sites': [153, 429, 436, 536, 551, 606]},
    {'symbol': 'STATE_EF1C8', 'target': 2, 'width': 4, 'delta': None, 'sites': [159, 464, 557]},
    {'symbol': 'STATE_EF1C4', 'target': 2, 'width': 4, 'delta': None, 'sites': [167, 363, 371]},
    {'symbol': 'STATE_1FD4', 'target': 2, 'width': 2, 'delta': None, 'sites': [175, 189, 625, 752]},
    {'symbol': 'STATE_EF1BC', 'target': 2, 'width': 4, 'delta': None, 'sites': [183, 566]},
    {'symbol': 'STATE_EF1CC', 'target': 2, 'width': 4, 'delta': None, 'sites': [218, 319, 542]},
    {'symbol': 'STATE_EEFBC', 'target': 2, 'width': 4, 'delta': None, 'sites': [230]},
    {'symbol': 'STATE_EEFB2', 'target': 2, 'width': 4, 'delta': None, 'sites': [247]},
    {'symbol': 'STATE_EEFB4', 'target': 2, 'width': 4, 'delta': None, 'sites': [256]},
    {'symbol': 'STATE_EEFB6', 'target': 2, 'width': 4, 'delta': None, 'sites': [265]},
    {'symbol': 'STATE_EEFB8', 'target': 2, 'width': 4, 'delta': None, 'sites': [274]},
    {'symbol': 'STATE_EEFBA', 'target': 2, 'width': 4, 'delta': None, 'sites': [283, 336]},
    {'symbol': 'STATE_1FE0', 'target': 2, 'width': 2, 'delta': None, 'sites': [640, 674, 758, 784, 815]},
    {'symbol': 'STATE_1FD8', 'target': 2, 'width': 2, 'delta': None, 'sites': [661, 741, 802]},
    {'symbol': 'CODE_2B2FC', 'target': 1, 'width': 4, 'delta': 300, 'sites': [729]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 36, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 36, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 57, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 63, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 69, 'sites': [16]},
],
'src/game/fx_operation_10.asm': [
    {'symbol': 'FX_DEVICE', 'target': 2, 'width': 2, 'delta': None, 'sites': [35]},
    {'symbol': 'FX_OPERATION_10_TABLE', 'target': 1, 'width': 4, 'delta': 0, 'sites': [48]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 52, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 52, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 66, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 80, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 80, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': 59, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': 52, 'sites': [24]},
    {'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4, 'delta': 73, 'sites': [28]},
],
}
FX10_INTERIORS={'FUNCTION_29917': 386, 'FUNCTION_2A974': 2743, 'FUNCTION_28C34': 1044, 'FUNCTION_2B41C': 588}
FX10_TARGET_SOURCES={'FUNCTION_29917': 'src/game/audio_backend_dispatch_29795.asm', 'FUNCTION_2A974': 'src/game/audio_backend_dispatch_29ebd.asm', 'FUNCTION_28C34': 'src/game/audio_backend_query_28820.asm', 'FUNCTION_2B41C': 'src/game/audio_backend_query_2b1d0.asm'}

def require_fx10_editions(row):
    editions=row.get('editions',[])
    keys=[(e.get('version'),e.get('name')) for e in editions]
    if (type(row.get('size')) is not int or row['size']!=84 or len(keys)!=4 or
            len(set(keys))!=4 or set(keys)!=set(FX10_ANCHORS) or
            any(type(e.get('size',row['size'])) is not int or e.get('size',row['size'])!=84 for e in editions)):
        raise ValueError('FX10 requires four unique complete 84-byte editions')


def fx10_context(blob,manifest,version,name,start):
    key=version,name;identity=TARGETS.get(key)
    if identity is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:
        raise ValueError('FX10 requires a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('FX10 manifest identity differs')
    layout,pages,data_at=parse(blob);bound=min(layout.code_size,len(blob)-data_at);starts={}
    for source,(at,size,digest) in FX10_ANCHORS[key].items():
        matches=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(matches)!=1:raise ValueError('FX10 requires unique full contexts')
        p,a=matches[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=data_at+at or not 0<=at<=bound-size:
            raise ValueError('Sliced or displaced FX10 context')
        code=blob[data_at+at:data_at+at+size]
        if hashlib.sha256(code).hexdigest()!=digest:raise ValueError('Complete FX10 context bytes differ')
        expected={}
        for field in FX10_CONTEXT_FIELDS[source]:
            for site in field['sites']:
                target=int.from_bytes(code[site:site+4],'little');obj=field['target'];width=field['width']
                limit=layout.code_size if obj==1 else layout.data_size
                if not 0<=target<=limit-4 or (width==2 and target>0xffff):raise ValueError('FX10 context target outside object')
                expected[site]=(obj,target,width)
        require_canonical_page_fixups(pages,at,size,expected);starts[source]=at
    if starts['src/game/fx_operation_10.asm']!=start:raise ValueError('Displaced FX10 public')
    heap=heap_tail_targets(blob,manifest,version,name)
    device=heap['HEAP_LAST_REGION']+20
    data_start=data_at+layout.code_pages*4096;stored=(layout.data_pages-1)*4096+layout.final_page_size
    if device%4 or not 0<=device<=min(stored,layout.data_size,0x10000)-4 or blob[data_start+device:data_start+device+4]!=bytes.fromhex('ffffffff'):
        raise ValueError('FX device is not the aligned initialized DATA slot')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+device,4)
    targets={'FX_DEVICE':device}
    for define,delta in FX10_INTERIORS.items():
        parent=FX10_TARGET_SOURCES[define]
        targets[define]=starts[parent]+delta
    return targets


def fx10_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import Fx10Fragment,FX10_PUBLIC,FX10_TEMPLATE,FX10_BINDINGS
    entry=REPLACEMENTS['src/game/fx_operation_10.asm']
    if (type(fragment) is not Fx10Fragment or fragment.data!=FX10_TEMPLATE or fragment.bindings!=FX10_BINDINGS or
            fragment.internal_targets!=Fx10Fragment.internal_targets or entry.get('symbol')!=FX10_PUBLIC or entry.get('size')!=84 or
            entry.get('entry_offset')!=32 or entry.get('data_ranges')!=[[0,32]] or entry.get('kind','code')!='code' or defines.get('CODE_BASE')!=start):
        raise ValueError('Wrong complete FX10 fragment or attribution')
    if row['source']!='fx_operation_10' or row['size']!=84 or edition.get('size',84)!=84 or edition.get('fields',row['fields'])!=FX10_CONTEXT_FIELDS['src/game/fx_operation_10.asm']:
        raise ValueError('Wrong complete FX10 relocation layout')
    manifest=game_manifest()
    targets=fx10_context(blob,manifest,version,name,start);expected={};absolute=[];relative=[]
    for b in fragment.bindings:
        target=targets[b.define]
        if b.kind=='rel32':
            if edition.get('calls',{}).get(b.define)!=target-start or defines.get(b.define)!=target-start:raise ValueError('Wrong FX10 native call')
            relative.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,code_offset=target,interior_offset=FX10_INTERIORS[b.define]))
        else:
            if edition.get('values',{}).get(b.define)!=target or (b.define in defines and defines[b.define]!=target):raise ValueError('Wrong FX10 device target')
            defines[b.define]=target;expected[b.offset]=(2,target,2)
            absolute.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,target_object=2,target_offset=target,record_width=2))
    for site,delta in fragment.internal_targets:
        expected[site]=(1,start+delta,4)
        absolute.append(dict(offset=site,symbol='CODE_BASE',target_source='src/game/fx_operation_10.asm',target_object=1,target_offset=start+delta,record_width=4,internal=True))
    if 'FX_OPERATION_10_TABLE' in defines and defines['FX_OPERATION_10_TABLE']!=start:raise ValueError('Wrong FX10 table base')
    defines['FX_OPERATION_10_TABLE']=start
    _,pages,_=parse(blob);require_canonical_page_fixups(pages,start,84,expected)
    return expected,absolute,relative


FX03_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/audio_backend_26954.asm': (157732,
                                                                               4608,
                                                                               '2ead5cc23d4d3ea3555efb39e1482171d5c7c4cb1a11cb2b44396fddd4a06038'),
                                          'src/game/audio_backend_dispatch_29ebd.asm': (171405,
                                                                                        3683,
                                                                                        'ec61539e825a4c24b84aca4d86df1f8d19486d9fc3c9561b5ae4abdcae7bbbbe'),
                                          'src/game/audio_backend_query_28820.asm': (165616,
                                                                                     1297,
                                                                                     'a61ca742720570d253b85e6bf09bb4aa874f9ba752ae5e6652c70717a8f0fb6f'),
                                          'src/game/fx_operation_03.asm': (146948,
                                                                           100,
                                                                           'e2427201c609e827c0318d9b85da371efe0361280c81d55dc277ed84c036bf6a')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/audio_backend_26954.asm': (125972,
                                                                               4608,
                                                                               'd56abd08f6bc97e579b2d9bb760ee3dfd6b4d347b99fb43d038e3f2f96b0093a'),
                                          'src/game/audio_backend_dispatch_29ebd.asm': (139645,
                                                                                        3683,
                                                                                        '0c7d4febbc7f675eee6a5280e812460d2dc8631ed2a6d708280fb9cf28c325a6'),
                                          'src/game/audio_backend_query_28820.asm': (133856,
                                                                                     1297,
                                                                                     'c67f57eff4fa2073cd916a4636440396e143f3de0dff4998ce55a2b0fd40e53d'),
                                          'src/game/fx_operation_03.asm': (115236,
                                                                           100,
                                                                           '1217e75b05e27a3c4be6a298e28533f44b76d9bd7e755d357648c8345bd2d777')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/audio_backend_26954.asm': (158036,
                                                                        4608,
                                                                        '087d464081b7c97785edba33a5c2e9171190cd11493850bd229016ff8f4ac99e'),
                                   'src/game/audio_backend_dispatch_29ebd.asm': (171709,
                                                                                 3683,
                                                                                 '5be43fb97a2cf5ea37a064ffb912f08566dd4090a54a0d192864435ea5ffb2a2'),
                                   'src/game/audio_backend_query_28820.asm': (165920,
                                                                              1297,
                                                                              'da92b1d216ec7c6ad78fbcbddbeb5a0b0a15cd053e8a8ead05a399ddd0bb3c7c'),
                                   'src/game/fx_operation_03.asm': (147316,
                                                                    100,
                                                                    'a911d941569481801e5ad99e5b397820fb67b7bce6a2f5511dc7253d6bd6663a')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/audio_backend_26954.asm': (126004,
                                                                        4608,
                                                                        'd7c0be604ee9f8f13406840826e0bdf41ea80960e5852f9321dda7b157ed7e7c'),
                                   'src/game/audio_backend_dispatch_29ebd.asm': (139677,
                                                                                 3683,
                                                                                 '864652091b742a761963a01095ad3ff53b8a965dc59da75c2765a6b1c9f2069b'),
                                   'src/game/audio_backend_query_28820.asm': (133888,
                                                                              1297,
                                                                              'b247deb01a58409a0b6a140ad07db5c6b1ef2db3cd6c9966d01c8dcda430baa9'),
                                   'src/game/fx_operation_03.asm': (115316,
                                                                    100,
                                                                    '0fcecbebaffa0300aa480e0ac4d5e4d07fd282e140c8a0027aad8b2d0ab9dbe2')}}
FX03_CONTEXT_FIELDS={
'src/game/audio_backend_26954.asm': [
    {'symbol': 'STATE_1EA0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3, 43, 1011, 1758, 3735, 3814, 3998, 4311, 4548]},
    {'symbol': 'AUDIO_IRQ_MASKS', 'target': 1, 'width': 4, 'delta': -356, 'sites': [24, 50, 1018, 1775]},
    {'symbol': 'STATE_EC738', 'target': 2, 'width': 4, 'delta': None, 'sites': [89, 214, 597, 1419, 1806, 4212]},
    {'symbol': 'STATE_1E98', 'target': 2, 'width': 2, 'delta': None, 'sites': [101, 113, 129, 163, 303, 326, 372, 517, 945, 957, 3796]},
    {'symbol': 'STATE_EC74E', 'target': 2, 'width': 4, 'delta': None, 'sites': [145, 3742, 4005, 4372, 4555]},
    {'symbol': 'STATE_EC74A', 'target': 2, 'width': 4, 'delta': None, 'sites': [150, 3748, 4011, 4358, 4561]},
    {'symbol': 'STATE_1EB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [174, 225, 1811]},
    {'symbol': 'STATE_EC73C', 'target': 2, 'width': 4, 'delta': None, 'sites': [180, 194, 208, 1175, 1279]},
    {'symbol': 'STATE_EC744', 'target': 2, 'width': 4, 'delta': None, 'sites': [188, 1191]},
    {'symbol': 'STATE_EC740', 'target': 2, 'width': 4, 'delta': None, 'sites': [203, 1083, 1169, 1714, 3776, 4039, 4168, 4460, 4587]},
    {'symbol': 'STATE_EC72C', 'target': 2, 'width': 4, 'delta': None, 'sites': [236, 245, 1768, 3961, 4162, 4593]},
    {'symbol': 'STATE_1EE0', 'target': 2, 'width': 2, 'delta': None, 'sites': [276, 352, 424, 550, 1127, 1155, 1224, 1260, 2077, 2244, 2413, 2580, 3284, 3394, 3619, 3692, 3881, 4258, 4296, 4338, 4395]},
    {'symbol': 'STATE_1E9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [572, 862, 3805, 3860]},
    {'symbol': 'AUDIO_BACKEND_CAPABILITIES', 'target': 1, 'width': 4, 'delta': -308, 'sites': [586]},
    {'symbol': 'STATE_1EBC', 'target': 2, 'width': 2, 'delta': None, 'sites': [613, 629, 651, 664, 716, 929, 1437]},
    {'symbol': 'STATE_1EC0', 'target': 2, 'width': 2, 'delta': None, 'sites': [723, 730, 762, 772, 777, 790, 811, 845, 990, 1430]},
    {'symbol': 'STATE_1EC1', 'target': 2, 'width': 2, 'delta': None, 'sites': [805]},
    {'symbol': 'AUDIO_FORMAT_CAPABILITIES', 'target': 1, 'width': 4, 'delta': -300, 'sites': [878, 905, 3900, 3928]},
    {'symbol': 'BYTES_PER_AUDIO_FRAME', 'target': 1, 'width': 4, 'delta': -324, 'sites': [918]},
    {'symbol': 'STATE_1EB8', 'target': 2, 'width': 2, 'delta': None, 'sites': [924, 1101, 1234, 1285, 1300, 1521, 1579]},
    {'symbol': 'STATE_1EC4', 'target': 2, 'width': 2, 'delta': None, 'sites': [1037, 1363, 1465, 1488, 1549, 1573, 1675, 4419]},
    {'symbol': 'STATE_EC734', 'target': 2, 'width': 4, 'delta': None, 'sites': [1077, 1205, 1369, 1494, 1639, 1661, 1709, 3768, 4031, 4151, 4454, 4581]},
    {'symbol': 'STATE_1EA8', 'target': 2, 'width': 2, 'delta': None, 'sites': [1109, 1242, 3832, 4235]},
    {'symbol': 'STATE_1EA4', 'target': 2, 'width': 2, 'delta': None, 'sites': [1116, 1249, 3823, 4273]},
    {'symbol': 'STATE_EC730', 'target': 2, 'width': 4, 'delta': None, 'sites': [1181]},
    {'symbol': 'STATE_1EC8', 'target': 2, 'width': 2, 'delta': None, 'sites': [1869, 1879, 1895, 1905, 1951, 1963, 2002, 2014, 2026, 2040, 2152, 2164, 2178, 2196, 2208, 2220, 2287, 2299, 2338, 2350, 2362, 2376, 2488, 2500, 2514, 2532, 2544, 2556, 2600, 2628, 2659, 2740, 2752, 2771, 2783, 2795, 2812, 2870, 2889, 2907, 2919, 2937, 2992, 3004, 3023, 3035, 3047, 3064, 3122, 3141, 3159, 3171, 3189]},
    {'symbol': 'STATE_1ECC', 'target': 2, 'width': 2, 'delta': None, 'sites': [1923, 2110, 2259, 2446, 2634, 2653, 2668, 2715, 2844, 2967, 3096, 4077, 4474]},
    {'symbol': 'CODE_26824', 'target': 1, 'width': 4, 'delta': -304, 'sites': [2684]},
    {'symbol': 'STATE_1ED8', 'target': 2, 'width': 2, 'delta': None, 'sites': [2763, 2800, 2881, 2900, 4111, 4128, 4504, 4517]},
    {'symbol': 'STATE_1EDC', 'target': 2, 'width': 2, 'delta': None, 'sites': [2823, 2930, 4143, 4533]},
    {'symbol': 'STATE_1ED0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3015, 3052, 3133, 3152]},
    {'symbol': 'STATE_1ED4', 'target': 2, 'width': 2, 'delta': None, 'sites': [3075, 3182]},
    {'symbol': 'STATE_AD0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3257]},
    {'symbol': 'STATE_14A0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3371, 3551]},
    {'symbol': 'STATE_AD8', 'target': 2, 'width': 2, 'delta': None, 'sites': [3467, 3592]},
    {'symbol': 'STATE_ADC', 'target': 2, 'width': 2, 'delta': None, 'sites': [3490, 3507, 3528, 3571]},
    {'symbol': 'STATE_1EB0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3712, 3787, 3975, 4050, 4390, 4599]},
    {'symbol': 'AUDIO_IRQ_VECTORS', 'target': 1, 'width': 4, 'delta': -388, 'sites': [3755, 4018, 4318, 4568]},
    {'symbol': 'STATE_1EAC', 'target': 2, 'width': 2, 'delta': None, 'sites': [3841]},
    {'symbol': 'CODE_2699C', 'target': 1, 'width': 4, 'delta': 72, 'sites': [4365]},
],
'src/game/audio_backend_dispatch_29ebd.asm': [
    {'symbol': 'CODE_29EBD', 'target': 1, 'width': 4, 'delta': 0, 'sites': [234]},
    {'symbol': 'STATE_EEBF4', 'target': 2, 'width': 4, 'delta': None, 'sites': [407, 2966]},
    {'symbol': 'STATE_1F6C', 'target': 2, 'width': 2, 'delta': None, 'sites': [483, 866, 1631, 2096, 2235, 2268, 2319]},
    {'symbol': 'STATE_1FB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [502, 539, 843, 885, 1667, 1692, 1779, 1927, 1965, 1986, 2007, 2019, 2029, 2254, 2280]},
    {'symbol': 'STATE_1F98', 'target': 2, 'width': 2, 'delta': None, 'sites': [786, 1805, 2451]},
    {'symbol': 'STATE_1F94', 'target': 2, 'width': 2, 'delta': None, 'sites': [800, 1797, 2292, 2446]},
    {'symbol': 'STATE_EC7EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [958, 1445, 1454]},
    {'symbol': 'STATE_EC7ED', 'target': 2, 'width': 4, 'delta': None, 'sites': [965, 1475]},
    {'symbol': 'STATE_1F68', 'target': 2, 'width': 2, 'delta': None, 'sites': [1024, 1074, 1226, 1341, 1349]},
    {'symbol': 'STATE_1F88', 'target': 2, 'width': 2, 'delta': None, 'sites': [1057]},
    {'symbol': 'STATE_EEBEC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1149, 1191, 1743, 2954]},
    {'symbol': 'STATE_1F64', 'target': 2, 'width': 2, 'delta': None, 'sites': [1244]},
    {'symbol': 'STATE_EEBF0', 'target': 2, 'width': 4, 'delta': None, 'sites': [1288, 1316, 1709, 1721, 1737, 2948]},
    {'symbol': 'STATE_EC9CC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1460]},
    {'symbol': 'STATE_EC9EC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1466]},
    {'symbol': 'STATE_EC80D', 'target': 2, 'width': 4, 'delta': None, 'sites': [1484]},
    {'symbol': 'STATE_EC9AD', 'target': 2, 'width': 4, 'delta': None, 'sites': [1491]},
    {'symbol': 'STATE_ECA0D', 'target': 2, 'width': 4, 'delta': None, 'sites': [1499]},
    {'symbol': 'STATE_1F74', 'target': 2, 'width': 2, 'delta': None, 'sites': [1574, 1602, 2199]},
    {'symbol': 'STATE_1FB0', 'target': 2, 'width': 2, 'delta': None, 'sites': [1608, 2081]},
    {'symbol': 'STATE_1F90', 'target': 2, 'width': 2, 'delta': None, 'sites': [1654, 1758, 1846, 2412, 2441]},
    {'symbol': 'STATE_EEC00', 'target': 2, 'width': 4, 'delta': None, 'sites': [1749, 2972]},
    {'symbol': 'STATE_1F78', 'target': 2, 'width': 2, 'delta': None, 'sites': [1790, 2436]},
    {'symbol': 'STATE_1F9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [1812, 1841, 2456]},
    {'symbol': 'STATE_1FA0', 'target': 2, 'width': 2, 'delta': None, 'sites': [1820, 1836, 2461]},
    {'symbol': 'STATE_EEBFC', 'target': 2, 'width': 4, 'delta': None, 'sites': [1875, 2039, 2428, 2978]},
    {'symbol': 'STATE_1F70', 'target': 2, 'width': 2, 'delta': None, 'sites': [2075, 2313, 2361]},
    {'symbol': 'STATE_EEBF8', 'target': 2, 'width': 4, 'delta': None, 'sites': [2086, 2960]},
    {'symbol': 'STATE_1F84', 'target': 2, 'width': 2, 'delta': None, 'sites': [2143]},
    {'symbol': 'STATE_EC7AC', 'target': 2, 'width': 4, 'delta': None, 'sites': [2162, 2477]},
    {'symbol': 'STATE_1F7C', 'target': 2, 'width': 2, 'delta': None, 'sites': [2168]},
    {'symbol': 'STATE_EEC0C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2522, 2594, 2913]},
    {'symbol': 'STATE_EEC10', 'target': 2, 'width': 4, 'delta': None, 'sites': [2585, 2602, 2907]},
    {'symbol': 'STATE_EED14', 'target': 2, 'width': 4, 'delta': None, 'sites': [2626, 2700, 3021, 3467]},
    {'symbol': 'STATE_EED18', 'target': 2, 'width': 4, 'delta': None, 'sites': [2631, 3026]},
    {'symbol': 'STATE_EED10', 'target': 2, 'width': 4, 'delta': None, 'sites': [2647, 3016, 3043, 3574]},
    {'symbol': 'STATE_EED0C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2652, 3011, 3048, 3556, 3569]},
    {'symbol': 'STATE_1FC8', 'target': 2, 'width': 2, 'delta': None, 'sites': [2670, 2682]},
    {'symbol': 'STATE_1FCC', 'target': 2, 'width': 2, 'delta': None, 'sites': [2727, 2822, 2849, 3111, 3167, 3198, 3334, 3519, 3547]},
    {'symbol': 'STATE_EED2C', 'target': 2, 'width': 4, 'delta': None, 'sites': [2772, 2869, 3038]},
    {'symbol': 'STATE_EED30', 'target': 2, 'width': 4, 'delta': None, 'sites': [2878]},
    {'symbol': 'STATE_EEC18', 'target': 2, 'width': 4, 'delta': None, 'sites': [2919]},
    {'symbol': 'STATE_EEC14', 'target': 2, 'width': 4, 'delta': None, 'sites': [2925]},
    {'symbol': 'STATE_EEBE8', 'target': 2, 'width': 4, 'delta': None, 'sites': [2936]},
    {'symbol': 'STATE_EEBE4', 'target': 2, 'width': 4, 'delta': None, 'sites': [2942]},
    {'symbol': 'STATE_EEC08', 'target': 2, 'width': 4, 'delta': None, 'sites': [2984]},
    {'symbol': 'STATE_EEC04', 'target': 2, 'width': 4, 'delta': None, 'sites': [2990]},
    {'symbol': 'STATE_EED1C', 'target': 2, 'width': 4, 'delta': None, 'sites': [3002]},
    {'symbol': 'STATE_D8C', 'target': 2, 'width': 2, 'delta': None, 'sites': [3231]},
    {'symbol': 'STATE_D94', 'target': 2, 'width': 2, 'delta': None, 'sites': [3237]},
    {'symbol': 'STATE_D9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [3245, 3251]},
    {'symbol': 'STATE_1FB8', 'target': 2, 'width': 2, 'delta': None, 'sites': [3303, 3389, 3404]},
    {'symbol': 'STATE_1FBC', 'target': 2, 'width': 2, 'delta': None, 'sites': [3443, 3494, 3602, 3620, 3631, 3655, 3661, 3669]},
    {'symbol': 'STATE_1FC0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3456]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 126, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 136, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 183, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 193, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 193, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': 193, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': 238, 'sites': [24]},
    {'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4, 'delta': 255, 'sites': [28]},
    {'symbol': 'TABLE_TARGET_8', 'target': 1, 'width': 4, 'delta': 193, 'sites': [32]},
    {'symbol': 'TABLE_TARGET_9', 'target': 1, 'width': 4, 'delta': 296, 'sites': [36]},
],
'src/game/audio_backend_query_28820.asm': [
    {'symbol': 'CODE_28820', 'target': 1, 'width': 4, 'delta': 0, 'sites': [32, 53]},
    {'symbol': 'STATE_1F3C', 'target': 2, 'width': 2, 'delta': None, 'sites': [37, 216, 429, 663, 1150, 1222, 1290]},
    {'symbol': 'STATE_BB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [58]},
    {'symbol': 'STATE_BC4', 'target': 2, 'width': 2, 'delta': None, 'sites': [64]},
    {'symbol': 'STATE_BEC', 'target': 2, 'width': 2, 'delta': None, 'sites': [70]},
    {'symbol': 'STATE_C14', 'target': 2, 'width': 2, 'delta': None, 'sites': [76]},
    {'symbol': 'STATE_1F34', 'target': 2, 'width': 2, 'delta': None, 'sites': [189, 378, 404, 615, 672, 683, 690, 701, 1036, 1050, 1106, 1172, 1244]},
    {'symbol': 'STATE_1F20', 'target': 2, 'width': 2, 'delta': None, 'sites': [197, 245, 416, 495, 732]},
    {'symbol': 'STATE_1F24', 'target': 2, 'width': 2, 'delta': None, 'sites': [251, 304, 321, 737]},
    {'symbol': 'STATE_EC780', 'target': 2, 'width': 4, 'delta': None, 'sites': [257, 364, 371, 723, 1062]},
    {'symbol': 'STATE_EC78C', 'target': 2, 'width': 4, 'delta': None, 'sites': [265, 645, 718]},
    {'symbol': 'STATE_1F28', 'target': 2, 'width': 2, 'delta': None, 'sites': [273, 287, 1081, 1217]},
    {'symbol': 'STATE_EC77C', 'target': 2, 'width': 4, 'delta': None, 'sites': [281, 746]},
    {'symbol': 'STATE_EC784', 'target': 2, 'width': 4, 'delta': None, 'sites': [346, 763]},
    {'symbol': 'STATE_1F2C', 'target': 2, 'width': 2, 'delta': None, 'sites': [468, 610, 629, 788]},
    {'symbol': 'STATE_EC788', 'target': 2, 'width': 4, 'delta': None, 'sites': [474, 605, 794]},
    {'symbol': 'STATE_1F38', 'target': 2, 'width': 2, 'delta': None, 'sites': [1095, 1142, 1212, 1236, 1280]},
    {'symbol': 'STATE_1F30', 'target': 2, 'width': 2, 'delta': None, 'sites': [1116, 1131, 1199, 1254, 1269]},
    {'symbol': 'CODE_2894C', 'target': 1, 'width': 4, 'delta': 300, 'sites': [1184]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 36, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 36, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 57, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 63, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 69, 'sites': [16]},
],
'src/game/fx_operation_03.asm': [
    {'symbol': 'FX_DEVICE', 'target': 2, 'width': 2, 'delta': None, 'sites': [36]},
    {'symbol': 'FX_OPERATION_03_TABLE', 'target': 1, 'width': 4, 'delta': 0, 'sites': [49]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 53, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 71, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 80, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 96, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 96, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': 89, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': 71, 'sites': [24]},
    {'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4, 'delta': 96, 'sites': [28]},
],
}
FX03_INTERIORS={'FUNCTION_27374': 2592, 'FUNCTION_27178': 2084, 'FUNCTION_2A4C8': 1547, 'FUNCTION_28A68': 584, 'FUNCTION_2ABD0': 3347}
FX03_TARGET_SOURCES={'FUNCTION_27374': 'src/game/audio_backend_26954.asm', 'FUNCTION_27178': 'src/game/audio_backend_26954.asm', 'FUNCTION_2A4C8': 'src/game/audio_backend_dispatch_29ebd.asm', 'FUNCTION_28A68': 'src/game/audio_backend_query_28820.asm', 'FUNCTION_2ABD0': 'src/game/audio_backend_dispatch_29ebd.asm'}

def fx03_context(blob,manifest,version,name,start):
    key=version,name;identity=TARGETS.get(key)
    if identity is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:
        raise ValueError('FX03 requires a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('FX03 manifest identity differs')
    layout,pages,data_at=parse(blob);bound=min(layout.code_size,len(blob)-data_at);starts={}
    for source,(at,size,digest) in FX03_ANCHORS[key].items():
        matches=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(matches)!=1:raise ValueError('FX03 requires unique full contexts')
        p,a=matches[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=data_at+at or not 0<=at<=bound-size:
            raise ValueError('Sliced or displaced FX03 context')
        code=blob[data_at+at:data_at+at+size]
        if hashlib.sha256(code).hexdigest()!=digest:raise ValueError('Complete FX03 context bytes differ')
        expected={}
        for field in FX03_CONTEXT_FIELDS[source]:
            for site in field['sites']:
                target=int.from_bytes(code[site:site+4],'little');obj=field['target'];width=field['width']
                limit=layout.code_size if obj==1 else layout.data_size
                if not 0<=target<=limit-4 or (width==2 and target>0xffff):raise ValueError('FX03 context target outside object')
                expected[site]=(obj,target,width)
        require_canonical_page_fixups(pages,at,size,expected);starts[source]=at
    if starts['src/game/fx_operation_03.asm']!=start:raise ValueError('Displaced FX03 public')
    heap=heap_tail_targets(blob,manifest,version,name)
    device=heap['HEAP_LAST_REGION']+20
    data_start=data_at+layout.code_pages*4096;stored=(layout.data_pages-1)*4096+layout.final_page_size
    if device%4 or not 0<=device<=min(stored,layout.data_size,0x10000)-4 or blob[data_start+device:data_start+device+4]!=bytes.fromhex('ffffffff'):
        raise ValueError('FX device is not the aligned initialized DATA slot')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+device,4)
    targets={'FX_DEVICE':device}
    for define,delta in FX03_INTERIORS.items():
        parent=FX03_TARGET_SOURCES[define]
        targets[define]=starts[parent]+delta
    return targets

def fx03_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import Fx03Fragment,FX03_PUBLIC,FX03_TEMPLATE,FX03_BINDINGS
    entry=REPLACEMENTS['src/game/fx_operation_03.asm']
    if (type(fragment) is not Fx03Fragment or fragment.data!=FX03_TEMPLATE or fragment.bindings!=FX03_BINDINGS or
            fragment.internal_targets!=Fx03Fragment.internal_targets or entry.get('symbol')!=FX03_PUBLIC or entry.get('size')!=100 or
            entry.get('entry_offset')!=32 or entry.get('data_ranges')!=[[0,32]] or entry.get('kind','code')!='code' or defines.get('CODE_BASE')!=start):
        raise ValueError('Wrong complete FX03 fragment or attribution')
    if row['source']!='fx_operation_03' or row['size']!=100 or edition.get('size',100)!=100 or edition.get('fields',row['fields'])!=FX03_CONTEXT_FIELDS['src/game/fx_operation_03.asm']:
        raise ValueError('Wrong complete FX03 relocation layout')
    manifest=game_manifest()
    targets=fx03_context(blob,manifest,version,name,start);expected={};absolute=[];relative=[]
    for b in fragment.bindings:
        target=targets[b.define]
        if b.kind=='rel32':
            if edition.get('calls',{}).get(b.define)!=target-start or defines.get(b.define)!=target-start:raise ValueError('Wrong FX03 native call')
            relative.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,code_offset=target,interior_offset=FX03_INTERIORS[b.define]))
        else:
            if edition.get('values',{}).get(b.define)!=target or (b.define in defines and defines[b.define]!=target):raise ValueError('Wrong FX03 device target')
            defines[b.define]=target;expected[b.offset]=(2,target,2)
            absolute.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,target_object=2,target_offset=target,record_width=2))
    for site,delta in fragment.internal_targets:
        expected[site]=(1,start+delta,4)
        absolute.append(dict(offset=site,symbol='CODE_BASE',target_source='src/game/fx_operation_03.asm',target_object=1,target_offset=start+delta,record_width=4,internal=True))
    if 'FX_OPERATION_03_TABLE' in defines and defines['FX_OPERATION_03_TABLE']!=start:raise ValueError('Wrong FX03 table base')
    defines['FX_OPERATION_03_TABLE']=start
    _,pages,_=parse(blob);require_canonical_page_fixups(pages,start,100,expected)
    return expected,absolute,relative


MUSIC_REGISTER_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/music_operation_31f4c.asm': (204300,
                                                                                 336,
                                                                                 '7141467089d20cf1ec6abd8764d6a4191e8de86c3984154fe976d50771773c7a'),
                                          'src/game/music_operation_3208c.asm': (204636,
                                                                                 28,
                                                                                 '224f92562e890ad2e046370d033c187a0bdf7582e8d1fd1e6b00bdb18c8e1899'),
                                          'src/game/runtime_platform_37184.asm': (225364,
                                                                                  196,
                                                                                  '96356766a00dac6390f9417cf598f48a69bc881182cad28c6e7de97525da1bb6')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/music_operation_31f4c.asm': (172540,
                                                                                 336,
                                                                                 'ed65a68ed7764a077790b425655b6b91c8b2def03aa6af8be3b8efbdbd16e70c'),
                                          'src/game/music_operation_3208c.asm': (172876,
                                                                                 28,
                                                                                 'a82d77ca19b78b382c973c29f7eeb4ceea8fffbdc8c9b78c51403389c568f79a'),
                                          'src/game/runtime_platform_37184.asm': (193604,
                                                                                  196,
                                                                                  '93454188359e19e11bd6d47b033c2d5655207dffcc7b593f40f3a0decc7942e8')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/music_operation_31f4c.asm': (204604,
                                                                          336,
                                                                          'e006a61ac87bbd6920b6cb740af001046e15308ec89b54028d08d952c69ff711'),
                                   'src/game/music_operation_3208c.asm': (204940,
                                                                          28,
                                                                          '534e8b0f7411b00560b59ff29ddb451d615eabdee0dafadd397160ec066b215d'),
                                   'src/game/runtime_platform_37184.asm': (225668,
                                                                           196,
                                                                           '6b4105eebc02f173f81e91822b1b231b27c58953ef0ca438024b74ccf071d6e6')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/music_operation_31f4c.asm': (172572,
                                                                          336,
                                                                          '3a0654664293d2a1ac8f21542cacc4454c0ed47ef72acb0133a9c86bb46082b3'),
                                   'src/game/music_operation_3208c.asm': (172908,
                                                                          28,
                                                                          'b3fe3d5e4e1d919b860d7c8f0522a5d7f5fb8563562208ac6c2668896736e203'),
                                   'src/game/runtime_platform_37184.asm': (193636,
                                                                           196,
                                                                           '8fee799cd912652b3b54f21815b783dbd03186527690dcc9560ace00e9ad5251')}}
MUSIC_REGISTER_CONTEXT_FIELDS={
'src/game/runtime_platform_37184.asm': [
    {'symbol': 'STATE_32E6', 'target': 2, 'width': 2, 'delta': None, 'sites': [56, 96]},
    {'symbol': 'STATE_32EA', 'target': 2, 'width': 2, 'delta': None, 'sites': [71, 117]},
    {'symbol': 'STATE_F5DBC', 'target': 2, 'width': 4, 'delta': None, 'sites': [82, 111]},
    {'symbol': 'STATE_F5FAC', 'target': 2, 'width': 4, 'delta': None, 'sites': [128, 145, 163]},
    {'symbol': 'STATE_32D8', 'target': 2, 'width': 2, 'delta': None, 'sites': [139]},
    {'symbol': 'STATE_32DA', 'target': 2, 'width': 2, 'delta': None, 'sites': [169]},
],
'src/game/music_operation_31f4c.asm': [
    {'symbol': 'MUSIC_CHANNELS', 'target': 2, 'width': 4, 'delta': None, 'sites': [25]},
    {'symbol': 'STATE_F5B47', 'target': 2, 'width': 4, 'delta': None, 'sites': [71]},
    {'symbol': 'CODE_31F3C', 'target': 1, 'width': 4, 'delta': 0, 'sites': [123]},
    {'symbol': 'STATE_32E4', 'target': 2, 'width': 2, 'delta': None, 'sites': [211]},
    {'symbol': 'STATE_32E6', 'target': 2, 'width': 2, 'delta': None, 'sites': [229]},
    {'symbol': 'STATE_32E8', 'target': 2, 'width': 2, 'delta': None, 'sites': [250]},
    {'symbol': 'STATE_F5DA0', 'target': 2, 'width': 4, 'delta': None, 'sites': [309]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 154, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 127, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 139, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 143, 'sites': [12]},
],
'src/game/music_operation_3208c.asm': [
    {'symbol': 'CODE_31F4C', 'target': 1, 'width': 4, 'delta': -320, 'sites': [10]},
],
}
MUSIC_REGISTER_INTERIORS={'FUNCTION_37184': 0, 'CODE_31F4C': 16}
MUSIC_REGISTER_TARGET_SOURCES={'FUNCTION_37184': 'src/game/runtime_platform_37184.asm', 'CODE_31F4C': 'src/game/music_operation_31f4c.asm'}

def music_register_context(blob,manifest,version,name,start):
    key=version,name;identity=TARGETS.get(key)
    if identity is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:
        raise ValueError('Music installer requires a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('Music installer manifest identity differs')
    layout,pages,data_at=parse(blob);bound=min(layout.code_size,len(blob)-data_at);starts={}
    for source,(at,size,digest) in MUSIC_REGISTER_ANCHORS[key].items():
        matches=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(matches)!=1:raise ValueError('Music installer requires unique full contexts')
        p,a=matches[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=data_at+at or not 0<=at<=bound-size:
            raise ValueError('Sliced or displaced music installer context')
        code=blob[data_at+at:data_at+at+size]
        if hashlib.sha256(code).hexdigest()!=digest:raise ValueError('Complete music installer context bytes differ')
        expected={}
        for field in MUSIC_REGISTER_CONTEXT_FIELDS[source]:
            for site in field['sites']:
                target=int.from_bytes(code[site:site+4],'little');obj=field['target'];width=field['width']
                limit=layout.code_size if obj==1 else layout.data_size
                if not 0<=target<=limit-4 or (width==2 and target>0xffff):raise ValueError('Music installer context target outside object')
                expected[site]=(obj,target,width)
        require_canonical_page_fixups(pages,at,size,expected);starts[source]=at
    if starts['src/game/music_operation_3208c.asm']!=start:raise ValueError('Displaced music installer public')
    targets={}
    for define,delta in MUSIC_REGISTER_INTERIORS.items():
        parent=MUSIC_REGISTER_TARGET_SOURCES[define]
        targets[define]=starts[parent]+delta
    return targets

def music_register_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import MUSIC_REGISTER_PUBLIC,MUSIC_REGISTER_TEMPLATE,MUSIC_REGISTER_BINDINGS
    entry=REPLACEMENTS['src/game/music_operation_3208c.asm']
    if (type(fragment) is not Mixed32Fragment or fragment.data!=MUSIC_REGISTER_TEMPLATE or fragment.bindings!=MUSIC_REGISTER_BINDINGS or
            entry.get('symbol')!=MUSIC_REGISTER_PUBLIC or entry.get('entry_offset',0)!=0 or entry.get('data_ranges',[])!=[] or defines.get('CODE_BASE')!=start):
        raise ValueError('Wrong complete music callback installer fragment')
    if row['source']!='music_operation_3208c' or row['size']!=28 or edition.get('size',28)!=28 or edition.get('fields',row['fields'])!=MUSIC_REGISTER_CONTEXT_FIELDS['src/game/music_operation_3208c.asm']:
        raise ValueError('Wrong music callback installer layout')
    manifest=game_manifest()
    targets=music_register_context(blob,manifest,version,name,start);expected={};absolute=[];relative=[]
    for b in fragment.bindings:
        target=targets[b.define]
        if b.kind=='rel32':
            if edition.get('calls',{}).get(b.define)!=target-start or defines.get(b.define)!=target-start:raise ValueError('Wrong music installer native call')
            relative.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,code_offset=target,interior_offset=MUSIC_REGISTER_INTERIORS[b.define]))
        else:
            obj,width=1,4
            if (target!=start-320 or (b.define in defines and defines[b.define]!=target) or
                    (b.define in edition.get('values',{}) and edition['values'][b.define]!=target)):
                raise ValueError('Wrong start-relative music callback target')
            defines[b.define]=target;expected[b.offset]=(obj,target,width)
            absolute.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,target_object=obj,target_offset=target,record_width=width))
    _,pages,_=parse(blob);require_canonical_page_fixups(pages,start,28,expected)
    return expected,absolute,relative

MUSIC_CONFIG1_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/audio_backend_26954.asm': (157732,
                                                                               4608,
                                                                               '2ead5cc23d4d3ea3555efb39e1482171d5c7c4cb1a11cb2b44396fddd4a06038'),
                                          'src/game/audio_backend_dispatch_2b608.asm': (177368,
                                                                                        2365,
                                                                                        '0622dc554a0b2d79515365bdb4739ce3a74f6724463cae18b3779a96d3e0b8dc'),
                                          'src/game/audio_library_2da30.asm': (186624,
                                                                               426,
                                                                               'ab973321ced4052c7f2c5a4aaa48a33dee3992a13c9d50c790908474aa1dee81'),
                                          'src/game/configure_music_callbacks_1.asm': (149248,
                                                                                       160,
                                                                                       '8b3f69932e3dc08b3fdfca71bcd230d4d396904f0b39f04a6abf5a12883b8a64')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/audio_backend_26954.asm': (125972,
                                                                               4608,
                                                                               'd56abd08f6bc97e579b2d9bb760ee3dfd6b4d347b99fb43d038e3f2f96b0093a'),
                                          'src/game/audio_backend_dispatch_2b608.asm': (145608,
                                                                                        2365,
                                                                                        '0c5bca74a876829ff2fdd2e68ca4c76d4633d65ba9fcf2c4a17f492228466c64'),
                                          'src/game/audio_library_2da30.asm': (154864,
                                                                               426,
                                                                               '66d77fba8853b71bb0eff699b3cf6721d0b7fed1838bc101555ed4a659ebdd44'),
                                          'src/game/configure_music_callbacks_1.asm': (117536,
                                                                                       160,
                                                                                       'd0996fdd0bfb9ac60009cf87bf75daad7b2d34bb53401383a6719c9f6599725e')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/audio_backend_26954.asm': (158036,
                                                                        4608,
                                                                        '087d464081b7c97785edba33a5c2e9171190cd11493850bd229016ff8f4ac99e'),
                                   'src/game/audio_backend_dispatch_2b608.asm': (177672,
                                                                                 2365,
                                                                                 'a3bec8599ab72cf00357ec49f8df45ed9bb5210dc3e6a9a23f9b39e47bb8513f'),
                                   'src/game/audio_library_2da30.asm': (186928,
                                                                        426,
                                                                        'aa8205e89b6a1de4015a2f675fb92a913a31a9a020ffb15629f21a685cf2e8b1'),
                                   'src/game/configure_music_callbacks_1.asm': (149616,
                                                                                160,
                                                                                'e8fbfef5fa21844974c6570938ffb6d63d39fcdadaa59e57007436321f549f9a')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/audio_backend_26954.asm': (126004,
                                                                        4608,
                                                                        'd7c0be604ee9f8f13406840826e0bdf41ea80960e5852f9321dda7b157ed7e7c'),
                                   'src/game/audio_backend_dispatch_2b608.asm': (145640,
                                                                                 2365,
                                                                                 '8bd2dc0b059aaad5f3983277cf3d1dbd8ef0a457cb3a7a74d94dd3b92de468b9'),
                                   'src/game/audio_library_2da30.asm': (154896,
                                                                        426,
                                                                        '33ef1c0c83d4670044f62df37b6cd0ef776a8f391adf25ba23a25e5b9635054b'),
                                   'src/game/configure_music_callbacks_1.asm': (117616,
                                                                                160,
                                                                                'aae7812ad12911a452a594de2bc15ec413aad547d017450db54823a502edd42c')}}
MUSIC_CONFIG1_CONTEXT_FIELDS={
'src/game/audio_library_2da30.asm': [
    {'symbol': 'STATE_2728', 'target': 2, 'width': 2, 'delta': None, 'sites': [11, 63, 131, 213, 383]},
    {'symbol': 'STATE_F74', 'target': 2, 'width': 2, 'delta': None, 'sites': [188]},
    {'symbol': 'STATE_272C', 'target': 2, 'width': 2, 'delta': None, 'sites': [207, 389]},
],
'src/game/audio_backend_26954.asm': [
    {'symbol': 'STATE_1EA0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3, 43, 1011, 1758, 3735, 3814, 3998, 4311, 4548]},
    {'symbol': 'AUDIO_IRQ_MASKS', 'target': 1, 'width': 4, 'delta': -356, 'sites': [24, 50, 1018, 1775]},
    {'symbol': 'STATE_EC738', 'target': 2, 'width': 4, 'delta': None, 'sites': [89, 214, 597, 1419, 1806, 4212]},
    {'symbol': 'STATE_1E98', 'target': 2, 'width': 2, 'delta': None, 'sites': [101, 113, 129, 163, 303, 326, 372, 517, 945, 957, 3796]},
    {'symbol': 'STATE_EC74E', 'target': 2, 'width': 4, 'delta': None, 'sites': [145, 3742, 4005, 4372, 4555]},
    {'symbol': 'STATE_EC74A', 'target': 2, 'width': 4, 'delta': None, 'sites': [150, 3748, 4011, 4358, 4561]},
    {'symbol': 'STATE_1EB4', 'target': 2, 'width': 2, 'delta': None, 'sites': [174, 225, 1811]},
    {'symbol': 'STATE_EC73C', 'target': 2, 'width': 4, 'delta': None, 'sites': [180, 194, 208, 1175, 1279]},
    {'symbol': 'STATE_EC744', 'target': 2, 'width': 4, 'delta': None, 'sites': [188, 1191]},
    {'symbol': 'STATE_EC740', 'target': 2, 'width': 4, 'delta': None, 'sites': [203, 1083, 1169, 1714, 3776, 4039, 4168, 4460, 4587]},
    {'symbol': 'STATE_EC72C', 'target': 2, 'width': 4, 'delta': None, 'sites': [236, 245, 1768, 3961, 4162, 4593]},
    {'symbol': 'STATE_1EE0', 'target': 2, 'width': 2, 'delta': None, 'sites': [276, 352, 424, 550, 1127, 1155, 1224, 1260, 2077, 2244, 2413, 2580, 3284, 3394, 3619, 3692, 3881, 4258, 4296, 4338, 4395]},
    {'symbol': 'STATE_1E9C', 'target': 2, 'width': 2, 'delta': None, 'sites': [572, 862, 3805, 3860]},
    {'symbol': 'AUDIO_BACKEND_CAPABILITIES', 'target': 1, 'width': 4, 'delta': -308, 'sites': [586]},
    {'symbol': 'STATE_1EBC', 'target': 2, 'width': 2, 'delta': None, 'sites': [613, 629, 651, 664, 716, 929, 1437]},
    {'symbol': 'STATE_1EC0', 'target': 2, 'width': 2, 'delta': None, 'sites': [723, 730, 762, 772, 777, 790, 811, 845, 990, 1430]},
    {'symbol': 'STATE_1EC1', 'target': 2, 'width': 2, 'delta': None, 'sites': [805]},
    {'symbol': 'AUDIO_FORMAT_CAPABILITIES', 'target': 1, 'width': 4, 'delta': -300, 'sites': [878, 905, 3900, 3928]},
    {'symbol': 'BYTES_PER_AUDIO_FRAME', 'target': 1, 'width': 4, 'delta': -324, 'sites': [918]},
    {'symbol': 'STATE_1EB8', 'target': 2, 'width': 2, 'delta': None, 'sites': [924, 1101, 1234, 1285, 1300, 1521, 1579]},
    {'symbol': 'STATE_1EC4', 'target': 2, 'width': 2, 'delta': None, 'sites': [1037, 1363, 1465, 1488, 1549, 1573, 1675, 4419]},
    {'symbol': 'STATE_EC734', 'target': 2, 'width': 4, 'delta': None, 'sites': [1077, 1205, 1369, 1494, 1639, 1661, 1709, 3768, 4031, 4151, 4454, 4581]},
    {'symbol': 'STATE_1EA8', 'target': 2, 'width': 2, 'delta': None, 'sites': [1109, 1242, 3832, 4235]},
    {'symbol': 'STATE_1EA4', 'target': 2, 'width': 2, 'delta': None, 'sites': [1116, 1249, 3823, 4273]},
    {'symbol': 'STATE_EC730', 'target': 2, 'width': 4, 'delta': None, 'sites': [1181]},
    {'symbol': 'STATE_1EC8', 'target': 2, 'width': 2, 'delta': None, 'sites': [1869, 1879, 1895, 1905, 1951, 1963, 2002, 2014, 2026, 2040, 2152, 2164, 2178, 2196, 2208, 2220, 2287, 2299, 2338, 2350, 2362, 2376, 2488, 2500, 2514, 2532, 2544, 2556, 2600, 2628, 2659, 2740, 2752, 2771, 2783, 2795, 2812, 2870, 2889, 2907, 2919, 2937, 2992, 3004, 3023, 3035, 3047, 3064, 3122, 3141, 3159, 3171, 3189]},
    {'symbol': 'STATE_1ECC', 'target': 2, 'width': 2, 'delta': None, 'sites': [1923, 2110, 2259, 2446, 2634, 2653, 2668, 2715, 2844, 2967, 3096, 4077, 4474]},
    {'symbol': 'CODE_26824', 'target': 1, 'width': 4, 'delta': -304, 'sites': [2684]},
    {'symbol': 'STATE_1ED8', 'target': 2, 'width': 2, 'delta': None, 'sites': [2763, 2800, 2881, 2900, 4111, 4128, 4504, 4517]},
    {'symbol': 'STATE_1EDC', 'target': 2, 'width': 2, 'delta': None, 'sites': [2823, 2930, 4143, 4533]},
    {'symbol': 'STATE_1ED0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3015, 3052, 3133, 3152]},
    {'symbol': 'STATE_1ED4', 'target': 2, 'width': 2, 'delta': None, 'sites': [3075, 3182]},
    {'symbol': 'STATE_AD0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3257]},
    {'symbol': 'STATE_14A0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3371, 3551]},
    {'symbol': 'STATE_AD8', 'target': 2, 'width': 2, 'delta': None, 'sites': [3467, 3592]},
    {'symbol': 'STATE_ADC', 'target': 2, 'width': 2, 'delta': None, 'sites': [3490, 3507, 3528, 3571]},
    {'symbol': 'STATE_1EB0', 'target': 2, 'width': 2, 'delta': None, 'sites': [3712, 3787, 3975, 4050, 4390, 4599]},
    {'symbol': 'AUDIO_IRQ_VECTORS', 'target': 1, 'width': 4, 'delta': -388, 'sites': [3755, 4018, 4318, 4568]},
    {'symbol': 'STATE_1EAC', 'target': 2, 'width': 2, 'delta': None, 'sites': [3841]},
    {'symbol': 'CODE_2699C', 'target': 1, 'width': 4, 'delta': 72, 'sites': [4365]},
],
'src/game/audio_backend_dispatch_2b608.asm': [
    {'symbol': 'STATE_1FEC', 'target': 2, 'width': 2, 'delta': None, 'sites': [42, 775, 1315, 1338, 1353, 1393, 2065]},
    {'symbol': 'STATE_EF1D0', 'target': 2, 'width': 4, 'delta': None, 'sites': [55, 710, 783, 1431, 1691, 1854, 1907, 2088, 2304]},
    {'symbol': 'STATE_EF218', 'target': 2, 'width': 4, 'delta': None, 'sites': [147, 156, 698, 720, 735, 1913, 1923, 1938, 2310, 2328]},
    {'symbol': 'STATE_EF21C', 'target': 2, 'width': 4, 'delta': None, 'sites': [203, 1658, 1993]},
    {'symbol': 'CODE_2B608', 'target': 1, 'width': 4, 'delta': 0, 'sites': [293]},
    {'symbol': 'STATE_2000', 'target': 2, 'width': 2, 'delta': None, 'sites': [317, 368, 425, 528, 565, 607, 659, 814, 840, 879, 913, 984, 1019, 1037, 1055, 1073, 1094, 1165, 1201, 1256, 1361, 1409, 1482, 1885, 1971, 2225, 2253]},
    {'symbol': 'STATE_1FF4', 'target': 2, 'width': 2, 'delta': None, 'sites': [765, 1297, 1488]},
    {'symbol': 'STATE_EF1D8', 'target': 2, 'width': 4, 'delta': None, 'sites': [874, 951, 1133, 1228]},
    {'symbol': 'STATE_1FFC', 'target': 2, 'width': 2, 'delta': None, 'sites': [892, 1209, 1288, 1899]},
    {'symbol': 'STATE_EF1D4', 'target': 2, 'width': 4, 'delta': None, 'sites': [1116, 1437, 1696, 1849]},
    {'symbol': 'STATE_1FF0', 'target': 2, 'width': 2, 'delta': None, 'sites': [1306, 1327, 1372, 1399, 1468, 2059]},
    {'symbol': 'STATE_1FF8', 'target': 2, 'width': 2, 'delta': None, 'sites': [1380, 2048]},
    {'symbol': 'STATE_1FE8', 'target': 2, 'width': 2, 'delta': None, 'sites': [1425, 1448, 1740, 1788, 1806]},
    {'symbol': 'CODE_2B624', 'target': 1, 'width': 4, 'delta': 28, 'sites': [2033]},
    {'symbol': 'MIDI_PAYLOAD_LENGTHS', 'target': 1, 'width': 4, 'delta': -248, 'sites': [2193]},
    {'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4, 'delta': 297, 'sites': [0]},
    {'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4, 'delta': 353, 'sites': [4]},
    {'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4, 'delta': 410, 'sites': [8]},
    {'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4, 'delta': 467, 'sites': [12]},
    {'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4, 'delta': 559, 'sites': [16]},
    {'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4, 'delta': 601, 'sites': [20]},
    {'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4, 'delta': 643, 'sites': [24]},
],
'src/game/configure_music_callbacks_1.asm': [
    {'symbol': 'MUSIC_ERROR', 'target': 2, 'width': 2, 'delta': None, 'sites': [28, 150]},
    {'symbol': 'CODE_2DB28', 'target': 1, 'width': 4, 'delta': None, 'sites': [36]},
    {'symbol': 'CODE_2DB40', 'target': 1, 'width': 4, 'delta': None, 'sites': [43]},
    {'symbol': 'CODE_2DB54', 'target': 1, 'width': 4, 'delta': None, 'sites': [50]},
    {'symbol': 'CODE_2DB68', 'target': 1, 'width': 4, 'delta': None, 'sites': [57]},
    {'symbol': 'CODE_2DB7C', 'target': 1, 'width': 4, 'delta': None, 'sites': [64]},
    {'symbol': 'CODE_2DB88', 'target': 1, 'width': 4, 'delta': None, 'sites': [71]},
    {'symbol': 'CODE_2DB94', 'target': 1, 'width': 4, 'delta': None, 'sites': [78]},
    {'symbol': 'CODE_272C8', 'target': 1, 'width': 4, 'delta': None, 'sites': [116]},
    {'symbol': 'CODE_27224', 'target': 1, 'width': 4, 'delta': None, 'sites': [123]},
],
}
MUSIC_CONFIG1_INTERIORS={'FUNCTION_2DAE8': 184, 'FUNCTION_27374': 2592, 'FUNCTION_274DC': 2952, 'FUNCTION_2BB58': 1360, 'CODE_2DB28': 248, 'CODE_2DB40': 272, 'CODE_2DB54': 292, 'CODE_2DB68': 312, 'CODE_2DB7C': 332, 'CODE_2DB88': 344, 'CODE_2DB94': 356, 'CODE_272C8': 2420, 'CODE_27224': 2256}
MUSIC_CONFIG1_TARGET_SOURCES={'FUNCTION_2DAE8': 'src/game/audio_library_2da30.asm', 'FUNCTION_27374': 'src/game/audio_backend_26954.asm', 'FUNCTION_274DC': 'src/game/audio_backend_26954.asm', 'FUNCTION_2BB58': 'src/game/audio_backend_dispatch_2b608.asm', 'CODE_2DB28': 'src/game/audio_library_2da30.asm', 'CODE_2DB40': 'src/game/audio_library_2da30.asm', 'CODE_2DB54': 'src/game/audio_library_2da30.asm', 'CODE_2DB68': 'src/game/audio_library_2da30.asm', 'CODE_2DB7C': 'src/game/audio_library_2da30.asm', 'CODE_2DB88': 'src/game/audio_library_2da30.asm', 'CODE_2DB94': 'src/game/audio_library_2da30.asm', 'CODE_272C8': 'src/game/audio_backend_26954.asm', 'CODE_27224': 'src/game/audio_backend_26954.asm'}

def music_config1_context(blob,manifest,version,name,start):
    key=version,name;identity=TARGETS.get(key)
    if identity is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:
        raise ValueError('Music installer requires a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('Music installer manifest identity differs')
    layout,pages,data_at=parse(blob);bound=min(layout.code_size,len(blob)-data_at);starts={}
    for source,(at,size,digest) in MUSIC_CONFIG1_ANCHORS[key].items():
        matches=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(matches)!=1:raise ValueError('Music installer requires unique full contexts')
        p,a=matches[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=data_at+at or not 0<=at<=bound-size:
            raise ValueError('Sliced or displaced music installer context')
        code=blob[data_at+at:data_at+at+size]
        if hashlib.sha256(code).hexdigest()!=digest:raise ValueError('Complete music installer context bytes differ')
        expected={}
        for field in MUSIC_CONFIG1_CONTEXT_FIELDS[source]:
            for site in field['sites']:
                target=int.from_bytes(code[site:site+4],'little');obj=field['target'];width=field['width']
                limit=layout.code_size if obj==1 else layout.data_size
                if not 0<=target<=limit-4 or (width==2 and target>0xffff):raise ValueError('Music installer context target outside object')
                expected[site]=(obj,target,width)
        require_canonical_page_fixups(pages,at,size,expected);starts[source]=at
    if starts['src/game/configure_music_callbacks_1.asm']!=start:raise ValueError('Displaced music installer public')
    targets={'MUSIC_ERROR':fade_state_targets(blob,version,name,return_error=True)}
    for define,delta in MUSIC_CONFIG1_INTERIORS.items():
        parent=MUSIC_CONFIG1_TARGET_SOURCES[define]
        targets[define]=starts[parent]+delta
    return targets

def music_config1_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import MUSIC_CONFIG1_PUBLIC,MUSIC_CONFIG1_TEMPLATE,MUSIC_CONFIG1_BINDINGS
    entry=REPLACEMENTS['src/game/configure_music_callbacks_1.asm']
    if (type(fragment) is not Mixed32Fragment or fragment.data!=MUSIC_CONFIG1_TEMPLATE or fragment.bindings!=MUSIC_CONFIG1_BINDINGS or
            entry.get('symbol')!=MUSIC_CONFIG1_PUBLIC or entry.get('entry_offset',0)!=0 or entry.get('data_ranges',[])!=[] or defines.get('CODE_BASE')!=start):
        raise ValueError('Wrong complete music callback installer fragment')
    if row['source']!='configure_music_callbacks_1' or row['size']!=160 or edition.get('size',160)!=160 or edition.get('fields',row['fields'])!=MUSIC_CONFIG1_CONTEXT_FIELDS['src/game/configure_music_callbacks_1.asm']:
        raise ValueError('Wrong music callback installer layout')
    manifest=game_manifest()
    targets=music_config1_context(blob,manifest,version,name,start);expected={};absolute=[];relative=[]
    for b in fragment.bindings:
        target=targets[b.define]
        if b.kind=='rel32':
            if edition.get('calls',{}).get(b.define)!=target-start or defines.get(b.define)!=target-start:raise ValueError('Wrong music installer native call')
            relative.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,code_offset=target,interior_offset=MUSIC_CONFIG1_INTERIORS[b.define]))
        else:
            obj,width=(2,2) if b.define=='MUSIC_ERROR' else (1,4)
            if edition.get('values',{}).get(b.define)!=target or (b.define in defines and defines[b.define]!=target):raise ValueError('Wrong music installer absolute target')
            defines[b.define]=target;expected[b.offset]=(obj,target,width)
            absolute.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,target_object=obj,target_offset=target,record_width=width))
    _,pages,_=parse(blob);require_canonical_page_fixups(pages,start,160,expected)
    return expected,absolute,relative

MUSIC_CONFIG2_ANCHORS={('patched-1994-11-04', 'LAART000.DAT'): {'src/game/audio_backend_dispatch_2b608.asm': (177368,
                                                                                        2365,
                                                                                        '0622dc554a0b2d79515365bdb4739ce3a74f6724463cae18b3779a96d3e0b8dc'),
                                          'src/game/audio_backend_query_2d180.asm': (184400,
                                                                                     2213,
                                                                                     '5babb8a64643655ffa7e495a143cef5b4a79c0f5668fa9ee7cb412424ed5d541'),
                                          'src/game/configure_music_callbacks_2.asm': (149408,
                                                                                       128,
                                                                                       'c0101c7539caa732f4e4bb65aedd6a79b7a7038340bbb48303e8ea8c4161cdfa')},
 ('patched-1994-11-04', 'LTART000.DAT'): {'src/game/audio_backend_dispatch_2b608.asm': (145608,
                                                                                        2365,
                                                                                        '0c5bca74a876829ff2fdd2e68ca4c76d4633d65ba9fcf2c4a17f492228466c64'),
                                          'src/game/audio_backend_query_2d180.asm': (152640,
                                                                                     2213,
                                                                                     '5b61509e785333cf79f715abc842bee67b47bb7ba3787a5cf780f854ed396cd7'),
                                          'src/game/configure_music_callbacks_2.asm': (117696,
                                                                                       128,
                                                                                       '6b3328e7b46f9923926ad84f28e5cf4c973f34d9a50903b10da913ac916fd2a5')},
 ('retail-1.00', 'LAART000.DAT'): {'src/game/audio_backend_dispatch_2b608.asm': (177672,
                                                                                 2365,
                                                                                 'a3bec8599ab72cf00357ec49f8df45ed9bb5210dc3e6a9a23f9b39e47bb8513f'),
                                   'src/game/audio_backend_query_2d180.asm': (184704,
                                                                              2213,
                                                                              '62e27c5bcd4a305cddc06b0178e004960dbafbbba1b041b351ff5f92ca494c63'),
                                   'src/game/configure_music_callbacks_2.asm': (149776,
                                                                                128,
                                                                                '4bd2fe87685df753a8908c68e3032f6b5ac0138b082298a63688b849649eb776')},
 ('retail-1.00', 'LTART000.DAT'): {'src/game/audio_backend_dispatch_2b608.asm': (145640,
                                                                                 2365,
                                                                                 '8bd2dc0b059aaad5f3983277cf3d1dbd8ef0a457cb3a7a74d94dd3b92de468b9'),
                                   'src/game/audio_backend_query_2d180.asm': (152672,
                                                                              2213,
                                                                              '2d99d024345a41a1a16f64d53d0990f90f0c80489013476d4ca0d30042a8bfe1'),
                                   'src/game/configure_music_callbacks_2.asm': (117776,
                                                                                128,
                                                                                'a5f6d13e4820b846b34c5e22c1d274dbaec3a50cb166dc7330c2a70687d30a3c')}}
MUSIC_CONFIG2_CONTEXT_FIELDS={
'src/game/audio_backend_dispatch_2b608.asm': [
    {'delta': None, 'sites': [42, 775, 1315, 1338, 1353, 1393, 2065], 'symbol': 'STATE_1FEC', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [55, 710, 783, 1431, 1691, 1854, 1907, 2088, 2304], 'symbol': 'STATE_EF1D0', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [147, 156, 698, 720, 735, 1913, 1923, 1938, 2310, 2328], 'symbol': 'STATE_EF218', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [203, 1658, 1993], 'symbol': 'STATE_EF21C', 'target': 2, 'width': 4},
    {'delta': 0, 'sites': [293], 'symbol': 'CODE_2B608', 'target': 1, 'width': 4},
    {'delta': None, 'sites': [317, 368, 425, 528, 565, 607, 659, 814, 840, 879, 913, 984, 1019, 1037, 1055, 1073, 1094, 1165, 1201, 1256, 1361, 1409, 1482, 1885, 1971, 2225, 2253], 'symbol': 'STATE_2000', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [765, 1297, 1488], 'symbol': 'STATE_1FF4', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [874, 951, 1133, 1228], 'symbol': 'STATE_EF1D8', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [892, 1209, 1288, 1899], 'symbol': 'STATE_1FFC', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [1116, 1437, 1696, 1849], 'symbol': 'STATE_EF1D4', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [1306, 1327, 1372, 1399, 1468, 2059], 'symbol': 'STATE_1FF0', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [1380, 2048], 'symbol': 'STATE_1FF8', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [1425, 1448, 1740, 1788, 1806], 'symbol': 'STATE_1FE8', 'target': 2, 'width': 2},
    {'delta': 28, 'sites': [2033], 'symbol': 'CODE_2B624', 'target': 1, 'width': 4},
    {'delta': -248, 'sites': [2193], 'symbol': 'MIDI_PAYLOAD_LENGTHS', 'target': 1, 'width': 4},
    {'delta': 297, 'sites': [0], 'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4},
    {'delta': 353, 'sites': [4], 'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4},
    {'delta': 410, 'sites': [8], 'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4},
    {'delta': 467, 'sites': [12], 'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4},
    {'delta': 559, 'sites': [16], 'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4},
    {'delta': 601, 'sites': [20], 'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4},
    {'delta': 643, 'sites': [24], 'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4},
],
'src/game/audio_backend_query_2d180.asm': [
    {'delta': 0, 'sites': [50, 69], 'symbol': 'CODE_2D180', 'target': 1, 'width': 4},
    {'delta': None, 'sites': [55, 274, 552, 1087, 1148, 1244, 1659, 1693, 1752, 1807, 1861, 2183], 'symbol': 'STATE_2720', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [74], 'symbol': 'STATE_E48', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [80], 'symbol': 'STATE_E60', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [86], 'symbol': 'STATE_E7C', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [92, 120, 1076, 1228, 1801], 'symbol': 'STATE_2724', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [102], 'symbol': 'STATE_EAC', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [108], 'symbol': 'STATE_ED0', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [114], 'symbol': 'STATE_EF8', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [130], 'symbol': 'STATE_F18', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [166], 'symbol': 'STATE_EFA1C', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [172], 'symbol': 'STATE_EFA20', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [178], 'symbol': 'STATE_EFA24', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [184], 'symbol': 'STATE_EFA28', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [190], 'symbol': 'STATE_EFA2C', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [199], 'symbol': 'STATE_EFA30', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [208], 'symbol': 'STATE_EFA34', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [214, 1998, 2052], 'symbol': 'STATE_F2B7A', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [220], 'symbol': 'STATE_EFA38', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [226, 2064], 'symbol': 'STATE_F2B83', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [243], 'symbol': 'STATE_F38', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [284, 446, 916], 'symbol': 'STATE_F0A3C', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [321, 401], 'symbol': 'STATE_F44', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [364], 'symbol': 'STATE_26C1', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [485], 'symbol': 'STATE_F4C', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [597], 'symbol': 'STATE_F50', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [627, 886, 951], 'symbol': 'STATE_F2B8C', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [640, 716, 849, 1378], 'symbol': 'STATE_EFA3C', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [663], 'symbol': 'STATE_F54', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [706, 839, 1368, 1436, 1928, 1940, 1946, 1955], 'symbol': 'STATE_F3498', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [722, 807, 855, 1263, 1279, 1384, 1452], 'symbol': 'STATE_F0E8C', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [749, 801, 1168, 1406, 1489], 'symbol': 'STATE_F0F8C', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [761, 780, 1273], 'symbol': 'STATE_F0A8C', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [1010], 'symbol': 'STATE_F6C', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [1187, 1727], 'symbol': 'STATE_F348C', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [1446], 'symbol': 'STATE_F023C', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [1594, 1613, 2096], 'symbol': 'STATE_2718', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [1629, 1644, 1665, 1830, 1855, 1874, 2177, 2196], 'symbol': 'STATE_271C', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [1707, 1776], 'symbol': 'STATE_2714', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [1770], 'symbol': 'STATE_F3490', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [1922], 'symbol': 'STATE_F3494', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [1992], 'symbol': 'STATE_F0E88', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [2004], 'symbol': 'STATE_F0E89', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [2010, 2058], 'symbol': 'STATE_F0A84', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [2016], 'symbol': 'STATE_F0E8A', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [2034], 'symbol': 'STATE_F0E8B', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [2040], 'symbol': 'STATE_F2B71', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [2046], 'symbol': 'STATE_F0A80', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [2070], 'symbol': 'STATE_F0A88', 'target': 2, 'width': 4},
    {'delta': None, 'sites': [2106], 'symbol': 'STATE_26B4', 'target': 2, 'width': 2},
    {'delta': 54, 'sites': [0], 'symbol': 'TABLE_TARGET_0', 'target': 1, 'width': 4},
    {'delta': 73, 'sites': [4], 'symbol': 'TABLE_TARGET_1', 'target': 1, 'width': 4},
    {'delta': 79, 'sites': [8], 'symbol': 'TABLE_TARGET_2', 'target': 1, 'width': 4},
    {'delta': 85, 'sites': [12], 'symbol': 'TABLE_TARGET_3', 'target': 1, 'width': 4},
    {'delta': 129, 'sites': [16], 'symbol': 'TABLE_TARGET_4', 'target': 1, 'width': 4},
    {'delta': 91, 'sites': [20], 'symbol': 'TABLE_TARGET_5', 'target': 1, 'width': 4},
    {'delta': 101, 'sites': [24], 'symbol': 'TABLE_TARGET_6', 'target': 1, 'width': 4},
    {'delta': 107, 'sites': [28], 'symbol': 'TABLE_TARGET_7', 'target': 1, 'width': 4},
    {'delta': 113, 'sites': [32], 'symbol': 'TABLE_TARGET_8', 'target': 1, 'width': 4},
    {'delta': 119, 'sites': [36], 'symbol': 'TABLE_TARGET_9', 'target': 1, 'width': 4},
],
'src/game/configure_music_callbacks_2.asm': [
    {'delta': None, 'sites': [27, 117], 'symbol': 'MUSIC_ERROR', 'target': 2, 'width': 2},
    {'delta': None, 'sites': [36], 'symbol': 'CODE_2D76C', 'target': 1, 'width': 4},
    {'delta': None, 'sites': [43], 'symbol': 'CODE_2D710', 'target': 1, 'width': 4},
    {'delta': None, 'sites': [50], 'symbol': 'CODE_2D77C', 'target': 1, 'width': 4},
    {'delta': None, 'sites': [57], 'symbol': 'CODE_2D6D4', 'target': 1, 'width': 4},
    {'delta': None, 'sites': [64], 'symbol': 'CODE_2D784', 'target': 1, 'width': 4},
    {'delta': None, 'sites': [71], 'symbol': 'CODE_2D7A4', 'target': 1, 'width': 4},
    {'delta': None, 'sites': [78], 'symbol': 'CODE_2D7CC', 'target': 1, 'width': 4},
],
}

MUSIC_CONFIG2_INTERIORS={'FUNCTION_2D8E4':0x764,'FUNCTION_2BB58':0x550,
    'CODE_2D76C':0x5ec,'CODE_2D710':0x590,'CODE_2D77C':0x5fc,'CODE_2D6D4':0x554,
    'CODE_2D784':0x604,'CODE_2D7A4':0x624,'CODE_2D7CC':0x64c}

def music_config2_context(blob,manifest,version,name,start):
    key=version,name;identity=TARGETS.get(key)
    if identity is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:
        raise ValueError('Music installer requires a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('Music installer manifest identity differs')
    layout,pages,data_at=parse(blob);bound=min(layout.code_size,len(blob)-data_at);starts={}
    for source,(at,size,digest) in MUSIC_CONFIG2_ANCHORS[key].items():
        matches=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(matches)!=1:raise ValueError('Music installer requires unique full contexts')
        p,a=matches[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=data_at+at or not 0<=at<=bound-size:
            raise ValueError('Sliced or displaced music installer context')
        code=blob[data_at+at:data_at+at+size]
        if hashlib.sha256(code).hexdigest()!=digest:raise ValueError('Complete music installer context bytes differ')
        expected={}
        for field in MUSIC_CONFIG2_CONTEXT_FIELDS[source]:
            for site in field['sites']:
                target=int.from_bytes(code[site:site+4],'little');obj=field['target'];width=field['width']
                limit=layout.code_size if obj==1 else layout.data_size
                if not 0<=target<=limit-4 or (width==2 and target>0xffff):raise ValueError('Music installer context target outside object')
                expected[site]=(obj,target,width)
        require_canonical_page_fixups(pages,at,size,expected);starts[source]=at
    if starts['src/game/configure_music_callbacks_2.asm']!=start:raise ValueError('Displaced music installer public')
    targets={'MUSIC_ERROR':fade_state_targets(blob,version,name,return_error=True)}
    for define,delta in MUSIC_CONFIG2_INTERIORS.items():
        parent='src/game/audio_backend_dispatch_2b608.asm' if define=='FUNCTION_2BB58' else 'src/game/audio_backend_query_2d180.asm'
        targets[define]=starts[parent]+delta
    return targets

def music_config2_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import MUSIC_CONFIG2_PUBLIC,MUSIC_CONFIG2_TEMPLATE,MUSIC_CONFIG2_BINDINGS
    entry=REPLACEMENTS['src/game/configure_music_callbacks_2.asm']
    if (type(fragment) is not Mixed32Fragment or fragment.data!=MUSIC_CONFIG2_TEMPLATE or fragment.bindings!=MUSIC_CONFIG2_BINDINGS or
            entry.get('symbol')!=MUSIC_CONFIG2_PUBLIC or entry.get('entry_offset',0)!=0 or entry.get('data_ranges',[])!=[] or defines.get('CODE_BASE')!=start):
        raise ValueError('Wrong complete music callback installer fragment')
    if row['source']!='configure_music_callbacks_2' or row['size']!=128 or edition.get('size',128)!=128 or edition.get('fields',row['fields'])!=MUSIC_CONFIG2_CONTEXT_FIELDS['src/game/configure_music_callbacks_2.asm']:
        raise ValueError('Wrong music callback installer layout')
    manifest=game_manifest()
    targets=music_config2_context(blob,manifest,version,name,start);expected={};absolute=[];relative=[]
    for b in fragment.bindings:
        target=targets[b.define]
        if b.kind=='rel32':
            if edition.get('calls',{}).get(b.define)!=target-start or defines.get(b.define)!=target-start:raise ValueError('Wrong music installer native call')
            relative.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,code_offset=target,interior_offset=MUSIC_CONFIG2_INTERIORS[b.define]))
        else:
            obj,width=(2,2) if b.define=='MUSIC_ERROR' else (1,4)
            if edition.get('values',{}).get(b.define)!=target or (b.define in defines and defines[b.define]!=target):raise ValueError('Wrong music installer absolute target')
            defines[b.define]=target;expected[b.offset]=(obj,target,width)
            absolute.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,target_object=obj,target_offset=target,record_width=width))
    _,pages,_=parse(blob);require_canonical_page_fixups(pages,start,128,expected)
    return expected,absolute,relative

def dispatch_error_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import DispatchErrorFragment,DISPATCH_ERROR_TEMPLATE,DISPATCH_ERROR_BINDINGS
    entry=REPLACEMENTS['src/game/music_error_message.asm']
    if (type(fragment) is not DispatchErrorFragment or fragment.data!=DISPATCH_ERROR_TEMPLATE or
            fragment.bindings!=DISPATCH_ERROR_BINDINGS or fragment.internal_targets!=DispatchErrorFragment.internal_targets or
            defines.get('CODE_BASE')!=start or entry.get('entry_offset')!=32 or entry.get('data_ranges')!=[[0,32]]):
        raise ValueError('Wrong complete dispatch-error fragment or attribution')
    if (row['source']!='music_error_message' or row['size']!=112 or edition.get('size',112)!=112 or
            edition.get('fields',row['fields'])!=DISPATCH_ERROR_FIELDS):
        raise ValueError('Wrong complete dispatch-error layout or relocation roles')
    manifest=game_manifest()
    runtime_error_text_targets(blob,manifest,version,name)
    layout,pages,data_at=parse(blob)
    image=next(im for im in manifest['images'] if (im['version'],im['program'])==(version,name))
    def locate(source,size):
        matches=[(p,manifest['assemblies'][p['assembly']]) for p in image['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(matches)!=1:raise ValueError('Dispatch-error requires unique full placements')
        p,a=matches[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size:raise ValueError('Sliced dispatch-error context')
        return p['offset']
    if locate('src/game/music_error_message.asm',112)!=data_at+start or not 0<=start<=min(layout.code_size,len(blob)-data_at)-112:
        raise ValueError('Displaced or out-of-range dispatch-error entry')
    parent=locate('src/game/shared_data.asm',4008)
    shared=parent-data_at-layout.code_pages*4096
    targets={'MUSIC_ERROR':fade_state_targets(blob,version,name,return_error=True)}
    for define,offset,text in DISPATCH_ERROR_MESSAGES:
        target=shared+offset
        if not 0<=target<=min(0xffff,layout.data_size-len(text)) or blob[parent+offset:parent+offset+len(text)]!=text:
            raise ValueError('Dispatch-error message differs or is outside DATA')
        targets[define]=target
    expected={};absolute=[]
    for b in fragment.bindings:
        target=targets[b.define]
        if edition.get('values',{}).get(b.define)!=target or (b.define in defines and defines[b.define]!=target):
            raise ValueError('Dispatch-error DATA role differs')
        defines[b.define]=target;expected[b.offset]=(2,target,2)
        absolute.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,target_object=2,target_offset=target,record_width=2))
    for site,delta in fragment.internal_targets:
        expected[site]=(1,start+delta,4)
        absolute.append(dict(offset=site,symbol='CODE_BASE',target_source='src/game/music_error_message.asm',target_object=1,target_offset=start+delta,record_width=4,internal=True))
    if 'MUSIC_ERROR_MESSAGE_TABLE' in defines and defines['MUSIC_ERROR_MESSAGE_TABLE']!=start:raise ValueError('Wrong dispatch-error table base')
    defines['MUSIC_ERROR_MESSAGE_TABLE']=start
    require_canonical_page_fixups(pages,start,112,expected)
    return expected,absolute,[]


def select_music_context(blob,manifest,version,name,start):
    """Check three full callback installers and independently bracket the BSS record."""
    key=version,name;identity=TARGETS.get(key)
    if identity is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:
        raise ValueError('Music selector requires a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('Music selector image identity differs')
    layout,pages,data_at=parse(blob);bound=min(layout.code_size,len(blob)-data_at)
    def locate(source,size,at):
        matches=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(matches)!=1:raise ValueError('Music selector needs unique full placements')
        p,a=matches[0]
        if p['start']!=0 or p['size']!=size or a['size']!=size or p['offset']!=data_at+at or not 0<=at<=bound-size:
            raise ValueError('Sliced or displaced music selector context')
    locate('src/game/select_music_device.asm',108,start)
    targets={}
    for number,(source,(at,size,digest)) in enumerate(SELECT_MUSIC_HELPER_ANCHORS[key].items()):
        locate(source,size,at);code=blob[data_at+at:data_at+at+size]
        if hashlib.sha256(code).hexdigest()!=digest:raise ValueError('Complete music installer bytes differ')
        expected={}
        for site,obj,width in SELECT_MUSIC_HELPER_ROLES[source]:
            target=int.from_bytes(code[site:site+4],'little');limit=layout.code_size if obj==1 else layout.data_size
            if not 0<=target<=limit-4 or (width==2 and target>0xffff):raise ValueError('Music installer target outside object')
            expected[site]=(obj,target,width)
        require_canonical_page_fixups(pages,at,size,expected)
        call={'src/game/configure_music_callbacks_0.asm':'FUNCTION_247BC','src/game/configure_music_callbacks_1.asm':'FUNCTION_24870','src/game/configure_music_callbacks_2.asm':'FUNCTION_24910'}[source]
        targets[call]=at
    state=fade_state_targets(blob,version,name)
    configuration=state['FADE_STEP'][0]+4
    stored=(layout.data_pages-1)*4096+layout.final_page_size
    if (state['FADE_STEP'][1]!=4 or state['FADE_TICKS_REMAINING'][1]!=4 or
            configuration!=state['FADE_TICKS_REMAINING'][0]-44 or configuration%4 or
            layout.data_pages<1 or not 1<=layout.final_page_size<=4096 or
            configuration<stored or configuration+44>layout.data_size):
        raise ValueError('Music configuration is not the full aligned44-byte BSS gap')
    targets.update(MUSIC_CONFIGURATION=configuration,MUSIC_ERROR=fade_state_targets(blob,version,name,return_error=True),
                   MUSIC_DEVICE=music_backend_control_target(blob,version,name,return_device=True))
    return targets


def select_music_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import SelectMusicFragment,SELECT_MUSIC_BINDINGS,SELECT_MUSIC_TEMPLATE
    if (type(fragment) is not SelectMusicFragment or fragment.data!=SELECT_MUSIC_TEMPLATE or
            fragment.internal_targets!=SelectMusicFragment.internal_targets or fragment.bindings!=SELECT_MUSIC_BINDINGS or defines.get('CODE_BASE')!=start):
        raise ValueError('Wrong complete music selector fragment')
    entry=REPLACEMENTS['src/game/select_music_device.asm']
    if (row['source']!='select_music_device' or row['size']!=108 or edition.get('size',108)!=108 or
            edition.get('fields',row['fields'])!=SELECT_MUSIC_FIELDS or entry.get('entry_offset')!=32 or entry.get('data_ranges')!=[[0,32]]):
        raise ValueError('Music selector layout, roles or attribution differ')
    manifest=game_manifest()
    targets=select_music_context(blob,manifest,version,name,start);expected={};absolute=[];relative=[]
    for b in fragment.bindings:
        target=targets[b.define]
        if b.kind=='rel32':
            if edition.get('calls',{}).get(b.define)!=target-start or defines.get(b.define)!=target-start:raise ValueError('Music selector native call differs')
            relative.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,code_offset=target))
        else:
            declared=(MAP_LOAD_LAYOUT[version,name][6]+4600 if b.define=='MUSIC_CONFIGURATION' else edition.get('values',{}).get(b.define))
            if declared!=target or (b.define in defines and defines[b.define]!=target):raise ValueError('Music selector DATA role differs')
            width=4 if b.define=='MUSIC_CONFIGURATION' else 2
            defines[b.define]=target;expected[b.offset]=(2,target,width)
            absolute.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,target_object=2,target_offset=target,record_width=width))
    for site,delta in fragment.internal_targets:
        expected[site]=(1,start+delta,4)
        absolute.append(dict(offset=site,symbol='CODE_BASE',target_source='src/game/select_music_device.asm',target_object=1,target_offset=start+delta,record_width=4,internal=True))
    if 'SELECT_MUSIC_DEVICE_TABLE' in defines and defines['SELECT_MUSIC_DEVICE_TABLE']!=start:raise ValueError('Wrong music selector table base')
    defines['SELECT_MUSIC_DEVICE_TABLE']=start
    _,pages,_=parse(blob);require_canonical_page_fixups(pages,start,108,expected)
    return expected,absolute,relative


def music_operation04_context(blob,manifest,version,name,start):
    """Anchor both native interiors through the full unsliced backend and all LE writes."""
    key=version,name;identity=TARGETS.get(key)
    if identity is None or hashlib.sha256(blob).hexdigest()!=identity or manifest.get('format')!=1:
        raise ValueError('Music-operation04 requires a pinned reference')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==key]
    if len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('Music-operation04 image identity differs')
    layout,pages,data_at=parse(blob);bound=min(layout.code_size,len(blob)-data_at)
    def locate(source,size):
        matches=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(matches)!=1:raise ValueError('Music-operation04 requires unique full placements')
        p,a=matches[0];at=p['offset']-data_at
        if p['start']!=0 or p['size']!=size or a['size']!=size or not 0<=at<=bound-size:
            raise ValueError('Sliced or out-of-range music-operation04 context')
        return at,a
    public,_=locate('src/game/music_operation_04.asm',108)
    if public!=start:raise ValueError('Displaced music-operation04 placement')
    parent,assembly=locate('src/game/audio_backend_dispatch_2b608.asm',2365)
    digest=MUSIC_OPERATION04_BACKEND_HASHES.get(key)
    code=blob[data_at+parent:data_at+parent+2365]
    if digest is None or hashlib.sha256(code).hexdigest()!=digest:
        raise ValueError('Complete music-operation04 backend bytes differ')
    rows=[r for r in ENGINE_HELPER_LAYOUTS if r['source']=='audio_backend_dispatch_2b608']
    if len(rows)!=1 or rows[0]['size']!=2365:raise ValueError('Wrong complete music backend layout')
    row=rows[0];editions=[e for e in row['editions'] if (e['version'],e['name'])==key]
    if len(editions)!=1:raise ValueError('Wrong unique music backend edition')
    e=editions[0];mapping=MAP_LOAD_LAYOUT[key]
    if (e.get('size',2365)!=2365 or e.get('fields',row['fields'])!=MUSIC_OPERATION04_BACKEND_FIELDS or
            mapping[0]+mapping[3]-0x40c4+row['offset']+e.get('offset_delta',0)!=parent):
        raise ValueError('Music backend position or relocation roles differ')
    expected={}
    for field in MUSIC_OPERATION04_BACKEND_FIELDS:
        target=(e.get('values',{}).get(field['symbol']) if field['delta'] is None else
                (parent if field['target']==1 else mapping[6])+field['delta'])
        limit=layout.code_size if field['target']==1 else layout.data_size
        if type(target) is not int or not 0<=target<=limit-4 or (field['width']==2 and target>0xffff):
            raise ValueError('Music backend target outside declared object')
        for site in field['sites']:
            if int.from_bytes(code[site:site+4],'little')!=target:raise ValueError('Music backend field bytes differ')
            expected[site]=(field['target'],target,field['width'])
    compare_fixups(pages,parent,2365,expected,'complete music-operation04 backend')
    require_canonical_page_fixups(pages,parent,2365,expected)
    stop=music_query_or_error_target(blob,version,name,error=True,return_backend=True)
    if stop!=parent+0x558:raise ValueError('Music stop does not select backend interior558')
    return dict(MUSIC_DEVICE=music_backend_control_target(blob,version,name,return_device=True),
                MUSIC_ERROR=fade_state_targets(blob,version,name,return_error=True),
                FUNCTION_2BB60=stop,FUNCTION_2BBB8=parent+0x5b0)


def music_operation04_targets(fragment,row,edition,start,version,name,defines,blob):
    from omf_leaf import MusicOperation04Fragment,MUSIC_OPERATION04_BINDINGS,MUSIC_OPERATION04_TEMPLATE
    if (type(fragment) is not MusicOperation04Fragment or fragment.data!=MUSIC_OPERATION04_TEMPLATE or
            fragment.internal_targets!=MusicOperation04Fragment.internal_targets or
            fragment.bindings!=MUSIC_OPERATION04_BINDINGS or defines.get('CODE_BASE')!=start):
        raise ValueError('Wrong complete music-operation04 fragment')
    if row['source']!='music_operation_04' or row['size']!=108 or edition.get('size',108)!=108 or edition.get('fields',row['fields'])!=MUSIC_OPERATION04_FIELDS:
        raise ValueError('Wrong complete music-operation04 relocation roles')
    entry=REPLACEMENTS['src/game/music_operation_04.asm']
    if entry.get('entry_offset')!=32 or entry.get('data_ranges')!=[[0,32]]:
        raise ValueError('Music-operation04 entry or constant attribution differs')
    manifest=game_manifest()
    targets=music_operation04_context(blob,manifest,version,name,start)
    expected={};absolute=[];relative=[]
    for b in fragment.bindings:
        target=targets[b.define]
        if b.kind=='abs32':
            if edition.get('values',{}).get(b.define)!=target or (b.define in defines and defines[b.define]!=target):
                raise ValueError('Music-operation04 DATA binding differs')
            defines[b.define]=target;expected[b.offset]=(2,target,2)
            absolute.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,target_object=2,target_offset=target,record_width=2))
        else:
            if edition.get('calls',{}).get(b.define)!=target-start or defines.get(b.define)!=target-start:
                raise ValueError('Music-operation04 native interior call differs')
            relative.append(dict(offset=b.offset,symbol=b.symbol,target_source=b.target_source,code_offset=target,interior_offset=0x558 if b.define=='FUNCTION_2BB60' else 0x5b0))
    for site,delta in fragment.internal_targets:
        target=start+delta;expected[site]=(1,target,4)
        absolute.append(dict(offset=site,symbol='CODE_BASE',target_source='src/game/music_operation_04.asm',target_object=1,target_offset=target,record_width=4,internal=True))
    if 'MUSIC_OPERATION_04_TABLE' in defines and defines['MUSIC_OPERATION_04_TABLE']!=start:
        raise ValueError('Wrong music-operation04 dispatch base')
    defines['MUSIC_OPERATION_04_TABLE']=start
    _,pages,_=parse(blob)
    require_canonical_page_fixups(pages,start,108,expected)
    return expected,absolute,relative


def dma_error_message_targets(fragment,row,edition,start,version,name,defines,blob):
    """Keep the interior function entry, switch table and five DATA targets distinct."""
    from omf_leaf import DmaErrorFragment,DMA_ERROR_BINDINGS,DMA_ERROR_TEMPLATE
    if (not isinstance(fragment,DmaErrorFragment) or fragment.internal_targets!=DmaErrorFragment.internal_targets or fragment.bindings!=DMA_ERROR_BINDINGS
            or fragment.data!=DMA_ERROR_TEMPLATE or defines.get('CODE_BASE')!=start):
        raise ValueError('Wrong complete DMA error-message fragment')
    manifest=game_manifest()
    state=dma_validator_targets(blob,manifest,version,name)
    runtime_error_text_targets(blob,manifest,version,name)
    layout,_,data_at=parse(blob)
    image=next(im for im in manifest['images'] if (im['version'],im['program'])==(version,name))
    parent=next(p for p in image['pieces'] if manifest['assemblies'][p['assembly']]['source']=='src/game/shared_data.asm')
    shared=parent['offset']-data_at-layout.code_pages*4096
    offsets=(2416,2432,2464,2492)
    texts=(b'DMA channel ok.\0',b'DMA channel out of valid range.\0',b'Unsupported DMA channel.\0',b'Unknown DMA error code.\0')
    targets={'DMA_ERROR':state['DMA_ERROR']}
    for binding,offset,text in zip(DMA_ERROR_BINDINGS[1:],offsets,texts):
        target=shared+offset
        if not 0<=target<=0xffff or blob[parent['offset']+offset:parent['offset']+offset+len(text)]!=text:
            raise ValueError('DMA message outside pinned DATA text')
        targets[binding.define]=target
    fields=[dict(symbol='DMA_ERROR_DISPATCH',target=1,width=4,delta=0,sites=[26,45])]
    expected={};absolute=[]
    for binding in fragment.bindings:
        target=targets[binding.define]
        if edition.get('values',{}).get(binding.define)!=target or (binding.define in defines and defines[binding.define]!=target):
            raise ValueError('DMA error-message DATA role differs')
        defines[binding.define]=target;expected[binding.offset]=(2,target,2)
        fields.append(dict(symbol=binding.define,target=2,width=2,delta=None,sites=[binding.offset]))
        absolute.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,target_object=2,target_offset=target,record_width=2))
    for index,(site,delta) in enumerate(fragment.internal_targets):
        target=start+delta
        if not 0<=target<layout.code_size:raise ValueError('DMA switch target outside CODE')
        expected[site]=(1,target,4)
        if index<4:fields.append(dict(symbol='TABLE_TARGET_'+str(index),target=1,width=4,delta=delta,sites=[site]))
        absolute.append(dict(offset=site,symbol='CODE_BASE',target_source='src/game/dma_error_message.asm',target_object=1,target_offset=target,record_width=4,internal=True))
    if edition.get('fields',row['fields'])!=fields:raise ValueError('DMA switch differs from complete LE field roles')
    entry=REPLACEMENTS['src/game/dma_error_message.asm']
    if entry.get('entry_offset')!=16 or entry.get('data_ranges')!=[[0,16],[73,3]]:
        raise ValueError('DMA switch entry or constant attribution differs')
    if 'DMA_ERROR_DISPATCH' in defines and defines['DMA_ERROR_DISPATCH']!=start:raise ValueError('Wrong DMA dispatch base')
    defines['DMA_ERROR_DISPATCH']=start
    return expected,absolute,[]


MUSIC_ERROR_TEXT_OFFSETS=(2540,2544,2572,2592,2620,2648,2668,2700,2744,2776,2804,2836,2864,2912,2948,2976,3004,3036,3048,3064)
MUSIC_ERROR_TEXTS=(
    b'Ok\0',b'No more voices available\0',b'Base port not found\0',
    b'Invalid IRQ - run setgus\0',b'Invalid DMA - run setgus\0',b'OS already loaded\0',
    b"Can't unload OS.  Not loaded\0",b'No more memory available on UltraSound card\0',
    b'DMA channel busy (conflict?)\0',b'Too many interrupt handlers\0',
    b'No response from DMA channel\0',b'UltraSound card not found\0',
    b'Another program is using the UltraSound card\0',b'No more DOS multiplex interrupts\0',
    b'Timer value must be 1 or 2\0',b'Invalid or malformed patch\0',
    b'Old patch, run update program\0',b'DOS error\0',b'File not found\0',
    b'Unknown error\0')


def music_error_message_targets(fragment,row,edition,start,version,name,defines,blob):
    """Anchor all twenty strings and distinguish the nineteen table destinations."""
    from omf_leaf import MusicErrorFragment,MUSIC_ERROR_BINDINGS,MUSIC_ERROR_TEMPLATE
    if (not isinstance(fragment,MusicErrorFragment) or fragment.internal_targets!=MusicErrorFragment.internal_targets
            or fragment.bindings!=MUSIC_ERROR_BINDINGS or fragment.data!=MUSIC_ERROR_TEMPLATE
            or defines.get('CODE_BASE')!=start):raise ValueError('Wrong complete music error-message fragment')
    manifest=game_manifest()
    anchor=runtime_error_text_targets(blob,manifest,version,name)
    shared=anchor['UNKNOWN_MUSIC_DEVICE_NAME']-3383
    layout,_,data_at=parse(blob);data_start=data_at+layout.code_pages*4096
    if start<0 or start+277>layout.code_size:raise ValueError('Music switch outside CODE')
    fields=[dict(symbol='MUSIC_ERROR_DISPATCH',target=1,width=4,delta=0,sites=[93])]
    expected={};absolute=[]
    for binding,offset,text in zip(fragment.bindings,MUSIC_ERROR_TEXT_OFFSETS,MUSIC_ERROR_TEXTS):
        target=shared+offset
        if (not 0<=target<=0xffff or target+len(text)>layout.data_size
                or blob[data_start+target:data_start+target+len(text)]!=text
                or edition.get('values',{}).get(binding.define)!=target
                or (binding.define in defines and defines[binding.define]!=target)):
            raise ValueError('Music error message differs from independently pinned DATA')
        defines[binding.define]=target;expected[binding.offset]=(2,target,2)
        fields.append(dict(symbol=binding.define,target=2,width=2,delta=None,sites=[binding.offset]))
        absolute.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,target_object=2,target_offset=target,record_width=2))
    for index,(site,delta) in enumerate(fragment.internal_targets):
        target=start+delta;expected[site]=(1,target,4)
        if index<19:fields.append(dict(symbol='TABLE_TARGET_'+str(index),target=1,width=4,delta=delta,sites=[site]))
        absolute.append(dict(offset=site,symbol='CODE_BASE',target_source='src/game/music_runtime_error_message.asm',target_object=1,target_offset=target,record_width=4,internal=True))
    if edition.get('fields',row['fields'])!=fields:raise ValueError('Music switch differs from complete LE field roles')
    entry=REPLACEMENTS['src/game/music_runtime_error_message.asm']
    if entry.get('entry_offset')!=76 or entry.get('data_ranges')!=[[0,76]]:raise ValueError('Music switch entry or constant attribution differs')
    if 'MUSIC_ERROR_DISPATCH' in defines and defines['MUSIC_ERROR_DISPATCH']!=start:raise ValueError('Wrong music dispatch base')
    defines['MUSIC_ERROR_DISPATCH']=start
    return expected,absolute,[]


ENVIRONMENT_LENGTH_CODE=bytes.fromhex('515789c7068cd88ec029c94931c0f2aef7d1490789c85f59c3')


def environment_lookup_targets(blob,manifest,version,name):
    """Anchor the DATA vector, complete string block and whole prefix comparator."""
    identity=TARGETS.get((version,name))
    if blob is None or identity is None or hashlib.sha256(blob).hexdigest()!=identity:
        raise ValueError('Environment lookup requires a pinned reference')
    layout,pages,data_at=parse(blob)
    images=[im for im in manifest['images'] if (im['version'],im['program'])==(version,name)]
    if manifest.get('format')!=1 or len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('Environment manifest identity differs')
    def locate(source,size):
        rows=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(rows)!=1:raise ValueError('Missing unique complete environment anchor')
        piece,assembly=rows[0]
        if piece['start']!=0 or piece['size']!=size or assembly['size']!=size:raise ValueError('Sliced environment anchor')
        return piece['offset']
    begin,size,sha=VOICE_INIT_DATA_ANCHORS[version,name]
    parent=locate('src/game/runtime_voice_music_fpu_data.asm',size)
    if layout.data_pages<1 or not 1<=layout.final_page_size<=4096:raise ValueError('Invalid environment DATA pages')
    stored=(layout.data_pages-1)*4096+layout.final_page_size;data_start=data_at+layout.code_pages*4096
    if (stored>layout.data_size or data_start+stored>len(blob) or begin<0 or size<36 or begin+size>stored
            or parent!=data_start+begin or hashlib.sha256(blob[parent:parent+size]).hexdigest()!=sha):
        raise ValueError('Complete environment DATA parent differs or exceeds stored DATA')
    vector=begin+32
    if vector%4 or vector>0xffff or blob[parent+32:parent+36]!=bytes(4):raise ValueError('Environment pointer slot differs')
    require_no_intersecting_fixups(pages,layout.code_pages*4096+vector,4)
    strings = string_block(blob, manifest, images[0], layout, pages, data_at)
    prefix=locate('src/game/compare_string_prefix_ignore_case.asm',66)
    if (not data_at <= prefix <= min(len(blob), data_at+layout.code_size)-66 or
            hashlib.sha256(blob[prefix:prefix+66]).hexdigest() !=
            "5f3bbe2e0c2e8db5222e53f7db332da55db22219292b9d531643c7103ec51fc8"):
        raise ValueError("Complete environment prefix comparator differs or exceeds CODE")
    require_no_intersecting_fixups(pages, prefix-data_at, 66)
    if blob[strings+124:strings+149]!=ENVIRONMENT_LENGTH_CODE:raise ValueError('Environment length entry differs')
    entry=REPLACEMENTS.get('src/game/compare_string_prefix_ignore_case.asm')
    if not entry or entry['symbol']!='lot7p_compare_string_prefix_ignore_case_' or entry['size']!=66 or entry.get('kind','code')!='code':
        raise ValueError('Environment comparator C contract differs')
    return {'ENVIRONMENT_VECTOR':vector,'STRING_LENGTH':strings-data_at+124,'COMPARE_STRING_PREFIX':prefix-data_at}


def audiolib_targets(fragment, unit, row, edition, start, defines, blob, pages, data_at, addresses, entries,
                     deltas=None):
    """Verify typed operands against independently located CODE and DATA owners."""
    _, bindings, digest, _ = unit
    if fragment.bindings != bindings or hashlib.sha256(fragment.data).hexdigest() != digest:
        raise ValueError("Wrong AudioLib operands or code")
    expected, fields, values, calls = {}, {}, {}, {}
    absolute, relative = [], []
    for binding in bindings:
        key, offset = binding.define, binding.offset
        record = dict(offset=offset, symbol=binding.symbol, target_source=binding.target_source)
        if binding.symbol_addend:
            record.update(symbol_addend=binding.symbol_addend,
                          symbol_offset=addresses[key][1] - binding.symbol_addend)
        if binding.kind == "rel32":
            target = entries[key]
            jump = key in ("ACKNOWLEDGE_AUDIO_INTERRUPT", "FUNCTION_2F1B0")
            opcode = b"\xe9" if jump else b"\xe8"
            if key == "CHANNEL_RETURN":
                opcode = {25: b"\x0f\x84", 33: b"\x0f\x8e", 475: b"\xe9"}[offset]
            direct_transfer(blob, pages, data_at, start + offset - len(opcode), opcode, target)
            calls[key] = target - start
            relative.append(dict(record, code_offset=target))
        else:
            obj, target, width = addresses[key]
            expected[offset] = (obj, target, width)
            delta = target - start if obj == 1 else None
            if deltas and key in deltas:
                delta = deltas[key]
            elif key == "FX_CONFIGURATION_VALUE":
                delta = 0x11ec  # Mix rate is a BSS displacement from MAP_VERSION.
            elif key == "AUDIO_SAMPLE_CACHE":
                delta = -1560
            elif key.startswith("CODE_") or obj == 2:
                delta = None
                values[key] = target
            field = dict(symbol=key, target=obj, width=width, delta=delta, sites=[])
            fields.setdefault(key, field)["sites"].append(offset)
            absolute.append(dict(record, target_object=obj, target_offset=target, record_width=width))

    layout_fields = list(fields.values())
    stem = row["source"]
    if stem in FX_DISPATCH_UNITS or stem in AUDIO_SERVICE_SWITCHES:
        # The independent layout lists operand fields in instruction order
        # followed by table entries. Keep the two FX message tables distinct.
        source = f"src/game/{stem}.asm"
        limit = AUDIO_SERVICE_SWITCHES[stem].entry_offset if stem in AUDIO_SERVICE_SWITCHES else 32
        tables = {"fx_error_message": ("FX_ERROR_TABLE", "FX_DEVICE_ERROR_TABLE"),
                  "detect_fx_device": ("FX_DETECTION_TABLE",)}
        labels = iter(tables.get(stem, (stem.upper() + "_TABLE",)))
        for site, delta in fragment.internal_targets:
            expected[site] = (1, start + delta, 4)
            absolute.append(dict(offset=site, symbol="CODE_BASE", target_source=source, internal=True,
                                 target_object=1, target_offset=start+delta, record_width=4))
            if stem == "audio_backend_query" and site >= limit:
                if site == 62:
                    layout_fields.insert(0, dict(symbol="CODE_268AC", target=1, width=4, delta=0, sites=[62, 81]))
                continue
            if site < limit:
                label = f"TABLE_TARGET_{site // 4}"
                index = len(layout_fields)
            else:
                label = next(labels, None)
                index = sum(limit <= f["sites"][0] < site for f in layout_fields)
            layout_fields.insert(index, dict(symbol=label, target=1, width=4, delta=delta, sites=[site]))

    selectors = {"PROLOGUE": int(edition["name"] == "LTART000.DAT")} if stem == "configure_music_callbacks_0" else {}
    if stem in ("audio_library_2b550", "audio_library_2da30", "audio_backend_query"):
        index = DOS_ORDER.index((edition["version"], edition["name"]))
        selectors = dict(PROLOGUE=index % 2, PATCHED=index // 2, LEADING_PADDING_BYTES=(0, 8, 12, 4)[index])
    if (edition.get("fields", row["fields"]) != layout_fields or edition["values"] != values
            or edition["calls"] != calls or defines != dict(calls, CODE_BASE=start, **selectors)):
        raise ValueError("AudioLib operands disagree with the original layout")
    defines.update({key: addresses[key][1] for key in fields})
    return expected, absolute, relative


# Offsets inside the original owners, independent of the compiler's
# external symbol order. The PAS volume restore is a bare RET in Lot7P.
AUDIO_SERVICE_ENTRIES = {
    "FUNCTION_2F4EC": ("command_line_option_value", 96, 0, "53515256575589c6"),
    "FUNCTION_3489D": ("ascii_to_integer", 81, 0, "5351528a10fec20f"),
    "FUNCTION_2F1B0": ("dma_error_message", 76, 16, "4083f803772d"),
    "FUNCTION_268E0": ("audio_backend_query", 168, 52, "4083f80c7767"),
    "FUNCTION_27BC4": ("audio_backend_query_27ba0", 3187, 36, "83c00283f808774b"),
    "FUNCTION_28834": ("audio_backend_query_28820", 1297, 20, "83c00283f804772f"),
    "FUNCTION_28D50": ("audio_backend_query_28d40", 1249, 16, "4083f803772d"),
    "FUNCTION_2924D": ("audio_backend_query_29221", 1396, 44, "83c00283f80a7751"),
    "FUNCTION_2BB60": ("audio_backend_dispatch_2b608", 2365, 1368, "5357833d"),
    "FUNCTION_24E4E": ("remove_task", 100, 0, "53515256578bf09c"),
    "FUNCTION_2CBD8": ("audio_library_2bf50", 4646, 3208, "5352e805fcffff"),
    "FUNCTION_27560": ("audio_backend_26954", 4608, 3084, "5352e80dfeffff"),
    "FUNCTION_28650": ("audio_backend_query_27ba0", 3187, 2736, "c38d4000"),
    "FUNCTION_2D9E8": ("audio_backend_query_2d180", 2213, 2152, "53515231d289d0"),
    "FUNCTION_2D094": ("audio_library_2bf50", 4646, 4420, "53515256b8"),
    "FUNCTION_2CC80": ("audio_library_2bf50", 4646, 3376, "5351525783ec18"),
    "FUNCTION_27374": ("audio_backend_26954", 4608, 2592, "53515283ec18"),
    "FUNCTION_274DC": ("audio_backend_26954", 4608, 2952, "52e892feffff"),
    "FUNCTION_2BB58": ("audio_backend_dispatch_2b608", 2365, 1360, "a3"),
    "CODE_2CD40": ("audio_library_2bf50", 4646, 3568, "5156575589c7"),
    "CODE_2CE34": ("audio_library_2bf50", 4646, 3812, "5589e5515657"),
    "CODE_2CF48": ("audio_library_2bf50", 4646, 4088, "51565789c689df"),
    "CODE_2D00C": ("audio_library_2bf50", 4646, 4284, "5389d383f809"),
    "CODE_2D028": ("audio_library_2bf50", 4646, 4312, "5183f8097f61"),
    "CODE_272C8": ("audio_backend_26954", 4608, 2420, "5351523dff000000"),
    "CODE_27224": ("audio_backend_26954", 4608, 2256, "5352a1"),
    "OPEN_HANDLE": ("open_handle", 31, 0, "5589e58d4510"),
    "SEEK_HANDLE": ("seek_handle", 50, 0, "5189d96689c3"),
    "READ_HANDLE": ("read_handle", 208, 0, "5156575589e5"),
    "CLOSE_HANDLE": ("close_handle", 51, 0, "535289c26689"),
}


def game_audio_targets(fragment, row, edition, start, version, name, defines, blob):
    """Anchor the DSP driver to setup, IRQ and original runtime entries."""
    from build_c import game_audio_entry

    key = version, name
    stem = row["source"]
    unit = GAME_AUDIO[stem]
    if (type(fragment) is not Mixed32Fragment or len(fragment) != unit[3]
            or REPLACEMENTS[f"src/game/{stem}.asm"] != game_audio_entry(stem)):
        raise ValueError("Wrong game audio object or entry")
    manifest, image = pinned_image(blob, key)
    layout, pages, data_at = parse(blob)
    page = layout.code_pages * 4096
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    anchor = MAP_LOAD_LAYOUT[key][6]
    addresses, deltas, entries = {}, {}, {}

    def placed(owner, size):
        return complete_placement(image, manifest, f"src/game/{owner}.asm", size) - data_at

    def state(label, delta, length, operand, opcode):
        target = anchor + delta
        if not stored <= target <= layout.data_size - length or target % min(length, 4):
            raise ValueError("Audio field outside aligned BSS")
        data_reference(blob, pages, data_at, operand, bytes.fromhex(opcode), target, 4)
        addresses[label] = (2, target, 4)
        deltas[label] = delta

    setup = placed("initialize_audio", 478)
    irq = placed("audio_interrupt", 165)
    if placed(stem, unit[3]) != start:
        raise ValueError("Displaced game audio routine")

    if stem in (*DMA_PAIR, "audio_interrupt"):
        begin = placed("begin_audio_dma", 78)
        program = placed("program_audio_dma", 203)
        if begin + 78 != program or program + 203 != irq:
            raise ValueError("Missing DMA fall-through or IRQ boundary")
        for caller, target in ((setup + 440, begin), (irq + 113, begin), (irq + 84, program)):
            direct_transfer(blob, pages, data_at, caller, b"\xe8", target)
        state("DSP_BASE_PORT", 4276, 2, setup + 140, "668915")
        if stem in DMA_PAIR:
            state("AUDIO_DMA_CURSOR", -1588, 4, irq + 16, "a1")
            state("AUDIO_DMA_END", -1572, 4, irq + 40, "3b05")
            data_reference(blob, pages, data_at, irq + 148, b"\x66\xa1", anchor + 4276, 4)
        else:
            state("AUDIO_DMA_CURSOR", -1588, 4, begin + 1, "a3")
            state("AUDIO_DMA_END", -1572, 4, begin + 14, "8915")
            state("AUDIO_CURRENT_BUFFER", -1584, 4, setup + 388, "a3")
            state("AUDIO_BUFFER_XOR", -1580, 4, setup + 411, "a3")
            check_handler_address(blob, pages, data_at, setup + 332, b"\x8c\xc9\xbb", irq)
            selector = interrupt_getds(blob, pages, data_at, layout, image, manifest,
                                       fragment.bindings[0], "LOAD_DATA_SELECTOR")
            ack = placed("acknowledge_audio_interrupt", 16)
            if (ack != placed("communications_interrupts", 604) + 588
                    or not blob.startswith(bytes.fromhex("ba2000000089d0ee0fa90fa1071f61cf"), data_at + ack)):
                raise ValueError("Wrong shared audio PIC acknowledgement")
            require_no_intersecting_fixups(pages, ack, 16)
            entries.update(LOAD_DATA_SELECTOR=selector, PROGRAM_AUDIO_DMA=program, BEGIN_AUDIO_DMA=begin,
                           MIX_AUDIO_SAMPLES=placed("mix_audio_samples", 147),
                           READ_PORT_BYTE=placed("read_port_byte", 8), ACKNOWLEDGE_AUDIO_INTERRUPT=ack)
    elif stem in ("shutdown_audio", "initialize_audio"):
        stop = placed("shutdown_audio", 128)
        if stop != setup + 478 or setup != placed("setup_effect_palette", 308) + 308:
            raise ValueError("Wrong DSP setup or shutdown boundary")
        if name == "LAART000.DAT":
            length, offset = (53068, 44656) if version == "retail-1.00" else (52849, 44414)
            direct_transfer(blob, pages, data_at, placed("campaign_game_logic", length) + offset, b"\xe8", stop)
        # Verify each component against the other side of install/restore.
        if stem == "shutdown_audio":
            state("AUDIO_DEVICE", 4239, 1, setup + 6, "803d")
            state("DSP_BASE_PORT", 4276, 2, setup + 140, "668915")
            state("AUDIO_DOS_SELECTOR", 4274, 2, setup + 47, "668915")
            state("SAVED_PIC_MASK", 4270, 2, setup + 278, "66a3")
            state("SAVED_AUDIO_VECTOR_SELECTOR", 76, 2, setup + 310, "668915")
            state("SAVED_AUDIO_VECTOR_OFFSET", 72, 4, setup + 315, "a3")
        else:
            state("AUDIO_DEVICE", 4239, 1, stop + 5, "803d")
            state("DSP_BASE_PORT", 4276, 2, stop + 22, "668b15")
            state("AUDIO_DOS_SELECTOR", 4274, 2, stop + 58, "668b15")
            state("SAVED_PIC_MASK", 4270, 2, stop + 76, "668b1d")
            state("SAVED_AUDIO_VECTOR_SELECTOR", 76, 2, stop + 99, "668b0d")
            state("SAVED_AUDIO_VECTOR_OFFSET", 72, 4, stop + 105, "8b1d")
            state("AUDIO_DMA_BASE", -1592, 4, setup + 383, "a1")
            state("AUDIO_CURRENT_BUFFER", -1584, 4, irq + 104, "a1")
            state("AUDIO_BUFFER_XOR", -1580, 4, irq + 119, "a1")
            check_handler_address(blob, pages, data_at, setup + 332, b"\x8c\xc9\xbb", irq)
            addresses["AUDIO_INTERRUPT_ENTRY"] = (1, irq, 4)
            entries.update(ALLOCATE_MEMORY=placed("allocate_memory", 107),
                           GET_INTERRUPT_VECTOR=placed("get_interrupt_vector", 55),
                           BEGIN_AUDIO_DMA=placed("begin_audio_dma", 78),
                           MIX_AUDIO_SAMPLES=placed("mix_audio_samples", 147))
        segment = placed("engine_data", 976) - page + 406
        if (not 0 <= segment <= min(stored, 65536) - 2 or segment % 2
                or not blob.startswith(b"\xff\xff", data_at + page + segment)):
            raise ValueError("Wrong initial DOS buffer segment")
        require_no_intersecting_fixups(pages, page + segment, 2)
        data_reference(blob, pages, data_at, setup + 20, b"\x66\x83\x3d", segment, 2)
        data_reference(blob, pages, data_at, setup + 53, b"\x66\xa3", segment, 2)
        addresses["AUDIO_DOS_SEGMENT"] = (2, segment, 2)
        runtime = placed("runtime_entry", 690)
        vector = runtime_vector_service_target(blob, version, name)
        if (vector != runtime + 643 or not blob.startswith(b"\xfa\xc3", data_at + runtime + 641)
                or not blob.startswith(b"\xfb\xc3", data_at + runtime + 688)):
            raise ValueError("Incorrect interrupt services")
        for site in (runtime + 641, runtime + 688):
            require_no_intersecting_fixups(pages, site, 2)
        entries.update(DISABLE_INTERRUPTS=runtime + 641, SET_INTERRUPT_VECTOR=vector,
                       ENABLE_INTERRUPTS=runtime + 688)
    elif stem == "start_sample_channel":
        loader = placed("load_sample_file", 73)
        mixer = placed("mix_audio_samples", 147)
        packet = placed("receive_game_packet", 1032)
        if start != placed("shutdown_audio", 128) + 128 or start + 479 != loader:
            raise ValueError("Wrong sample channel boundaries")
        for offset in (224, 671):
            direct_transfer(blob, pages, data_at, packet + offset, b"\xe8", start)

        # Two conditional branches and the trailing jump share a 20-byte
        # frame cleanup in the renderer. Check the exact pop sequence.
        cleanup = placed("sample_channel_return", 8)
        if cleanup != placed("draw_flat_planes", 2148) + 1061:
            raise ValueError("Displaced shared channel return")
        strlen = placed("string_tail", 103) + 23
        for pos, raw in ((cleanup, "83c4145d5f5e59c3"), (strlen, "515789c7068cd88ec029c94931c0f2ae")):
            signature = bytes.fromhex(raw)
            if not blob.startswith(signature, data_at + pos):
                raise ValueError("Wrong channel return or string length routine")
            require_no_intersecting_fixups(pages, pos, len(signature))
        entries.update(CHANNEL_RETURN=cleanup, STRING_LENGTH=strlen, LOAD_SAMPLE_FILE=loader)
        state("AUDIO_DEVICE", 4239, 1, setup + 6, "803d")
        state("AUDIO_SAMPLE_CACHE", -1560, 4, loader + 40, "8b15")
        state("CHANNEL_POSITIONS", -882068, 16, mixer + 35, "8bb0")
        state("CHANNEL_ENDS", -887220, 16, mixer + 50, "8bb0")
        state("CHANNEL_VOLUME_TABLES", -887188, 4096, mixer + 80, "038c9e")
        state("CHANNEL_STEPS", -887204, 16, mixer + 86, "8b98")

        # Only this routine uses the four 13-byte names and four lengths.
        # Pin both arrays to MAP_VERSION and verify the indexed stores.
        state("CHANNEL_NAMES", -1548, 4 * 13, start + 315, "889c02")
        state("CHANNEL_LENGTHS", -881028, 4 * 4, start + 290, "890495")
    elif stem == "mix_audio_samples":
        if start != irq + 165:
            raise ValueError("Wrong audio IRQ/mixer boundary")
        for caller in (setup + 425, setup + 466, irq + 139):
            direct_transfer(blob, pages, data_at, caller, b"\xe8", start)
    else:
        raise ValueError("Unsupported game audio entry")

    if stem in ("initialize_audio", "mix_audio_samples"):
        channels = placed("start_sample_channel", 479)
        state("AUDIO_SAMPLE_CACHE", -1560, 4, placed("load_sample_file", 73) + 40, "8b15")
        state("CHANNEL_POSITIONS", -882068, 16, channels + 61, "833c95")
        state("CHANNEL_STEPS", -887204, 16, channels + 435, "891485")
        state("CHANNEL_ENDS", -887220, 16, channels + 457, "891485")
        if stem == "mix_audio_samples":
            state("CHANNEL_VOLUME_TABLES", -887188, 4096, channels + 370, "8998")

    return audiolib_targets(fragment, unit, row, edition, start, defines, blob, pages, data_at,
                            addresses, entries, deltas)


# Offsets from shared_data. Preserve the original spellings and padding.
BLASTER_MESSAGES = (
    ("STATE_8D0", 704, b"Sound Blaster ok.\0"),
    ("STATE_8E4", 724, b"BLASTER evironment variable not set.\0"),
    ("STATE_90C", 764, b"Missing Sound Blaster address in BLASTER evironment variable.\0"),
    ("STATE_94C", 828, b"Missing Sound Blaster interrupt in BLASTER evironment variable.\0"),
    ("STATE_98C", 892, b"Missing Sound Blaster DMA channel in BLASTER evironment variable.\0"),
    ("STATE_9D0", 960, b"Sound Blaster card type not set.\0"),
    ("STATE_9F4", 996, b"Invalid parameter in BLASTER evironment variable.\0"),
    ("STATE_A28", 1048, b"Sound Blaster card not ready.\0"),
    ("STATE_A48", 1080, b"No sound playing.\0"),
    ("STATE_A5C", 1100, b"Invalid Sound Blaster Irq.\0"),
    ("STATE_A78", 1128, b"Mixer not available on selected Sound Blaster card.\0"),
    ("STATE_AAC", 1180, b"Unknown Sound Blaster error code.\0"),
)


def audio_service_targets(fragment, row, edition, start, version, name, defines, blob):
    from build_c import audio_service_entry

    stem = row["source"]
    key = version, name
    unit = AUDIO_SERVICES[stem]
    source = f"src/game/{stem}.asm"
    if (type(fragment) is not AUDIO_SERVICE_FRAGMENTS.get(stem, Mixed32Fragment)
            or len(fragment) != unit[3] or REPLACEMENTS[source] != audio_service_entry(stem)):
        raise ValueError("Wrong audio service object or entry")
    manifest, image = pinned_image(blob, key)
    layout, pages, data_at = parse(blob)

    def placed(owner, size):
        return complete_placement(image, manifest, f"src/game/{owner}.asm", size) - data_at

    if placed(stem, unit[3]) != start:
        raise ValueError("Displaced audio service")
    page = layout.code_pages * 4096
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    entries, addresses = {}, {}
    for binding in fragment.bindings:
        label = binding.define
        if label not in AUDIO_SERVICE_ENTRIES:
            continue
        owner, size, offset, signature = AUDIO_SERVICE_ENTRIES[label]
        target = placed(owner, size) + offset
        if (binding.target_source != f"src/game/{owner}.asm" or not 0 <= target < layout.code_size
                or not blob.startswith(bytes.fromhex(signature), data_at + target)):
            raise ValueError("Wrong audio driver, callback or handle entry")
        if binding.kind == "rel32":
            entries[label] = target
        else:
            addresses[label] = (1, target, 4)

    if stem == "audio_library_2da30":
        # Validate the caller's probe and all seven MIDI callback slots.
        config = placed("configure_music_callbacks_1", 160)
        direct_transfer(blob, pages, data_at, config + 5, b"\xe8", start + 184)
        for index, (_, delta) in enumerate(fragment.callbacks):
            site = config + 36 + 7 * index
            opcode = b"\xc7\x02" if not index else bytes((0xc7, 0x42, index * 4))
            if (blob[data_at+site-len(opcode):data_at+site] != opcode
                    or blob[data_at+site:data_at+site+4] != (start+delta).to_bytes(4, "little")):
                raise ValueError("Wrong MPU callback initializer")
            require_canonical_page_fixups(pages, site, 4, {0: (1, start + delta, 4)})
        state = placed("sound_driver_data", 2044) - page + 1976
        option = placed("shared_data", 4008) - page + 2404
        for offset, value in ((state, b"\x30\x03\0\0\xf4\x01\0\0"), (option, b"MPUDELAY\0")):
            if (not 0 <= offset <= min(stored, layout.data_size, 0x10000) - len(value)
                    or not blob.startswith(value, data_at + page + offset)):
                raise ValueError("Wrong MPU port, timeout or option")
            require_no_intersecting_fixups(pages, page + offset, len(value))
        addresses.update(STATE_2728=(2, state, 2), STATE_272C=(2, state + 4, 2), STATE_F74=(2, option, 2))
    elif stem == "audio_library_2b550":
        backend = placed("audio_backend_dispatch_2b608", 2365)
        if start + 184 != backend or placed("midi_channel_payload_lengths", 64) + 64 != start:
            raise ValueError("Wrong MIDI reader boundaries")
        # Track head and active count in the dispatcher's BSS. The update
        # prologue has four more trailing bytes after this block.
        tracks = layout.data_size - (32372 if key == DOS_ORDER[3] else 32368)
        if tracks % 4 or not stored <= tracks <= layout.data_size - 76:
            raise ValueError("Wrong MIDI track storage")
        data_reference(blob, pages, data_at, backend + 55, b"\x8b\x0d", tracks, 4)
        data_reference(blob, pages, data_at, backend + 147, b"\xa1", tracks + 72, 4)
        data_reference(blob, pages, data_at, backend + 156, b"\xa3", tracks + 72, 4)
        addresses.update(STATE_EF1D0=(2, tracks, 4), STATE_EF218=(2, tracks + 72, 4))
        direct_transfer(blob, pages, data_at, start + 153, b"\xe8", start + 40)
        for call in (237, 340, 397, 454, 513, 546, 588, 630, 681, 739, 1942, 2277, 2334):
            direct_transfer(blob, pages, data_at, backend + call, b"\xe8", start + 40)
    elif stem == "load_sample_file":
        caller = placed("start_sample_channel", 479)
        direct_transfer(blob, pages, data_at, caller + 278, b"\xe8", start)
        cache = MAP_LOAD_LAYOUT[key][6] - 1560
        if cache % 4 or not stored <= cache <= layout.data_size - 4:
            raise ValueError("Sample cache slot outside BSS")
        for site, opcode in ((placed("initialize_audio", 478) + 99, b"\xa3"), (caller + 216, b"\xa1"),
                             (placed("mix_audio_samples", 147) + 58, b"\x8b\x1d")):
            data_reference(blob, pages, data_at, site, opcode, cache, 4)
        addresses["AUDIO_SAMPLE_CACHE"] = (2, cache, 4)
    else:
        state = placed("runtime_initialized_state", 864) - page + 44
        if (state % 4 or not 0 <= state <= min(stored, layout.data_size, 0x10000) - 20
                or not blob.startswith(struct.pack("<5i", -1, 0, -1, 0, 0), data_at + page + state)):
            raise ValueError("Wrong FX and music state")
        require_no_intersecting_fixups(pages, page + state, 20)
        for i, label in enumerate(("FX_DEVICE", "FX_ERROR", "MUSIC_DEVICE", "MUSIC_ERROR", "MUSIC_ALLOCATION")):
            addresses[label] = (2, state + 4*i, 2)

    if stem == "audio_backend_query":
        direct_transfer(blob, pages, data_at, placed("fx_error_message", 236) + 125, b"\xe8", start + 52)
        # The driver starts immediately after the switch routine and writes
        # the error slot read by case -1. Neither the strings nor the slot
        # contain a loader fixup of their own.
        driver = placed("audio_backend_26954", 4608)
        error = placed("runtime_initialized_state", 864) - page + 720
        if (driver != start + 168 or not 0 <= error <= min(stored, layout.data_size, 0x10000) - 4
                or not blob.startswith(bytes(4), data_at + page + error)):
            raise ValueError("Wrong Sound Blaster driver or error state")
        require_no_intersecting_fixups(pages, page + error, 4)
        data_reference(blob, pages, data_at, driver + 276, b"\x89\x35", error, 2)
        addresses["STATE_1EE0"] = (2, error, 2)
        shared = placed("shared_data", 4008) - page
        for label, offset, text in BLASTER_MESSAGES:
            at = shared + offset
            if (not 0 <= at <= min(stored, layout.data_size, 0x10000) - len(text)
                    or not blob.startswith(text, data_at + page + at)):
                raise ValueError("Wrong Sound Blaster message")
            require_no_intersecting_fixups(pages, page + at, len(text))
            addresses[label] = (2, at, 2)
    elif stem in AUDIO_SERVICE_SWITCHES:
        size = (2210, 2439, 2054, 2262)[DOS_ORDER.index(key)]
        caller = placed("early_video_interface", size) + (size == 2054)
        if stem == "fx_error_message":
            for site in (caller + 1364, caller + 1438, start + 82):
                direct_transfer(blob, pages, data_at, site, b"\xe8", start + 56)
            shared = placed("shared_data", 4008) - page
            for label, offset, text in (("FX_OK_MESSAGE", 444, b"Fx ok.\0"),
                                        ("ULTRASOUND_ERROR_MESSAGE", 452, b"UltraSound error.\0"),
                                        ("INVALID_DEVICE_MESSAGE", 472, b"Invalid Sound Fx device.\0"),
                                        ("INVALID_VOC_MESSAGE", 500, b"Invalid VOC file.\0"),
                                        ("UNKNOWN_FX_ERROR_MESSAGE", 520, b"Unknown Fx error code.\0")):
                at = shared + offset
                if (not 0 <= at <= min(stored, layout.data_size, 0x10000) - len(text)
                        or not blob.startswith(text, data_at + page + at)):
                    raise ValueError("Wrong FX error message")
                require_no_intersecting_fixups(pages, page + at, len(text))
                addresses[label] = (2, at, 2)
        else:
            direct_transfer(blob, pages, data_at, caller + 1274, b"\xe8", start + 24)
            cancel = placed("cancel_music_fade", 30)
            task = addresses["MUSIC_ALLOCATION"][1]
            data_reference(blob, pages, data_at, cancel + 4, b"\x8b\x15", task, 2)
            data_reference(blob, pages, data_at, cancel + 23, b"\x89\x1d", task, 2)
            direct_transfer(blob, pages, data_at, cancel + 16, b"\xe8", entries["FUNCTION_24E4E"])
    if stem == "configure_music_callbacks_0":
        direct_transfer(blob, pages, data_at, placed("select_music_device", 108) + 58, b"\xe8", start)
        # The AdLib detector first looks up the edition's NOAL variable.
        noal = placed("shared_data", 4008) - page + 2096
        if not blob.startswith(b"NOAL\0", data_at + page + noal):
            raise ValueError("Wrong FM probe variable")
        data_reference(blob, pages, data_at, entries["FUNCTION_2D094"] + 5, b"\xb8", noal, 2)
        install = entries["FUNCTION_2BB58"]
        record = placed("sound_driver_data", 2044) - page + 144
        data_reference(blob, pages, data_at, install + 1, b"\xa3", record, 2)
        if not blob.startswith(b"\x31\xc0\xc3", data_at + install + 5):
            raise ValueError("Wrong MIDI callback installer return")

    expected, absolute, relative = audiolib_targets(fragment, unit, row, edition, start, defines,
                                                   blob, pages, data_at, addresses, entries)
    if stem == "audio_library_2da30":
        local = dict(((fragment.public, 0), *fragment.exports))
        for fix in fragment.transfers:
            target = start + local[fix.symbol]
            op = b"\xe9" if fix.offset == 265 else b"\xe8"
            direct_transfer(blob, pages, data_at, start + fix.offset - 1, op, target)
            relative.append(dict(offset=fix.offset, symbol=fix.symbol, target_source=source, code_offset=target))
        relative.sort(key=lambda field: field["offset"])
        # Five short tail jumps and the pitch bend fall-through have no OMF fixups.
        for pos in (288, 308, 328, 341, 353):
            if blob[data_at+start+pos:data_at+start+pos+2] != bytes((0xeb, 372 - pos - 2)):
                raise ValueError("Wrong short MPU transfer")
            require_no_intersecting_fixups(pages, start + pos, 2)
        if not blob.startswith(b"\x89\xd8\x53\x51\x52", data_at + start + 370):
            raise ValueError("Wrong MPU sender fall-through")
        require_no_intersecting_fixups(pages, start + 370, 5)
    if stem == "audio_library_2b550":
        relative.append(dict(offset=154, symbol="lot7p_midi_read_delta_", target_source=source,
                             code_offset=start + 40))
    if stem == "fx_error_message":
        relative.insert(0, dict(offset=83, symbol=unit[0], target_source=source, code_offset=start + 56))
    return expected, absolute, relative


# Entry offsets within independently placed driver modules. Four callback
# setters consist of a direct store and RET. The other drivers have distinct
# prologues and the two VOC calls also discard stacked arguments.
FX_DRIVER_ENTRIES = {
    "FUNCTION_275D8": ("26954", 4608, 3204, bytes.fromhex("535152565755")),
    "FUNCTION_277D0": ("26954", 4608, 3708, bytes.fromhex("5351833d")),
    "FUNCTION_278D4": ("26954", 4608, 3968, bytes.fromhex("535152565783")),
    "FUNCTION_27860": ("26954", 4608, 3852, bytes.fromhex("535189c389d1")),
    "FUNCTION_28654": ("query_27ba0", 3187, 2740, bytes.fromhex("535152833d")),
    "FUNCTION_28468": ("query_27ba0", 3187, 2248, bytes.fromhex("5389c3833d")),
    "FUNCTION_28F6C": ("query_28d40", 1249, 556, bytes.fromhex("53515289c383")),
    "FUNCTION_2A50A": ("dispatch_29ebd", 3683, 1613, bytes.fromhex("56575583ec0c")),
    "FUNCTION_2B14C": ("dispatch_2ad20", 1198, 1068, bytes.fromhex("515256578b15")),
    "FUNCTION_28C60": ("query_28820", 1297, 1088, bytes.fromhex("53515257558b")),
    "FUNCTION_2B448": ("query_2b1d0", 832, 632, bytes.fromhex("535152565755")),
    "FUNCTION_2A218": ("dispatch_29ebd", 3683, 859, bytes.fromhex("56575589c683")),
    "FUNCTION_2A504": ("dispatch_29ebd", 3683, 1607, b"\xa3"),
    "FUNCTION_2B144": ("dispatch_2ad20", 1198, 1060, b"\xa3"),
    "FUNCTION_28C58": ("query_28820", 1297, 1080, b"\xa3"),
    "FUNCTION_2B440": ("query_2b1d0", 832, 624, b"\xa3"),
    "FUNCTION_29B20": ("dispatch_29795", 1344, 907, bytes.fromhex("535156575583")),
    "FUNCTION_2AAC8": ("dispatch_29ebd", 3683, 3083, bytes.fromhex("53575589d3e8")),
    "FUNCTION_2A090": ("dispatch_29ebd", 3683, 467, bytes.fromhex("5589e5565783")),
    "FUNCTION_2AED4": ("dispatch_2ad20", 1198, 436, bytes.fromhex("56575583ec08")),
    "FUNCTION_28A9C": ("query_28820", 1297, 636, bytes.fromhex("56575589c689")),
    "FUNCTION_2B398": ("query_2b1d0", 832, 456, bytes.fromhex("5156575589c1")),
}


def fx_dispatch_targets(fragment, row, edition, start, version, name, defines, blob):
    from build_c import fx_dispatch_entry
    from omf_leaf import FX_DISPATCH_TYPES, FX_DISPATCH_UNITS

    stem = row["source"]
    key = version, name
    unit = FX_DISPATCH_UNITS[stem]
    source = f"src/game/{stem}.asm"
    if (type(fragment) is not FX_DISPATCH_TYPES[stem] or len(fragment) != unit[3]
            or REPLACEMENTS[source] != fx_dispatch_entry(stem)):
        raise ValueError("Wrong FX dispatcher, public or jump table")
    manifest, image = pinned_image(blob, key)
    layout, pages, data_at = parse(blob)

    def placed(owner, size):
        return complete_placement(image, manifest, f"src/game/{owner}.asm", size) - data_at

    if placed(stem, len(fragment)) != start:
        raise ValueError("Displaced FX dispatcher")
    # The hardware initializer, selector and dispatchers occupy consecutive
    # contributions. Pitch and non-spatial VOC have no direct caller here.
    cursor = placed("fx_error_message", 236) + 236
    for owner, size in (("detect_fx_device", 460), ("fx_operation_00", 256), ("fx_operation_01", 136),
                        ("fx_operation_02", 116), ("fx_operation_03", 100), ("fx_operation_04", 80),
                        ("fx_operation_05", 140), ("fx_operation_06", 132), ("fx_operation_07", 248),
                        ("fx_operation_08", 280), ("fx_operation_09", 156)):
        if placed(owner, size) != cursor:
            raise ValueError("Wrong FX driver manager boundaries")
        cursor += size
    callers = {"fx_operation_02": 1047, "fx_operation_08": 1325,
               "detect_fx_device": 1355, "fx_operation_00": 1429}
    if stem in callers:
        size = (2210, 2439, 2054, 2262)[DOS_ORDER.index(key)]
        caller = placed("early_video_interface", size)
        call = caller + callers[stem] + (size == 2054)
        if stem == "fx_operation_02":
            # The interface installs its own callback at driver startup.
            at = data_at + call
            if blob[at-5:at] != b"\xb8" + struct.pack("<I", caller + 939):
                raise ValueError("Wrong FX startup callback")
            require_canonical_page_fixups(pages, call - 4, 4, {0: (1, caller + 939, 2)})
        direct_transfer(blob, pages, data_at, call, b"\xe8", start + 32)

    page = layout.code_pages * 4096
    state = placed("runtime_initialized_state", 864) - page
    device = state + 44
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    if (device % 4 or not 0 <= device <= min(stored, layout.data_size, 0x10000) - 8
            or blob[data_at+page+device:data_at+page+device+8] != struct.pack("<ii", -1, 0)):
        raise ValueError("Wrong FX device or error slot")
    require_no_intersecting_fixups(pages, page + device, 8)
    addresses = {"FX_DEVICE": (2, device, 2), "FX_ERROR": (2, device + 4, 2)}
    if stem == "fx_operation_00":
        rate = MAP_LOAD_LAYOUT[key][6] + 0x11ec
        if rate % 4 or not stored <= rate <= layout.data_size - 4:
            raise ValueError("FX mix rate outside aligned BSS")
        data_reference(blob, pages, data_at, start + 51, b"\x89\x0d", rate, 4)
        data_reference(blob, pages, data_at, start + 94, b"\x8b\x15", rate, 4)
        addresses["FX_CONFIGURATION_VALUE"] = (2, rate, 4)

    cleanup = {"FUNCTION_277D0": (0x8d, 24), "FUNCTION_2A090": (0x185, 12),
               "FUNCTION_2A218": (0x97, 8), "FUNCTION_2AED4": (0x136, 8)}
    entries = {}
    for binding in unit[1]:
        if binding.kind != "rel32":
            continue
        function = binding.define
        owner, size, offset, prologue = FX_DRIVER_ENTRIES[function]
        target = placed("audio_backend_" + owner, size) + offset
        first = data_at + target
        if (binding.target_source != f"src/game/audio_backend_{owner}.asm"
                or blob[first:first+len(prologue)] != prologue):
            raise ValueError("Wrong FX driver entry")
        if stem == "fx_operation_02":
            driver = placed("sound_driver_data", 2044) - page
            slot = {"FUNCTION_2A504": driver + 64, "FUNCTION_2B144": driver + 88,
                    "FUNCTION_28C58": state + 792, "FUNCTION_2B440": driver + 100}[function]
            data_reference(blob, pages, data_at, target + 1, b"\xa3", slot, 2)
            if blob[first+5] != 0xc3 or blob[data_at+page+slot:data_at+page+slot+4] != bytes(4):
                raise ValueError("Incorrect FX callback store or initial pointer")
            require_no_intersecting_fixups(pages, page + slot, 4)
        if function in cleanup:
            ret, count = cleanup[function]
            if blob[first+ret:first+ret+3] != b"\xc2" + struct.pack("<H", count):
                raise ValueError("Wrong FX driver argument cleanup")
            require_no_intersecting_fixups(pages, target + ret, 3)
        entries[function] = target

    expected, absolute, relative = audiolib_targets(fragment, unit, row, edition, start, defines,
                                                    blob, pages, data_at, addresses, entries)
    for target, binding in zip(relative, (b for b in unit[1] if b.kind == "rel32")):
        target["interior_offset"] = FX_DRIVER_ENTRIES[binding.define][2]
    return expected, absolute, relative


def dma_port_targets(fragment, row, edition, start, version, name, defines, blob):
    """The port table lives in CODE. Only the status slot belongs to DATA."""
    from omf_leaf import DMA_PORT_UNITS

    manifest, image = pinned_image(blob, (version, name))
    _, pages, data_at = parse(blob)
    anchors = dma_validator_targets(blob, manifest, version, name)
    validator = complete_placement(image, manifest, "src/game/dma_validate_channel.asm", 56) - data_at
    cursor = validator + 56
    for stem, (_, _, _, size) in DMA_PORT_UNITS.items():
        if complete_placement(image, manifest, f"src/game/{stem}.asm", size) != data_at + cursor:
            raise ValueError("Wrong DMA module order")
        if stem == row["source"] and start != cursor:
            raise ValueError("Wrong DMA port entry")
        cursor += size

    addresses = {"DMA_CHANNELS": (1, anchors["DMA_CHANNELS"], 4), "DMA_ERROR": (2, anchors["DMA_ERROR"], 2)}
    return audiolib_targets(fragment, DMA_PORT_UNITS[row["source"]], row, edition, start, defines,
                            blob, pages, data_at, addresses, {"DMA_VALIDATE_CHANNEL": validator})


def pitch_targets(fragment, row, edition, start, version, name, defines, blob):
    """Cross-check the initializer against its reader and the actual CONST storage."""
    from omf_leaf import PITCH_CONSTANTS, PITCH_STATE, PITCH_UNITS

    manifest, image = pinned_image(blob, (version, name))
    layout, pages, data_at = parse(blob)
    data = data_at + layout.code_pages * 4096

    def placed(source, size):
        return complete_placement(image, manifest, source, size)

    stem = row["source"]
    initializer = placed("src/game/build_pitch_table.asm", 128) - data_at
    reader = placed("src/game/pitch_scale.asm", 167) - data_at
    if reader != initializer + 128 or start != (initializer if stem == "build_pitch_table" else reader):
        raise ValueError("Wrong pitch initializer or lookup boundary")

    constants = placed("src/game/shared_data.asm", 4008) + 2516
    ready = placed(PITCH_STATE, 2372) + 124
    if blob[constants:constants+24] != PITCH_CONSTANTS or blob[ready:ready+4] != bytes(4):
        raise ValueError("Wrong pitch constant order or initial state")
    require_no_intersecting_fixups(pages, constants - data_at, 24)
    require_no_intersecting_fixups(pages, ready - data_at, 4)

    # The zero-cent fast path and the indexed load must address the same
    # uninitialized 12 x 25 dword array, independent of trailing BSS padding.
    table = int.from_bytes(blob[data_at+reader+26:data_at+reader+30], "little")
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    if table % 4 or not stored <= table <= layout.data_size - 12 * 25 * 4:
        raise ValueError("Pitch table outside aligned BSS")
    data_reference(blob, pages, data_at, reader + 9, b"\x83\x3d", ready - data, 2)
    direct_transfer(blob, pages, data_at, reader + 16, b"\xe8", initializer)
    data_reference(blob, pages, data_at, reader + 26, b"\xa1", table, 4)
    data_reference(blob, pages, data_at, reader + 125, b"\x8b\xb4\x86", table, 4)

    addresses = {"PITCH_TABLE_READY": (2, ready - data, 2), "PITCH_TABLE": (2, table, 4),
                 "PITCH_EXPONENT_SCALE": (2, constants - data, 2),
                 "PITCH_EXPONENT_BASE": (2, constants - data + 8, 2),
                 "PITCH_FIXED_POINT_SCALE": (2, constants - data + 16, 2)}
    entries = {"BUILD_PITCH_TABLE": initializer,
               "FLOATING_POWER": placed("src/game/floating_power.asm", 293) - data_at,
               "TRUNCATE_FLOATING_INTEGER": placed("src/game/truncate_floating_integer.asm", 31) - data_at}
    return audiolib_targets(fragment, PITCH_UNITS[stem], row, edition, start, defines,
                            blob, pages, data_at, addresses, entries)


def mixed_leaf_targets(fragment, row, edition, mapping, start, version, name, defines, blob=None):
    """Resolve mixed absolute and self-relative references against each image."""
    if row.get("source") in GAME_AUDIO:
        return game_audio_targets(fragment, row, edition, start, version, name, defines, blob)
    if row.get("source") in AUDIO_SERVICES:
        return audio_service_targets(fragment, row, edition, start, version, name, defines, blob)
    if row.get("source") in FX_DISPATCH_UNITS:
        return fx_dispatch_targets(fragment, row, edition, start, version, name, defines, blob)
    if row.get("source") in ("dma_program_transfer", "dma_current_address", "dma_remaining_count"):
        return dma_port_targets(fragment, row, edition, start, version, name, defines, blob)
    if row.get("source") in ("build_pitch_table", "pitch_scale"):
        return pitch_targets(fragment, row, edition, start, version, name, defines, blob)
    if row.get('source') in ('voice_support_35c70','voice_support_35c94'):
        return voice_config_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='find_environment_value':
        from omf_leaf import ENVIRONMENT_BINDINGS,ENVIRONMENT_TEMPLATE
        if fragment.bindings!=ENVIRONMENT_BINDINGS or fragment.data!=ENVIRONMENT_TEMPLATE:
            raise ValueError('Wrong complete environment fragment')
        manifest=game_manifest()
        targets=environment_lookup_targets(blob,manifest,version,name)
        if edition.get('fields',row['fields'])!=[dict(symbol='ENVIRONMENT_VECTOR',target=2,width=2,delta=None,sites=[11])]:
            raise ValueError('Environment pointer LE role differs')
        expected={};absolute=[];relative=[]
        for binding in fragment.bindings:
            target=targets[binding.define]
            if binding.kind=='abs32':
                if edition.get('values',{}).get(binding.define)!=target or (binding.define in defines and defines[binding.define]!=target):
                    raise ValueError('Environment pointer differs from independent DATA anchor')
                defines[binding.define]=target;expected[binding.offset]=(2,target,2)
                absolute.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,target_object=2,target_offset=target,record_width=2))
            else:
                if edition.get('calls',{}).get(binding.define)!=target-start or defines.get(binding.define)!=target-start:
                    raise ValueError('Environment call selects a different CODE entry')
                relative.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,code_offset=target,interior_offset=124 if binding.define=='STRING_LENGTH' else 0))
        return expected,absolute,relative
    if row.get('source')=='music_runtime_error_message':
        return music_error_message_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='music_error_message':
        return dispatch_error_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='fx_operation_11':
        return fx11_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='fx_operation_05':
        return fx05_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='fx_operation_04':
        return fx04_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='fx_operation_09':
        return fx09_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='fx_operation_01':
        return fx01_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='fx_operation_12':
        return fx12_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='fx_operation_10':
        return fx10_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='fx_operation_03':
        return fx03_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='music_operation_3208c':
        return music_register_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='configure_music_callbacks_1':
        return music_config1_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='configure_music_callbacks_2':
        return music_config2_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='select_music_device':
        return select_music_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='music_operation_04':
        return music_operation04_targets(fragment,row,edition,start,version,name,defines,blob)
    if row.get('source')=='dma_error_message':
        return dma_error_message_targets(fragment,row,edition,start,version,name,defines,blob)
    expected, fields, absolute_targets, relative_targets = {}, [], [], []
    stream_globals = None
    handle_globals = None
    dos_error_globals = None
    character_class_target = None
    fade_pointer = None
    fade_state = None
    runtime_error_text = None
    validator_state=None
    voice_init_state=None
    callback_setter=None
    voice_startup_state=None
    dma_state=None
    for binding in fragment.bindings:
        if row.get('source')=='dma_validate_channel':
            from omf_leaf import DMA_VALIDATE_BINDINGS
            if fragment.bindings!=DMA_VALIDATE_BINDINGS:raise ValueError('Wrong DMA validation roles')
            if dma_state is None:
                manifest=game_manifest()
                dma_state=dma_validator_targets(blob,manifest,version,name)
            target=dma_state[binding.define];table=binding.define=='DMA_CHANNELS';obj=1 if table else 2;width=4 if table else 2
            if table:
                if target!=start-332:raise ValueError('DMA validation selects a different CODE table')
            elif edition.get('values',{}).get(binding.define)!=target:raise ValueError('DMA validation selects a different error slot')
            if binding.define in defines and defines[binding.define]!=target:raise ValueError('Wrong DMA absolute target')
            defines[binding.define]=target;expected[binding.offset]=(obj,target,width)
            fields.append(dict(symbol=binding.define,target=obj,width=width,delta=-332 if table else None,sites=[binding.offset]))
            absolute_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,target_object=obj,target_offset=target,record_width=width))
            continue
        if row.get('source')=='voice_support_35cbc':
            from omf_leaf import VOICE_STARTUP_BINDINGS
            if fragment.bindings!=VOICE_STARTUP_BINDINGS:raise ValueError('Wrong voice startup roles')
            if voice_startup_state is None:
                manifest=game_manifest()
                voice_startup_state=voice_startup_targets(blob,manifest,version,name)
            target=voice_startup_state[binding.define]
            if binding.kind=='abs32':
                code=binding.define=='CODE_35EE4';obj=1 if code else 2;width=2 if binding.define in ('STATE_36EC','STATE_336C') else 4
                if code:
                    if target!=start+552:raise ValueError('Startup callback selects a different CODE entry')
                elif edition.get('values',{}).get(binding.define)!=target:
                    raise ValueError('Voice startup data differs from independent anchors')
                if binding.define in defines and defines[binding.define]!=target:raise ValueError('Wrong startup absolute target')
                defines[binding.define]=target;expected[binding.offset]=(obj,target,width)
                fields.append(dict(symbol=binding.define,target=obj,width=width,delta=552 if code else None,sites=[binding.offset]))
                absolute_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,target_object=obj,target_offset=target,record_width=width))
            else:
                if defines.get(binding.define)!=target-start:raise ValueError('Wrong startup call destination')
                relative_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,code_offset=target))
            continue
        if row.get('source') in ('voice_support_355dc','voice_support_35614','voice_support_3564c','voice_support_35684'):
            from omf_leaf import VOICE_INSTALLER_BINDINGS
            role=row['source'].removeprefix('voice_support_')
            if fragment.bindings!=VOICE_INSTALLER_BINDINGS[role]:raise ValueError('Wrong voice installer roles')
            manifest=game_manifest()
            if binding.kind=='abs32':
                if voice_init_state is None:voice_init_state=voice_initializer_targets(blob,manifest,version,name)
                base=voice_init_state['STATE_32FC'];target=base+binding.symbol_addend
                if target not in voice_init_state.values() or edition.get('values',{}).get(binding.define)!=target or (binding.define in defines and defines[binding.define]!=target):
                    raise ValueError('Voice installer selects a different slot')
                defines[binding.define]=target;expected[binding.offset]=(2,target,2)
                fields.append(dict(symbol=binding.define,target=2,width=2,delta=None,sites=[binding.offset]))
                absolute_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,target_object=2,target_offset=target,record_width=2,symbol_offset=base,symbol_addend=binding.symbol_addend))
            else:
                if callback_setter is None:callback_setter=voice_callback_setter_target(blob,manifest,version,name,Path(binding.target_source).stem)
                if defines.get(binding.define)!=callback_setter-start:raise ValueError('Voice installer selects a different setter entry')
                relative_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,code_offset=callback_setter))
            continue
        if row.get('source') in ('voice_support_356c8','voice_support_356e8','voice_support_35708'):
            from omf_leaf import VOICE_CALLBACK_WRAPPER_BINDINGS
            role=row['source'].removeprefix('voice_support_')
            if fragment.bindings!=VOICE_CALLBACK_WRAPPER_BINDINGS[role]:raise ValueError('Wrong callback wrapper roles')
            manifest=game_manifest()
            if binding.kind=='abs32':
                if voice_init_state is None:voice_init_state=voice_initializer_targets(blob,manifest,version,name)
                target=voice_init_state[binding.define];base=voice_init_state['STATE_32FC']
                if target!=base+binding.symbol_addend or edition.get('values',{}).get(binding.define)!=target or (binding.define in defines and defines[binding.define]!=target):
                    raise ValueError('Callback wrapper selects a different slot')
                defines[binding.define]=target;expected[7]=(2,target,2)
                fields.append(dict(symbol=binding.define,target=2,width=2,delta=None,sites=[7]))
                absolute_targets.append(dict(offset=7,symbol=binding.symbol,target_source=binding.target_source,target_object=2,target_offset=target,record_width=2,symbol_offset=base,symbol_addend=binding.symbol_addend))
            else:
                if callback_setter is None:callback_setter=voice_callback_setter_target(blob,manifest,version,name)
                if defines.get(binding.define)!=callback_setter-start:raise ValueError('Callback wrapper selects a different setter entry')
                relative_targets.append(dict(offset=12,symbol=binding.symbol,target_source=binding.target_source,code_offset=callback_setter))
            continue
        if row.get('source')=='initialize_voice_callbacks':
            from omf_leaf import VOICE_INIT_BINDINGS
            if fragment.bindings!=VOICE_INIT_BINDINGS:raise ValueError('Wrong voice initializer binding roles')
            if voice_init_state is None:
                manifest=game_manifest()
                voice_init_state=voice_initializer_targets(blob,manifest,version,name)
            target=voice_init_state[binding.define];width=4 if binding.define=='STATE_F5DBC' else 2
            if edition.get('values',{}).get(binding.define)!=target or (binding.define in defines and defines[binding.define]!=target):
                raise ValueError('Voice initializer target differs from independent data/BSS anchors')
            defines[binding.define]=target
            fields.append(dict(symbol=binding.define,target=2,width=width,delta=None,sites=[binding.offset]))
            expected[binding.offset]=(2,target,width)
            absolute_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,target_object=2,target_offset=target,record_width=width,symbol_offset=target-binding.symbol_addend,symbol_addend=binding.symbol_addend))
            continue
        if row.get('source')=='validate_patch_file':
            from omf_leaf import PATCH_VALIDATOR_BINDINGS
            if fragment.bindings!=PATCH_VALIDATOR_BINDINGS:raise ValueError('Wrong validator binding roles')
            if validator_state is None:validator_state=patch_validator_targets(blob,version,name)
            target=validator_state[binding.define]
            if binding.kind=='abs32':
                if edition.get('values',{}).get(binding.define)!=target or (binding.define in defines and defines[binding.define]!=target):raise ValueError('Validator data differs from independent anchor')
                width=4 if binding.define=='PATCH_FILE_ERROR' else 2
                defines[binding.define]=target;fields.append(dict(symbol=binding.define,target=2,width=width,delta=None,sites=[binding.offset]));expected[binding.offset]=(2,target,width)
                absolute_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,target_object=2,target_offset=target,record_width=width))
            else:
                if defines.get(binding.define)!=target-start:raise ValueError('Wrong validator call destination')
                relative_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,code_offset=target))
            continue
        if row.get('source') in ('patch_file_open','patch_file_close'):
            role=row['source'].removeprefix('patch_file_');anchors=patch_io_targets(blob,version,name)
            if binding.kind=='abs32':
                if (binding.symbol,binding.define,binding.target_source,binding.offset)!=('_lot7p_patch_file_error','PATCH_FILE_ERROR','src/game/validate_patch_file.asm',20 if role=='open' else 10):raise ValueError('Wrong patch error binding')
                target=anchors['error']
                if edition.get('values',{}).get(binding.define)!=target or (binding.define in defines and defines[binding.define]!=target):raise ValueError('Patch error definition differs')
                defines[binding.define]=target;fields.append(dict(symbol=binding.define,target=2,width=4,delta=None,sites=[binding.offset]));expected[binding.offset]=(2,target,4)
                absolute_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,target_object=2,target_offset=target,record_width=4))
            else:
                if (binding.symbol,binding.define,binding.target_source,binding.offset)!=('lot7p_dos_'+role+'_','FUNCTION_3AE47' if role=='open' else 'FUNCTION_3AE38','src/game/dos_close_open_helpers.asm',14 if role=='open' else 4):raise ValueError('Wrong patch service binding')
                target=anchors['dos_close_open_helpers']+(15 if role=='open' else 0)
                if defines.get(binding.define)!=target-start:raise ValueError('Wrong patch service entry')
                relative_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,code_offset=target))
            continue
        if row.get('source')=='music_operation_33940':
            if (binding.kind,binding.offset,binding.symbol,binding.define,binding.target_source,binding.symbol_addend)!=('abs32',18,'_lot7p_note_channels','STATE_F5B42','src/game/music_operation_316d0.asm',6):
                raise ValueError('Note field requires the canonical record base and exact +6 addend')
            base=music_note_record_base(blob,version,name);target=base+6
            if edition.get('values',{}).get(binding.define)!=target or (binding.define in defines and defines[binding.define]!=target):
                raise ValueError('Note field does not select initializer record base+6')
            fields.append(dict(symbol=binding.define,target=2,width=4,delta=None,sites=[18]))
            defines[binding.define]=target;expected[18]=(2,target,4)
            absolute_targets.append(dict(offset=18,symbol=binding.symbol,target_source=binding.target_source,
                target_object=2,target_offset=target,record_width=4,symbol_offset=base,symbol_addend=6))
            continue
        if row.get('source')=='runtime_vector_set':
            if (binding.kind,binding.offset,binding.symbol,binding.define,binding.target_source)!=('rel32',4,'lot7p_runtime_set_interrupt_vector_','FUNCTION_2586B','src/game/runtime_entry.asm'):
                raise ValueError('Runtime vector wrapper requires its canonical service binding')
            target=runtime_vector_service_target(blob,version,name)
            if defines.get(binding.define)!=target-start:
                raise ValueError('Runtime vector wrapper selects a different service entry')
            relative_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,code_offset=target))
            continue
        if row.get('source')=='music_device_name':
            canonical=RUNTIME_ERROR_TEXT_SYMBOLS.get(binding.define)
            if canonical is None or (binding.symbol,binding.target_source,binding.offset)!=canonical or binding.kind!='abs32':
                raise ValueError('Runtime error lookup requires its canonical data symbols and sites')
            if runtime_error_text is None:
                manifest=game_manifest()
                runtime_error_text=runtime_error_text_targets(blob,manifest,version,name)
            target=runtime_error_text[binding.define]
            if edition.get('values',{}).get(binding.define)!=target or (binding.define in defines and defines[binding.define]!=target):
                raise ValueError('Runtime error lookup differs from independent data anchors')
            fields.append(dict(symbol=binding.define,target=2,width=2,delta=None,sites=[binding.offset]))
            defines[binding.define]=target;expected[binding.offset]=(2,target,2)
            absolute_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,
                target_object=2,target_offset=target,record_width=2))
            continue
        if row.get('source') in MUSIC_TAIL_ROLES:
            define,symbol,*_=MUSIC_TAIL_ROLES[row['source']]
            if (binding.kind,binding.offset,binding.define,binding.symbol,binding.target_source)!=('rel32',1,define,symbol,'src/game/audio_backend_dispatch_2b608.asm'):
                raise ValueError('Music tail must identify its canonical backend role')
            target=music_tail_target(blob,version,name,row['source'])
            if defines.get(binding.define)!=target-start:
                raise ValueError('Music tail binding does not select its backend')
            relative_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,code_offset=target))
            continue
        if row.get('source')=='reset_music_error' and binding.define=='FUNCTION_2BB60':
            if (binding.kind,binding.symbol,binding.target_source)!=('rel32','lot7p_backend_stop_music_','src/game/audio_backend_dispatch_2b608.asm'):
                raise ValueError('Music reset requires its canonical backend stop entry')
            target=music_query_or_error_target(blob,version,name,error=True,return_backend=True)
            if defines.get(binding.define)!=target-start:
                raise ValueError('Music reset call does not select the backend stop entry')
            relative_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,code_offset=target))
            continue
        if row.get('source')=='reset_music_error' and binding.define=='MUSIC_ERROR':
            if (binding.kind,binding.symbol,binding.target_source)!=('abs32','_lot7p_music_error','src/game/start_music_fade.asm'):
                raise ValueError('Music reset error requires its independent fade producer')
            target=fade_state_targets(blob,version,name,return_error=True)
            if edition.get('values',{}).get(binding.define)!=target or (binding.define in defines and defines[binding.define]!=target):
                raise ValueError('Music reset error differs from independent producer')
            fields.append(dict(symbol=binding.define,target=2,width=2,delta=None,sites=[binding.offset]))
            defines[binding.define]=target;expected[binding.offset]=(2,target,2)
            absolute_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,
                target_object=2,target_offset=target,record_width=2))
            continue
        if binding.define in ('SET_MUSIC_CONTROL','GET_MUSIC_CONTROL','FUNCTION_2BA90','FUNCTION_2BAEC'):
            setter=binding.define in ('SET_MUSIC_CONTROL','FUNCTION_2BA90')
            canonical='lot7p_backend_set_music_control_' if setter else 'lot7p_backend_get_music_control_'
            if (binding.kind,binding.symbol,binding.target_source)!=('rel32',canonical,'src/game/audio_backend_dispatch_2b608.asm'):
                raise ValueError('Tick setter must identify the canonical backend interior entry')
            target=(music_backend_control_target(blob,version,name) if setter else
                    music_query_or_error_target(blob,version,name))
            if defines.get(binding.define)!=target-start:
                raise ValueError('Tick setter call does not select the backend')
            relative_targets.append(dict(offset=binding.offset,symbol=binding.symbol,
                target_source=binding.target_source,code_offset=target))
            continue
        if binding.define in FADE_STATE_SYMBOLS:
            symbol,delta=FADE_STATE_SYMBOLS[binding.define]
            group=[b for b in fragment.bindings if b.define==binding.define]
            producer=row['source']=='start_music_fade'
            anchor='src/game/music_fade_tick.asm' if producer else 'src/game/start_music_fade.asm'
            if any((b.kind,b.symbol,b.target_source)!=('abs32',symbol,anchor) for b in group):
                raise ValueError('Fade state requires its canonical producer and symbol')
            if fade_state is None:
                fade_state=(fade_tick_pointer_target(blob,version,name,return_state=True) if producer else
                            fade_state_targets(blob,version,name))
            target,width=fade_state[binding.define]
            if binding.define in defines and defines[binding.define]!=target:
                raise ValueError('Conflicting fade state definition')
            if not any(f['symbol']==binding.define for f in fields):
                fields.append(dict(symbol=binding.define,target=2,width=width,delta=delta,sites=[b.offset for b in group]))
            defines[binding.define]=target;expected[binding.offset]=(2,target,width)
            absolute_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,
                                         target_object=2,target_offset=target,record_width=width))
            continue
        if row.get('source') in ('set_music_control','get_music_control') and binding.define=='MUSIC_DEVICE':
            setter=row['source']=='set_music_control'
            anchor='src/game/get_music_control.asm' if setter else 'src/game/set_music_control.asm'
            if (binding.kind,binding.symbol,binding.target_source)!=('abs32','_lot7p_music_device',anchor):
                raise ValueError('Music wrapper requires the other complete wrapper as device anchor')
            target=(music_query_or_error_target(blob,version,name,return_device=True) if setter else
                    music_backend_control_target(blob,version,name,return_device=True))
            if edition.get('values',{}).get('MUSIC_DEVICE')!=target or (binding.define in defines and defines[binding.define]!=target):
                raise ValueError('Music device differs between independent wrappers')
            fields.append(dict(symbol=binding.define,target=2,width=2,delta=None,sites=[binding.offset]))
            defines[binding.define]=target;expected[binding.offset]=(2,target,2)
            absolute_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=anchor,
                target_object=2,target_offset=target,record_width=2))
            continue
        if row.get('source')=='start_music_fade' and binding.define in ('MUSIC_DEVICE','MUSIC_ERROR'):
            device=binding.define=='MUSIC_DEVICE'
            symbol='_lot7p_music_device' if device else '_lot7p_music_error'
            anchor='src/game/set_music_control.asm' if device else 'src/game/reset_music_error.asm'
            if (binding.kind,binding.symbol,binding.target_source)!=('abs32',symbol,anchor):
                raise ValueError('Fade starter must use its independent music global anchor')
            target=(music_backend_control_target(blob,version,name,return_device=True) if device else
                    music_query_or_error_target(blob,version,name,error=True))
            if edition.get('values',{}).get(binding.define)!=target or (binding.define in defines and defines[binding.define]!=target):
                raise ValueError('Fade starter global differs from independent anchor')
            fields.append(dict(symbol=binding.define,target=2,width=2,delta=None,sites=[binding.offset]))
            defines[binding.define]=target;expected[binding.offset]=(2,target,2)
            absolute_targets.append(dict(offset=binding.offset,symbol=binding.symbol,target_source=anchor,
                target_object=2,target_offset=target,record_width=2))
            continue
        if binding.define == "MUSIC_FADE_TASK":
            group = [item for item in fragment.bindings if item.define == binding.define]
            pointer_anchor = ('src/game/cancel_music_fade.asm' if row['source'] in ('music_fade_tick','start_music_fade') else
                              'src/game/music_fade_tick.asm')
            if any((item.kind, item.symbol, item.target_source) != (
                    'abs32', '_lot7p_music_fade_task', pointer_anchor) for item in group):
                raise ValueError("Fade pointer requires its independent tick anchor")
            if fade_pointer is None:
                fade_pointer = (fade_task_target(blob,version,name) if row['source'] in ('music_fade_tick','start_music_fade') else
                                fade_tick_pointer_target(blob, version, name))
            if (edition.get('values', {}).get(binding.define) != fade_pointer or
                    (binding.define in defines and defines[binding.define] != fade_pointer)):
                raise ValueError("Fade pointer differs from independent tick anchor")
            if not any(field['symbol'] == binding.define for field in fields):
                fields.append(dict(symbol=binding.define, target=2, width=2, delta=None,
                                   sites=[item.offset for item in group]))
            defines[binding.define] = fade_pointer
            expected[binding.offset] = (2, fade_pointer, 2)
            absolute_targets.append(dict(offset=binding.offset, symbol=binding.symbol,
                target_source=binding.target_source, target_object=2,
                target_offset=fade_pointer, record_width=2))
            continue
        if (binding.define == "CHARACTER_CLASS_TABLE" or
                (row.get('source')=='runtime_platform_373f0' and binding.define=='STATE_14A0')):
            group = [item for item in fragment.bindings if item.define == binding.define]
            if any((item.kind, item.symbol, item.target_source) != (
                    "abs32", "_lot7p_character_class", "src/game/shared_data.asm") for item in group):
                raise ValueError("Character table requires its canonical symbol and source")
            if character_class_target is None:
                manifest = game_manifest()
                character_class_target = runtime_character_class_target(blob, manifest, version, name)
            target = character_class_target
            if (edition.get("values", {}).get(binding.define) != target or
                    (binding.define in defines and defines[binding.define] != target)):
                raise ValueError("Character-table definition differs from its independent anchor")
            if not any(field["symbol"] == binding.define for field in fields):
                fields.append(dict(symbol=binding.define, target=2, width=2, delta=None,
                                   sites=[item.offset for item in group]))
            defines[binding.define] = target
            expected[binding.offset] = (2, target, 2)
            absolute_targets.append(dict(offset=binding.offset, symbol=binding.symbol,
                                         target_source=binding.target_source, target_object=2,
                                         target_offset=target, record_width=2))
            continue
        if binding.define in DOS_ERROR_ANCHORS:
            symbol, source = DOS_ERROR_ANCHORS[binding.define]
            if (binding.kind, binding.symbol, binding.target_source) != ("abs32", symbol, source):
                raise ValueError("DOS-error global must use its canonical anchor and symbol")
            if dos_error_globals is None:
                manifest = game_manifest()
                dos_error_globals = runtime_dos_error_targets(blob, manifest, version, name)
            target, width = dos_error_globals[binding.define]
            if (edition.get("values", {}).get(binding.define) != target or
                    (binding.define in defines and defines[binding.define] != target)):
                raise ValueError("DOS-error definition differs from its independent anchor")
            fields.append(dict(symbol=binding.define, target=2, width=width, delta=None,
                               sites=[binding.offset]))
            defines[binding.define] = target
            expected[binding.offset] = (2, target, width)
            absolute_targets.append(dict(offset=binding.offset, symbol=binding.symbol,
                                         target_source=source, target_object=2,
                                         target_offset=target, record_width=width))
            continue
        if binding.target_source == "src/game/runtime_file_and_opl_data.asm":
            symbol = {"HANDLE_TABLE_COUNT":"_lot7p_handle_table_count",
                      "HANDLE_FLAGS_POINTER":"_lot7p_handle_flags"}.get(binding.define)
            group = [item for item in fragment.bindings if item.define == binding.define]
            if symbol is None or any((item.kind, item.symbol, item.target_source) !=
                    ("abs32", symbol, "src/game/runtime_file_and_opl_data.asm") for item in group):
                raise ValueError("Handle operands must use their canonical DATA symbol")
            if handle_globals is None:
                manifest = game_manifest()
                handle_globals = runtime_handle_targets(blob, manifest, version, name)
            target, width = handle_globals[binding.define]
            if (edition.get("values", {}).get(binding.define) != target or
                    (binding.define in defines and defines[binding.define] != target)):
                raise ValueError("Handle definition differs from its independent DATA anchor")
            if not any(field["symbol"] == binding.define for field in fields):
                fields.append(dict(symbol=binding.define, target=2, width=width, delta=None,
                                   sites=[item.offset for item in group]))
            defines[binding.define] = target
            expected[binding.offset] = (2, target, width)
            absolute_targets.append(dict(offset=binding.offset, symbol=binding.symbol,
                                         target_source=binding.target_source, target_object=2,
                                         target_offset=target, record_width=width))
            continue
        if (binding.target_source == "src/game/runtime_initialized_state.asm" and
                binding.define in ("DEFAULT_STREAM_TRANSLATION", "STREAM_LIST", "STATE_F3520",
                                   "STATE_1C84", "STATE_1E8C", "STANDARD_STREAMS", "STANDARD_STREAM_BUFFER_FLAGS")):
            symbol = {"DEFAULT_STREAM_TRANSLATION":"_lot7p_default_stream_translation",
                      "STREAM_LIST":"_lot7p_stream_list",
                      "STATE_F3520":"_lot7p_stream_list",
                      "STATE_1C84":"_lot7p_standard_streams",
                      "STANDARD_STREAMS":"_lot7p_standard_streams",
                      "STANDARD_STREAM_BUFFER_FLAGS":"_lot7p_stderr_buffer_flags",
                      "STATE_1E8C":"_lot7p_standard_streams_end"}[binding.define]
            group = [item for item in fragment.bindings if item.define == binding.define]
            if any((item.kind, item.symbol, item.target_source) != ("abs32", symbol,
                   "src/game/runtime_initialized_state.asm") for item in group):
                raise ValueError("Stream-global operands must use their canonical data symbol")
            if stream_globals is None:
                manifest = game_manifest()
                stream_globals = runtime_stream_global_targets(blob, manifest, version, name)
            target_name = {"STATE_F3520":"STREAM_LIST", "STATE_1C84":"STANDARD_STREAMS",
                           "STATE_1E8C":"STANDARD_STREAMS_END"}.get(binding.define, binding.define)
            if target_name not in stream_globals:
                stream_globals.update(runtime_standard_stream_targets(blob, manifest, version, name))
                if target_name=='STANDARD_STREAM_BUFFER_FLAGS':
                    # Third packed record (stderr), byte 1 of its flags dword.
                    stream_globals[target_name]=(stream_globals['STANDARD_STREAMS'][0]+2*26+13,2)
            target, width = stream_globals[target_name]
            if (edition.get("values", {}).get(binding.define) != target or
                    (binding.define in defines and defines[binding.define] != target)):
                raise ValueError("Stream-global definition differs from its independent anchor")
            if not any(field["symbol"] == binding.define for field in fields):
                fields.append(dict(symbol=binding.define, target=2, width=width, delta=None,
                                   sites=[item.offset for item in group]))
            defines[binding.define] = target
            expected[binding.offset] = (2, target, width)
            absolute_targets.append(dict(offset=binding.offset, symbol=binding.symbol,
                                         target_source=binding.target_source, target_object=2,
                                         target_offset=target, record_width=width))
            continue
        if binding.target_source == "src/game/runtime_initialized_state.asm":
            if (binding.kind, binding.offset, binding.symbol, binding.define) != (
                    "abs32", 12, "_lot7p_printf_stream", "PRINTF_STREAM"):
                raise ValueError("Unsupported stdout binding")
            manifest = game_manifest()
            target = printf_stream_target(blob, manifest, version, name)
            fields.append(dict(symbol=binding.define, target=2, width=2, delta=None, sites=[12]))
            if (edition.get("values", {}).get(binding.define) != target or
                    (binding.define in defines and defines[binding.define] != target)):
                raise ValueError("Stdout definition differs from source placement")
            defines[binding.define] = target
            expected[12] = (2, target, 2)
            absolute_targets.append(dict(offset=12, symbol=binding.symbol,
                                         target_source=binding.target_source, target_object=2,
                                         target_offset=target, record_width=2))
            continue
        if binding.target_source == "src/game/copy_bytes.asm":
            if (binding.kind != "rel32" or binding.define != "COPY_BYTES" or
                    binding.symbol != "lot7p_copy_bytes_"):
                raise ValueError("Copy call must use its canonical CODE symbol and definition")
            target = copy_bytes_target(blob, version, name)
            if defines.get(binding.define) != target-start:
                raise ValueError("Copy call definition selects a different routine")
            relative_targets.append(dict(offset=binding.offset, symbol=binding.symbol,
                                         target_source=binding.target_source, code_offset=target))
            continue
        targets = [item for item in ENGINE_HELPER_LAYOUTS
                   if item["source"] == Path(binding.target_source).stem]
        if len(targets) != 1:
            raise ValueError("Unknown or ambiguous mixed external target")
        target_row = targets[0]
        if binding.target_source != f"src/game/{target_row['source']}.asm":
            raise ValueError("Mixed target must use its canonical assembly path")
        editions = [item for item in target_row["editions"]
                    if (item["version"], item["name"]) == (version, name)]
        if len(editions) != 1 or editions[0].get("size", target_row["size"]) <= 0:
            raise ValueError("Missing mixed target edition")
        target_entry = REPLACEMENTS.get(binding.target_source)
        if target_entry and (target_entry["symbol"] != binding.symbol or
                             target_entry.get("kind", "code") != "code" or
                             type(target_entry.get("size")) is not int or
                             target_entry["size"] != editions[0].get("size", target_row["size"]) or
                             target_entry.get("le_object", 1) != 1):
            raise ValueError("Mixed target symbol/object does not identify a CODE routine")
        target = (mapping[0] + mapping[3] - 0x40c4 + target_row["offset"] +
                  editions[0].get("offset_delta", 0))
        if not target_entry and MIXED_ASSEMBLY_TARGETS.get(binding.target_source) != binding.symbol:
            raise ValueError("Mixed assembly target must use its canonical external symbol")
        if binding.kind == "abs32":
            if not target_entry:
                raise ValueError("Scanner callback must identify its qualified C routine")
            fields.append(dict(symbol=binding.define, target=1, width=4,
                               delta=target-start, sites=[binding.offset]))
            if binding.define in defines and defines[binding.define] != target:
                raise ValueError("Conflicting mixed callback definition")
            defines[binding.define] = target
            expected[binding.offset] = (1, target, 4)
            absolute_targets.append(dict(offset=binding.offset, symbol=binding.symbol,
                                         target_source=binding.target_source, target_object=1,
                                         target_offset=target, record_width=4))
        else:
            if defines.get(binding.define) != target-start:
                raise ValueError("Mixed call definition selects a different routine")
            relative_targets.append(dict(offset=binding.offset, symbol=binding.symbol,
                                         target_source=binding.target_source, code_offset=target))
    if edition.get("fields", row["fields"]) != fields:
        raise ValueError("Mixed callbacks differ from the complete declared LE fields")
    return expected, absolute_targets, relative_targets


def require_expected_intersecting_fixups(pages, start, size, expected, *, unique=False):
    """Every write touching the span must match a declared dword relocation."""
    seen = set()
    for page_index, page in intersecting_pages(pages, start, size):
        for source, target, operand, width in page:
            address = page_index*4096 + source
            if address < start+size and address+4 > start:
                if expected.get(address-start) != (target, operand, width):
                    raise ValueError(f"Unexpected LE write intersects C leaf at {address:#x}")
                if unique and address in seen:
                    raise ValueError("Duplicate LE write in mixed C leaf")
                seen.add(address)


def require_canonical_page_fixups(pages,start,size,expected):
    """Require each dword's exact primary and, when crossing, continuation record."""
    projections={}
    for offset,target in expected.items():
        if type(offset) is not int or not 0<=offset<=size-4:
            raise ValueError('Relocation declaration outside complete C span')
        address=start+offset
        for page in range(address//4096,(address+3)//4096+1):
            projections[page,address-page*4096]=target
    seen=set()
    for page_index, page in intersecting_pages(pages, start, size):
        for source,target,operand,width in page:
            address=page_index*4096+source
            if address<start+size and address+4>start:
                key=page_index,source
                if key in seen or projections.get(key)!=(target,operand,width):
                    raise ValueError('Noncanonical, duplicate or mismatching C relocation projection')
                seen.add(key)
    if seen!=set(projections):raise ValueError('Missing C relocation primary or continuation record')
    return len(seen)


SCAN_FLOAT_CODE_ANCHORS = {('patched-1994-11-04', 'LAART000.DAT'): [241205,
                                          1021,
                                          '60768764ca9e70513ae90c467d2bf5658fee34d97427fe05f981a8715da9649b',
                                          {916: (2, 4972, 2),
                                           923: (2, 4972, 2),
                                           931: (2, 4976, 2),
                                           1016: (2, 22664, 2)}],
 ('patched-1994-11-04', 'LTART000.DAT'): [209445,
                                          1021,
                                          'dc4564a0aff11e7ba223be3bc8b67286b8a314527358f04b17a2b67530a78399',
                                          {916: (2, 5160, 2),
                                           923: (2, 5160, 2),
                                           931: (2, 5164, 2),
                                           1016: (2, 22884, 2)}],
 ('retail-1.00', 'LAART000.DAT'): [241509,
                                   1021,
                                   'da0b58a3bea4f9a0fb037ce3f3988b8c22b956cc548f5a619060d3b0e8a0c741',
                                   {916: (2, 5548, 2),
                                    923: (2, 5548, 2),
                                    931: (2, 5552, 2),
                                    1016: (2, 14296, 2)}],
 ('retail-1.00', 'LTART000.DAT'): [209477,
                                   1021,
                                   '191f7110eb7ef21a3c926c00af2be1e7aacc03cc59959e98bd7f6868ab45eebf',
                                   {916: (2, 5404, 2),
                                    923: (2, 5404, 2),
                                    931: (2, 5408, 2),
                                    1016: (2, 14184, 2)}]}

def scan_float_call_target(blob,manifest,version,name):
    """Resolve the exact native-double parser entry inside its complete runtime CODE parent."""
    identity=TARGETS.get((version,name));anchor=SCAN_FLOAT_CODE_ANCHORS.get((version,name))
    if blob is None or identity is None or anchor is None or hashlib.sha256(blob).hexdigest()!=identity:
        raise ValueError('Floating parser requires a pinned reference')
    layout,pages,data_at=parse(blob)
    images=[im for im in manifest['images'] if (im['version'],im['program'])==(version,name)]
    if manifest.get('format')!=1 or len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('Floating parser manifest identity differs')
    start, size, digest, fixups = anchor
    if (size != 1021 or not 0 <= start <= min(layout.code_size, len(blob) - data_at) - size
            or hashlib.sha256(blob[data_at+start:data_at+start+size]).hexdigest() != digest):
        raise ValueError("Complete floating conversion group differs")
    for source, offset, length in (("runtime_float_3af65", 0, 589),
                                   ("parse_floating_text", 589, 426),
                                   ("set_math_error_handler", 1015, 6)):
        where = complete_placement(images[0], manifest, f"src/game/{source}.asm", length)
        if where != data_at + start + offset:
            raise ValueError("Wrong floating conversion boundaries")
    require_canonical_page_fixups(pages,start,size,fixups)
    target=start+589
    if blob[data_at+target:data_at+target+14]!=bytes.fromhex('535156575589e583ec28528945f4'):
        raise ValueError('Floating parser entry prologue differs')
    return target


def scan_float_relative_target(fragment,binding,row,defines,start,blob,manifest,version,name):
    from omf_leaf import SCAN_FLOAT_BINDING,SCAN_FLOAT_TEMPLATE
    if (row.get('source')!='scan_floating_argument' or fragment.data!=SCAN_FLOAT_TEMPLATE
            or fragment.bindings!=(SCAN_FLOAT_BINDING,) or binding!=SCAN_FLOAT_BINDING):
        raise ValueError('Wrong complete floating-input wrapper role')
    target=scan_float_call_target(blob,manifest,version,name)
    if defines.get(binding.define)!=target-start:
        raise ValueError('Floating-input call selects a different parser entry')
    actual=start+binding.offset+4+int.from_bytes(fragment.bind(defines)[binding.offset:binding.offset+4],'little',signed=True)
    if actual!=target:raise ValueError('Bound floating parser call differs')
    return dict(offset=binding.offset,symbol=binding.symbol,target_source=binding.target_source,
                code_offset=target,interior_offset=0)


def close_streams_entry_context(blob,manifest,version,name,mapping,helper_start):
    """Preserve both original ASM entry thunks around the complete shared C helper."""
    identity=TARGETS.get((version,name))
    if blob is None or identity is None or hashlib.sha256(blob).hexdigest()!=identity:
        raise ValueError('Shared close context requires a pinned reference')
    old=[r for r in ENGINE_HELPER_LAYOUTS if r['source']=='close_runtime_streams']
    if len(old)!=1 or old[0]['size']!=70:raise ValueError('Missing complete original close context')
    editions=[e for e in old[0]['editions'] if (e['version'],e['name'])==(version,name)]
    if len(editions)!=1:raise ValueError('Missing original close-context edition')
    start=mapping[0]+mapping[3]-0x40c4+old[0]['offset']+editions[0].get('offset_delta',0)
    layout,pages,data_at=parse(blob)
    if helper_start!=start+9 or not 0<=start<=min(layout.code_size,len(blob)-data_at)-70:
        raise ValueError('Shared close helper does not start at original context+9')
    if blob[data_at+start:data_at+start+9]!=bytes.fromhex('31c0eb05b805000000'):
        raise ValueError('Original close entries or arguments differ')
    require_no_intersecting_fixups(pages,start,9)
    images=[im for im in manifest['images'] if (im['version'],im['program'])==(version,name)]
    if manifest.get('format')!=1 or len(images)!=1 or images[0]['sha256']!=identity or images[0]['size']!=len(blob):
        raise ValueError('Shared close context manifest identity differs')
    for source,size,at in [('src/game/close_runtime_streams_entries.asm',9,start),('src/game/close_runtime_streams_body.asm',61,helper_start)]:
        rows=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(rows)!=1:raise ValueError('Shared close context needs one prefix and one helper placement')
        piece,entry=rows[0]
        if piece['start']!=0 or piece['size']!=size or entry['size']!=size or piece['offset']!=data_at+at:
            raise ValueError('Shared close context placement is sliced or not contiguous')
    return dict(code_offset=start,size=70,assembly_prefix_bytes=9,c_helper_bytes=61,entry_offsets=[0,4],helper_offset=9)


FORMAT_PARSER_SOURCES=('src/game/shared_library_2df93.asm','src/game/shared_library_2e08d.asm')

def format_parser_module_context(blob,manifest,version,name):
    """Validate both compiler-bounded parsers and their one shared RET together."""
    if hashlib.sha256(blob).hexdigest()!=TARGETS.get((version,name)):
        raise ValueError('Unpinned format parser reference')
    if manifest.get('format')!=1:raise ValueError('Unsupported format parser manifest')
    images=[im for im in manifest['images'] if (im['version'],im['program'])==(version,name)]
    if len(images)!=1 or images[0]['sha256']!=TARGETS[version,name] or images[0]['size']!=len(blob):
        raise ValueError('Wrong unique format parser image')
    layout,pages,data_at=parse(blob);placements=[]
    for source,size in zip(FORMAT_PARSER_SOURCES,(250,70)):
        matches=[(p,manifest['assemblies'][p['assembly']]) for p in images[0]['pieces'] if manifest['assemblies'][p['assembly']]['source']==source]
        if len(matches)!=1:raise ValueError('Wrong unique complete format parser placement')
        piece,assembly=matches[0]
        if piece['start']!=0 or piece['size']!=size or assembly['size']!=size:
            raise ValueError('Sliced format parser procedure')
        if not data_at<=piece['offset']<=data_at+layout.code_size-size:
            raise ValueError('Format parser outside CODE')
        rows=[r for r in ENGINE_HELPER_LAYOUTS if r['source']==Path(source).stem]
        if len(rows)!=1 or rows[0]['size']!=size or rows[0]['fields']:
            raise ValueError('Wrong complete format parser layout')
        row=rows[0];editions=[e for e in row['editions'] if (e['version'],e['name'])==(version,name)]
        if len(editions)!=1 or editions[0].get('size',size)!=size or editions[0].get('fields'):
            raise ValueError('Wrong format parser edition')
        calls={'FUNCTION_2E08D':250} if size==250 else {'FUNCTION_2E08C':-1}
        if editions[0]['calls']!=calls:raise ValueError('Wrong format parser call/shared-return declaration')
        mapping=MAP_LOAD_LAYOUT[version,name]
        expected=mapping[0]+mapping[3]-0x40c4+row['offset']+editions[0].get('offset_delta',0)
        if piece['offset']-data_at!=expected:raise ValueError('Format parser manifest/layout disagree')
        placements.append(piece['offset'])
    first,second=placements
    if second!=first+250 or blob[first:first+320]!=FORMAT_PARSER_MODULE_TEMPLATE:
        raise ValueError('Format parser module/shared RET differs')
    require_no_intersecting_fixups(pages,first-data_at,320)
    return dict(code_offset=first-data_at,size=320,procedure_offsets=[0,250],procedure_sizes=[250,70],shared_return_offset=249,internal_call_operand=16)


# Build CODE outside the Watcom runtime helper table. These anchor offsets
# come from the original engine layout and separate users of each DATA array.
# Both FIFO operations and permanent tiles address the same tables.
# Group by state slot so that reads in one path can verify the other.
CACHE_FIELDS = (
    ("cache_size", (14, 105, 530, 544)),
    ("cache_base", (25, 470, 550)),
    ("tile_cache", (33, 41, 167, 240, 267, 359, 394, 435, 478, 561, 676)),
    ("fifo_head", (58, 133, 150, 180, 195, 219, 253, 319, 342, 376)),
    ("fifo_tail", (64, 122, 225, 290, 419, 455)),
    ("cache_cursor", (70, 92, 128, 279, 296, 304, 387, 410)),
    ("tile_length", (99, 211, 274, 311, 401, 584)),
    ("fifo_offset", (142, 204, 328, 442)),
    ("fifo_tile", (160, 233, 352, 426)),
    ("tile_widths", (569,)),
    ("tile_heights", (577,)),
    ("tile_flags", (593,)),
    ("tile_log_size", (627, 664)),
)
CACHE_SITES = tuple(sorted((site, name, 0) for name, group in CACHE_FIELDS for site in group))


ENGINE_SPANS = {
    "clip_move": (0x1738, 841, (
        (233, "clip_x2", 0), (240, "clip_x1", 0), (247, "clip_y2", 0), (254, "clip_y1", 0),
        (297, "sqrt_table", 0), (320, "sqrt_table", 0), (449, "hit_lines", 0),
        (456, "clip_x2", 0), (463, "clip_x1", 0), (482, "clip_y2", 0), (489, "clip_y1", 0),
        (638, "clip_objects", 0), (659, "hit_lines", 0), (707, "sector_queue", 0),
        (736, "sector_queue", 0), (752, "queue_count", 0), (807, "sector_count", 0))),
    "clip_trace": (0x2363, 938, (
        (29, "clip_x2", 0), (36, "clip_x1", 0), (55, "clip_x2", 0), (62, "clip_x1", 0),
        (81, "clip_y2", 0), (88, "clip_y1", 0), (110, "clip_y2", 0), (117, "clip_y1", 0),
        (139, "clip_x2", 0), (146, "clip_x1", 0), (161, "clip_y2", 0), (168, "clip_y1", 0),
        (198, "clip_x2", 0), (205, "clip_x1", 0), (218, "clip_y1", 0), (233, "clip_y2", 0),
        (244, "clip_x1", 0), (297, "clip_x2", 0), (304, "clip_x1", 0), (313, "clip_y1", 0),
        (325, "clip_y2", 0), (338, "clip_x1", 0), (422, "clip_x1", 0),
        (433, "clip_y1", 0), (444, "clip_x2", 0), (455, "clip_y2", 0), (915, "clip_count", 0))),
    "project_wall_span": (-0x7e53, 1028, (
        (18, "walls", 0), (24, "view_x", 0), (36, "walls", 4), (42, "view_y", 0), (51, "walls", 8),
        (60, "walls", 0), (72, "walls", 4), (85, "walls", 20), (100, "walls", 10), (116, "visited_sectors", 0),
        (170, "sqrt_table", 0), (193, "sqrt_table", 0), (246, "sector_stack_count", 0),
        (257, "sector_stack", 0), (265, "sector_stack_count", 0), (271, "view_sin", 0), (283, "view_cos", 0),
        (318, "view_sin", 0), (324, "view_cos", 0), (357, "view_sin", 0), (369, "view_cos", 0),
        (406, "view_sin", 0), (412, "view_cos", 0), (506, "view_width", 0), (527, "scan_count", 0),
        (536, "scan_left", 0), (552, "scan_left", 0), (559, "scan_count", 0), (568, "scan_left", 0),
        (574, "view_width", 0), (587, "scan_left", 0), (594, "scan_count", 0), (601, "scan_left_depth", 0),
        (626, "scan_count", 0), (635, "scan_left", 0), (673, "scan_count", 0), (680, "scan_left_depth", 0),
        (718, "view_width", 0), (741, "scan_count", 0), (751, "scan_right", 0), (767, "scan_right", 0),
        (774, "scan_count", 0), (783, "scan_right", 0), (789, "view_width", 0), (802, "scan_right", 0),
        (809, "scan_count", 0), (816, "scan_right_depth", 0), (834, "view_width", 0), (842, "scan_count", 0),
        (849, "scan_right", 0), (889, "scan_count", 0), (896, "scan_right_depth", 0), (903, "scan_count", 0),
        (914, "scan_left_depth", 0), (927, "scan_right_depth", 0), (940, "scan_left", 0),
        (946, "scan_right", 0), (964, "scan_sector", 0), (975, "scan_wall", 0), (985, "scan_left_x", 0),
        (991, "scan_left_z", 0), (1001, "scan_right_x", 0), (1007, "scan_right_z", 0), (1019, "scan_count", 0))),
    "draw_rooms": (-0xa387, 939, (
        (8, "diagnostic_stage", 0), (17, "view_x", 0), (23, "view_y", 0), (29, "view_z", 0),
        (35, "view_center_y", 0), (45, "view_angle", 0), (54, "view_sector", 0), (59, "tick", 0),
        (64, "animation_tick", 0), (85, "sine", 0), (90, "view_cos", 0), (104, "sine", 0), (109, "view_sin", 0),
        (115, "unscaled_horizon", 0), (121, "view_width", 0), (133, "width_ratio", 0),
        (154, "view_center_y", 0), (160, "mode_change", 0), (175, "input_state", 42), (182, "input_state", 54),
        (194, "input_state", 26), (203, "pan_step", 0), (209, "input_state", 27), (218, "pan_step", 0),
        (226, "input_state", 26), (235, "pan_distance", 0), (245, "input_state", 27), (254, "pan_distance", 0),
        (264, "copy_page", 0), (273, "pan_distance", 0), (278, "view_sin", 0), (294, "view_x", 0),
        (300, "pan_distance", 0), (305, "view_cos", 0), (321, "view_y", 0), (327, "requested_mode", 0),
        (336, "current_palette", 0), (345, "shade_tables", 56), (353, "pan_distance", 0), (358, "view_sin", 0),
        (374, "view_x", 0), (380, "pan_distance", 0), (385, "view_cos", 0), (401, "view_y", 0),
        (407, "requested_mode", 0), (416, "current_palette", 0), (425, "shade_tables", 60),
        (437, "sector_count", 0), (448, "visited_sectors", 0), (458, "view_width", 0),
        (463, "initial_upper", 0), (468, "clip_upper", 0), (476, "view_width", 0), (481, "initial_lower", 0),
        (486, "clip_lower", 0), (494, "view_width", 0), (499, "column_depth", 0), (512, "view_sector", 0),
        (518, "view_y", 0), (523, "view_x", 0), (534, "view_width", 0), (540, "open_columns", 0),
        (549, "scan_count", 0), (556, "wall_group_count", 0), (563, "masked_scan_count", 0),
        (570, "occlusion_count", 0), (577, "saved_clip_count", 0), (585, "visible_sprite_count", 0),
        (590, "view_sector", 0), (604, "wall_group_count", 0), (620, "open_columns", 0),
        (633, "diagnostic_stage", 0), (651, "effect_remap", 0), (661, "effect_remap", 0),
        (696, "effect_remap", 0), (706, "effect_remap", 0), (716, "wall_group_count", 0),
        (730, "effect_remap", 0), (754, "effect_remap", 0), (765, "effect_remap", 0),
        (778, "wall_group_count", 0), (788, "diagnostic_stage", 0), (815, "record_walls", 0),
        (826, "group_first", 0), (834, "scan_wall", 0), (854, "wall_visibility", 0), (862, "next_scan", 0),
        (874, "wall_group_count", 0), (882, "wall_group_count", 0), (893, "group_first", 0),
        (901, "group_first", 0), (909, "group_last", 0), (917, "group_last", 0), (930, "diagnostic_stage", 0))),
    "setup_display": (-0x55b0, 676, (
        (7, "mode_height", 0), (30, "requested_mode", 0), (92, "mode_change", 0), (108, "mode_change", 0),
        (124, "mode_change", 0), (141, "copy_flags", 0), (147, "copy_phase", 0), (153, "copy_page", 0),
        (159, "requested_mode", 0), (188, "rgb_palette", 0), (219, "setup", 0), (327, "setup", 0),
        (366, "setup", 0), (508, "setup", 0), (637, "rgb_palette", 0), (663, "mode_height", 0))),
    "copy_display_buffer": (0x75f0, 161, (
        (9, "copy_phase", 0), (21, "vesa_bank_shift", 0), (30, "current_bank", 0), (38, "current_bank", 0))),
    "measure_retrace": (0x7691, 132, ()),
    "keyboard_axes": (-0xaf59, 507, (
        (9, "setup_extra", 5), (15, "input_state", 0), (25, "setup_extra", 2), (31, "input_state", 0),
        (39, "turn_axis", 0), (47, "turn_axis", 0), (58, "turn_axis", 0), (69, "setup_extra", 3),
        (75, "input_state", 0), (88, "turn_axis", 0), (97, "turn_axis", 0), (108, "turn_axis", 0),
        (121, "setup_extra", 2), (127, "input_state", 0), (136, "strafe_axis", 0), (145, "strafe_axis", 0),
        (156, "strafe_axis", 0), (167, "setup_extra", 3), (173, "input_state", 0), (182, "strafe_axis", 0),
        (191, "strafe_axis", 0), (202, "strafe_axis", 0), (213, "setup_extra", 0), (219, "input_state", 0),
        (228, "forward_axis", 0), (237, "forward_axis", 0), (248, "forward_axis", 0), (259, "setup_extra", 1),
        (265, "input_state", 0), (274, "forward_axis", 0), (283, "forward_axis", 0), (294, "forward_axis", 0),
        (304, "turn_axis", 0), (317, "turn_axis", 0), (329, "turn_axis", 0), (337, "turn_axis", 0),
        (350, "turn_axis", 0), (362, "turn_axis", 0), (368, "strafe_axis", 0), (380, "strafe_axis", 0),
        (392, "strafe_axis", 0), (400, "strafe_axis", 0), (413, "strafe_axis", 0), (425, "strafe_axis", 0),
        (430, "forward_axis", 0), (443, "forward_axis", 0), (454, "forward_axis", 0), (465, "forward_axis", 0),
        (482, "forward_axis", 0), (498, "forward_axis", 0))),
    "draw_vga_line": (0x28b4, 1460, (
        (69, "planar_height", 0), (154, "planar_height", 0), (200, "video_offset", 0), (383, "video_offset", 0),
        (857, "planar_height", 0), (922, "planar_height", 0), (1043, "planar_height", 0),
        (1180, "video_offset", 0), (1349, "video_offset", 0))),
    "view_window": (0x63c8, 608, (
        (135, "view_angles", 0), (155, "view_angles", 0), (165, "view_angles", 0), (201, "view_left", 0),
        (207, "view_top", 0), (213, "view_right", 0), (219, "view_bottom", 0), (228, "view_width", 0),
        (257, "width_ratio", 0), (263, "view_width", 0), (290, "inverse_width_ratio", 0),
        (296, "view_left_copy", 0), (301, "view_width", 0), (333, "initial_upper", 0),
        (342, "initial_lower", 0), (349, "view_width", 0), (357, "initial_upper", 0),
        (378, "view_frame_offset", 0), (384, "view_width", 0), (408, "initial_upper", 0),
        (417, "initial_lower", 0), (447, "sectors", 12), (455, "tile_cache", 0), (475, "sectors", 24),
        (483, "tile_cache", 0), (499, "sector_count", 0), (519, "walls", 16), (527, "tile_cache", 0),
        (543, "wall_count", 0), (566, "sprites", 30), (577, "sprites", 16), (585, "tile_cache", 0))),
    "draw_map_grid": (0x30a3, 718, (
        (86, "planar_height", 0), (99, "planar_height", 0), (163, "video_offset", 0))),
    "vga_modes": (0x2e68, 571, (
        (6, "mode_height", 0), (22, "mode_change", 0), (31, "mode_change", 0), (50, "video_offset", 0),
        (56, "planar_height", 0), (76, "video_offset", 0), (168, "mode_height", 0), (187, "mode_height", 0),
        (203, "mode_change", 0), (212, "mode_change", 0), (314, "video_offset", 0), (330, "video_offset", 0),
        (461, "video_offset", 0), (467, "planar_height", 0), (477, "mode_height", 0), (495, "video_offset", 0),
        (504, "mode_height", 0))),
    "draw_planar_text": (0x3f99, 807, (
        (66, "small_font", 0), (84, "font", 0))),
    "screen_text_and_projection": (0x42c0, 535, (
        (14, "projected_depth", 0), (45, "projected_x", 0), (61, "projected_sprite", 0), (75, "sprites", 8),
        (81, "view_z", 0), (93, "projected_sprite", 0), (108, "sprites", 15), (116, "projected_tile", 0),
        (124, "tile_heights", 0), (156, "view_center_y", 0), (193, "small_font", 0), (211, "font", 0),
        (344, "setup", 0), (401, "video_page", 0), (435, "linear_framebuffer", 0), (506, "engine_seed", 0),
        (529, "engine_seed", 0))),
    "intersect_segments": (0x141b, 563, ()),
    "can_see": (0x640, 380, (
        (32, "sector_queue", 0), (42, "sector_queue", 2), (77, "sector_queue", 0), (92, "sectors", 0),
        (99, "sectors", 2), (127, "walls", 0), (137, "walls", 4), (144, "walls", 8), (153, "walls", 0),
        (159, "walls", 4), (229, "walls", 20), (262, "sectors", 8), (270, "sectors", 20), (283, "sectors", 8),
        (291, "sectors", 20), (310, "sector_queue", 0), (334, "sector_queue", 0))),
    "draw_number": (-0x2fab, 471, ()),
    "screen_capture": (-0x3a7c, 1265, (
        (23, "video_offset", 0), (31, "mode_height", 0), (236, "capture_name", 0), (247, "capture_number", 0),
        (306, "capture_number", 0), (334, "mode_height", 0), (346, "pcx_header", 8), (354, "pcx_header", 9),
        (360, "pcx_header", 10), (369, "pcx_header", 11), (377, "pcx_header", 12), (382, "pcx_header", 13),
        (388, "pcx_header", 14), (395, "pcx_header", 15), (401, "pcx_header", 66), (406, "pcx_header", 67),
        (414, "pcx_header", 8), (423, "pcx_header", 9), (428, "mode_height", 0), (435, "pcx_header", 10),
        (440, "mode_height", 0), (454, "pcx_header", 11), (462, "pcx_header", 12), (468, "pcx_header", 13),
        (473, "mode_height", 0), (478, "pcx_header", 14), (483, "mode_height", 0), (496, "pcx_header", 15),
        (502, "pcx_header", 66), (508, "pcx_header", 67), (515, "pcx_header", 0), (531, "mode_height", 0),
        (545, "setup", 0), (554, "video_page", 0), (571, "linear_framebuffer", 0), (648, "mode_height", 0),
        (667, "setup", 0), (751, "mode_height", 0), (763, "setup", 0), (844, "mode_height", 0),
        (859, "setup", 0), (928, "effect_remap", 0), (944, "effect_remap", 0), (974, "capture_number", 0),
        (991, "effect_remap", 0), (1011, "effect_remap", 0), (1035, "effect_remap", 0),
        (1052, "effect_remap", 0), (1071, "mode_height", 0), (1102, "effect_remap", 0),
        (1118, "effect_remap", 0), (1161, "planar_palette", 0), (1174, "effect_remap", 0),
        (1190, "effect_remap", 0), (1227, "effect_remap", 0))),
    "draw_atlas_text": (-0x320d, 610, (
        (15, "tile_cache", 0), (33, "tile_cache", 0), (51, "setup", 0), (79, "setup", 0),
        (158, "linear_framebuffer", 0), (174, "setup", 0), (200, "setup", 0), (233, "setup", 0),
        (322, "setup", 0), (435, "setup", 0), (510, "setup", 0), (518, "video_page", 0), (527, "video_page", 0),
        (539, "setup", 0), (558, "video_page", 0), (573, "setup", 0), (592, "video_page", 0))),
    "communications_interrupts": (0x4ee7, 604, (
        (16, "last_receive", 0), (22, "tick", 0), (29, "receive_header", 0), (57, "receive_length", 0),
        (63, "receive_length", 0), (69, "receive_tail", 0), (83, "receive_buffer", 0),
        (91, "receive_length", 0), (107, "receive_tail", 0), (122, "receive_buffer", 0),
        (133, "receive_copy_index", 0), (141, "receive_payload", 0), (149, "receive_tail", 0),
        (168, "receive_buffer", 0), (179, "receive_copy_index", 0), (184, "receive_copy_index", 0),
        (190, "receive_length", 0), (197, "receive_tail", 0), (207, "receive_length", 0), (241, "uart", 0),
        (256, "uart_reason", 0), (270, "fifo_depth", 0), (282, "transmit_budget", 0),
        (288, "transmit_budget", 0), (301, "serial_status", 0), (310, "transmit_budget", 0), (325, "uart", 0),
        (342, "serial_status", 0), (352, "control_byte", 0), (359, "uart", 0), (375, "serial_status", 0),
        (388, "send_head", 0), (394, "send_tail", 0), (414, "send_buffer", 0), (424, "uart", 0),
        (438, "send_head", 0), (463, "uart", 0), (476, "receive_tail", 0), (485, "receive_buffer", 0),
        (493, "receive_tail", 0), (502, "receive_buffer", 0), (513, "serial_tick", 0), (519, "last_receive", 0),
        (528, "receive_tail", 0), (543, "fifo_depth", 0), (553, "uart", 0), (577, "uart_reason", 0))),
    "timing_and_box_test": (-0x3be9, 365, (
        (8, "profile_counts", 0), (20, "frame_count", 0), (26, "tick", 0),
        (32, "animation_tick", 0), (37, "serial_tick", 0), (44, "last_receive", 0))),
    "report_profile": (-0x3ddd, 500, (
        (16, "profile_counts", 0), (37, "frame_count", 0), (56, "profile_counts", 0),
        (100, "profile_labels", 0), (161, "profile_format", 0), (179, "tick", 0), (185, "tick", 0),
        (206, "frame_count", 0), (275, "profile_format", 23), (304, "profile_format", 39),
        (340, "profile_format", 41), (353, "profile_format", 43), (378, "tick", 0), (391, "frame_count", 0),
        (422, "tick", 0), (483, "profile_format", 45))),
    "ipx_init": (0x44d7, 968, (
        (55, "dos_buffer", 0), (64, "ipx_allocation_error", 0), (77, "dos_buffer", 0),
        (85, "buffer_segment", 0), (90, "dos_buffer", 0), (95, "receive_descriptor", 0),
        (103, "send_descriptor", 0), (108, "dos_buffer", 0), (116, "receive_header", 0), (121, "dos_buffer", 0),
        (131, "send_header", 0), (136, "dos_buffer", 0), (146, "receive_payload", 0), (151, "dos_buffer", 0),
        (161, "send_payload", 0), (166, "dos_buffer", 0), (176, "node_request", 0), (181, "dos_buffer", 0),
        (191, "node_reply", 0), (196, "dos_buffer", 0), (206, "timer_stub", 0), (214, "timer_stub", 0),
        (223, "timer_stub", 0), (232, "timer_stub", 0), (241, "timer_stub", 0), (250, "timer_stub", 0),
        (259, "timer_stub", 0), (269, "buffer_segment", 0), (274, "timer_stub", 0), (282, "buffer_segment", 0),
        (292, "timer_stub", 0), (300, "timer_stub", 0), (309, "timer_stub", 0), (318, "timer_stub", 0),
        (328, "receive_descriptor", 0), (334, "dos_buffer", 0), (339, "timer_stub", 0),
        (347, "receive_descriptor", 0), (353, "dos_buffer", 0), (363, "timer_stub", 0), (371, "timer_stub", 0),
        (380, "timer_stub", 0), (389, "timer_stub", 0), (410, "ipx_timer", 4), (415, "ipx_timer", 0),
        (463, "local_node", 0), (514, "receive_descriptor", 0), (523, "send_descriptor", 0),
        (532, "receive_head", 0), (542, "receive_tail", 0), (554, "local_node", 0), (566, "local_node", 0),
        (574, "node_to_slot", 0), (580, "local_slot", 0), (591, "receive_header", 0),
        (613, "receive_descriptor", 0), (629, "timer_stub", 0), (635, "dos_buffer", 0),
        (644, "receive_descriptor", 0), (652, "timer_stub", 0), (658, "dos_buffer", 0),
        (668, "receive_descriptor", 0), (677, "buffer_segment", 0), (682, "receive_descriptor", 0),
        (690, "buffer_segment", 0), (700, "receive_descriptor", 0), (708, "receive_descriptor", 0),
        (717, "receive_descriptor", 0), (726, "receive_descriptor", 0), (735, "receive_descriptor", 0),
        (745, "receive_header", 0), (751, "dos_buffer", 0), (756, "receive_descriptor", 0),
        (764, "receive_header", 0), (770, "dos_buffer", 0), (780, "receive_descriptor", 0),
        (789, "buffer_segment", 0), (794, "receive_descriptor", 0), (802, "buffer_segment", 0),
        (812, "receive_descriptor", 0), (820, "receive_descriptor", 0), (829, "receive_descriptor", 0),
        (839, "receive_payload", 0), (845, "dos_buffer", 0), (850, "receive_descriptor", 0),
        (858, "receive_payload", 0), (864, "dos_buffer", 0), (874, "receive_descriptor", 0),
        (883, "buffer_segment", 0), (888, "receive_descriptor", 0), (896, "buffer_segment", 0),
        (906, "receive_descriptor", 0), (914, "receive_descriptor", 0), (923, "receive_descriptor", 0),
        (935, "receive_descriptor", 0))),
    "serial_shutdown": (0x4ae2, 271, (
        (5, "send_head", 0), (10, "send_tail", 0), (28, "serial_stop", 0), (40, "uart", 0),
        (63, "serial_status", 0), (78, "uart", 0), (95, "serial_status", 0), (105, "control_byte", 0),
        (112, "uart", 0), (128, "serial_status", 0), (144, "send_head", 0), (152, "send_buffer", 0),
        (163, "uart", 0), (177, "send_head", 0), (203, "serial_irq", 0), (232, "uart", 0), (244, "uart", 0))),
    "ipx_and_serial_send": (0x4bf1, 758, (
        (18, "send_descriptor", 0), (43, "send_header", 0), (65, "send_descriptor", 0), (81, "send_header", 0),
        (98, "send_header", 0), (106, "network_addresses", 0), (121, "send_header", 0), (130, "send_header", 0),
        (140, "send_header", 0), (149, "send_header", 0), (158, "send_header", 0), (167, "send_header", 0),
        (177, "send_header", 0), (187, "send_header", 0), (201, "node_to_slot", 0),
        (217, "network_addresses", 0), (222, "send_header", 0), (240, "send_descriptor", 0),
        (249, "send_descriptor", 0), (267, "send_descriptor", 0), (276, "send_descriptor", 0),
        (285, "send_descriptor", 0), (294, "send_descriptor", 0), (304, "send_descriptor", 0),
        (314, "send_descriptor", 0), (328, "node_to_slot", 0), (343, "node_addresses", 0),
        (348, "send_descriptor", 0), (366, "send_descriptor", 0), (375, "send_descriptor", 0),
        (384, "send_header", 0), (390, "dos_buffer", 0), (396, "send_descriptor", 0), (404, "send_header", 0),
        (410, "dos_buffer", 0), (419, "send_descriptor", 0), (427, "buffer_segment", 0),
        (433, "send_descriptor", 0), (441, "buffer_segment", 0), (451, "send_descriptor", 0),
        (460, "send_descriptor", 0), (470, "send_descriptor", 0), (479, "send_payload", 0),
        (485, "dos_buffer", 0), (491, "send_descriptor", 0), (499, "send_payload", 0), (505, "dos_buffer", 0),
        (514, "send_descriptor", 0), (522, "buffer_segment", 0), (528, "send_descriptor", 0),
        (536, "buffer_segment", 0), (546, "send_descriptor", 0), (557, "send_descriptor", 0),
        (574, "send_descriptor", 0), (585, "send_descriptor", 0), (626, "send_tail", 0),
        (634, "send_buffer", 0), (642, "send_tail", 0), (661, "send_buffer", 0), (676, "send_tail", 0),
        (685, "send_buffer", 0), (694, "send_tail", 0), (712, "send_buffer", 0), (723, "send_tail", 0),
        (731, "send_buffer", 0), (739, "send_tail", 0))),
    "send_game_packet": (0x5521, 412, (
        (15, "network_mode", 0), (40, "packet_sequence", 0), (46, "network_mode", 0), (60, "send_tail", 0),
        (68, "packet_sequence", 0), (77, "packet_offsets", 0), (88, "packet_sequence", 0),
        (166, "send_tail", 0), (175, "send_buffer", 0), (184, "send_tail", 0), (204, "uart", 0),
        (227, "send_head", 0), (233, "send_tail", 0), (250, "send_buffer", 0), (258, "uart", 0),
        (274, "send_head", 0), (303, "send_descriptor", 0), (321, "send_payload", 0), (327, "local_node", 0),
        (334, "send_payload", 0), (340, "packet_sequence", 0), (353, "send_payload", 0),
        (393, "packet_sequence", 0), (402, "packet_sequence", 0))),
    "prepare_serial_buffers": (0x5cd9, 177, (
        (20, "no_conventional_memory", 0), (39, "receive_buffer", 0), (50, "send_buffer", 0),
        (56, "receive_head", 0), (64, "receive_tail", 0), (72, "send_head", 0), (80, "send_tail", 0),
        (88, "uart", 0), (96, "fifo_depth", 0), (104, "serial_status", 0), (112, "control_byte", 0),
        (120, "last_receive", 0), (128, "serial_tick", 0), (134, "tick", 0), (142, "serial_tick", 0),
        (147, "last_receive", 0), (158, "serial_template", 0))),
    "dos_memory_and_interrupt": (0x5416, 267, (
        (78, "network_regs", 0), (112, "network_regs", 28), (118, "network_regs", 16),
        (124, "network_regs", 24), (133, "network_regs", 20), (138, "dos_buffer", 0), (150, "network_regs", 4),
        (162, "network_regs", 0), (168, "buffer_segment", 0), (174, "network_regs", 36),
        (180, "network_regs", 34), (214, "network_regs", 0), (227, "network_regs", 0),
        (255, "network_regs", 28))),
    "control_packets": (0x5d8a, 373, (
        (48, "network_mode", 0), (82, "local_node", 0), (89, "local_slot", 0), (96, "first_node", 0),
        (103, "network_ready", 0), (123, "first_node", 0), (138, "local_node", 0), (156, "node_head", 0),
        (176, "slot_to_node", 0), (183, "local_node", 0), (200, "slot_to_node", 0), (211, "next_slot", 0),
        (235, "network_mode", 0), (252, "local_node", 0), (259, "local_slot", 0), (268, "first_node", 0))),
    "serial_init_and_ipx_shutdown": (0x489f, 579, (
        (6, "com", 0), (39, "serial_irq", 0), (49, "receive_head", 0), (59, "receive_tail", 0),
        (69, "send_head", 0), (79, "send_tail", 0), (89, "com", 0), (103, "uart", 0), (121, "baud", 0),
        (143, "uart", 0), (171, "baud", 0), (186, "uart", 0), (198, "uart", 0), (210, "uart", 0),
        (227, "uart", 0), (244, "uart", 0), (268, "fifo_depth", 0), (278, "fifo_depth", 0), (286, "uart", 0),
        (301, "fifo_depth", 0), (314, "uart", 0), (337, "uart", 0), (352, "uart", 0), (369, "uart", 0),
        (382, "serial_irq", 0), (422, "uart", 0), (434, "uart", 0), (446, "uart", 0), (455, "uart", 0),
        (467, "uart", 0), (490, "serial_status", 0), (501, "serial_state", 0), (507, "receive_state", 0),
        (550, "ipx_timer", 4), (556, "ipx_timer", 0))),
    "ipx_nodes": (0x5143, 723, (
        (10, "node_head", 0), (27, "slot_to_node", 0), (46, "next_slot", 0), (58, "slot_to_node", 0),
        (86, "node_to_slot", 0), (99, "slot_to_node", 0), (115, "network_ready", 0), (122, "network_ready", 0),
        (140, "node_to_slot", 0), (156, "node_head", 0), (165, "node_to_slot", 0), (173, "next_slot", 0),
        (194, "node_to_slot", 0), (202, "next_slot", 0), (211, "node_head", 0), (219, "slot_to_node", 0),
        (225, "first_node", 0), (230, "node_request", 0), (238, "node_request", 0), (247, "node_request", 0),
        (256, "node_request", 0), (267, "node_reply", 0), (275, "node_reply", 0), (285, "node_reply", 0),
        (292, "node_request", 0), (320, "node_reply", 0), (331, "node_names", 0), (346, "node_request", 0),
        (354, "node_request", 0), (363, "node_request", 0), (372, "node_request", 0), (383, "node_reply", 0),
        (391, "node_reply", 0), (401, "node_reply", 0), (408, "node_request", 0), (436, "node_reply", 0),
        (454, "network_addresses", 0), (476, "network_addresses", 10), (482, "network_addresses", 11),
        (487, "node_request", 0), (505, "node_reply", 0), (511, "node_request", 0), (539, "node_reply", 0),
        (553, "node_addresses", 0), (586, "node_to_slot", 0), (607, "node_to_slot", 0),
        (621, "slot_to_node", 0), (629, "node_head", 0), (636, "network_ready", 0), (648, "next_slot", 0),
        (654, "node_head", 0), (671, "next_slot", 0), (687, "next_slot", 0), (694, "next_slot", 0),
        (711, "next_slot", 0))),
    "load_map_file": (-0x5bc5, 428, (
        (48, "map_version", 0), (66, "map_version", 0), (82, "map_version", 0), (105, "sprite_visibility", 0),
        (119, "wall_visibility", 0), (212, "sector_count", 0), (229, "wall_count", 0), (270, "sectors", 0),
        (295, "sector_count", 0), (313, "walls", 0), (336, "wall_count", 0), (360, "sprites", 0),
        (384, "sprites", 30), (391, "sprites", 28))),
    "save_map_file": (-0x5a19, 408, (
        (52, "map_version", 0), (144, "sector_count", 0), (161, "wall_count", 0), (190, "status_heads", 0),
        (206, "next_status", 0), (252, "sectors", 0), (275, "sector_count", 0), (292, "walls", 0),
        (315, "wall_count", 0), (330, "status_heads", 0), (353, "sprites", 0), (376, "next_status", 0))),
    "load_map": (None, 490, (
        (15, "map_offsets", 0), (20, "map_file", 0), (37, "map_version", 0), (57, "map_file", 0),
        (62, "map_version", 0), (87, "sprite_visibility", 0), (104, "wall_visibility", 0), (122, "map_file", 0),
        (145, "map_file", 0), (168, "map_file", 0), (191, "map_file", 0), (216, "map_file", 0),
        (241, "map_file", 0), (246, "sector_count", 0), (267, "map_file", 0), (272, "wall_count", 0),
        (293, "map_file", 0), (320, "map_file", 0), (330, "sectors", 0), (353, "sector_count", 0),
        (367, "map_file", 0), (377, "walls", 0), (400, "wall_count", 0), (414, "map_file", 0),
        (430, "sprites", 0), (454, "sprites", 30), (461, "sprites", 28))),
    "engine_shutdown": (-0x4830, 253, (
        (6, "network_ready", 0), (15, "network_mode", 0), (36, "network_mode", 0),
        (50, "input_device", 0), (60, "input_ready", 0), (75, "saved_timer", 4), (81, "saved_timer", 0),
        (98, "saved_keyboard", 4), (104, "saved_keyboard", 0), (142, "saved_divide", 4),
        (148, "saved_divide", 0), (199, "archive_handle", 0), (217, "translucency", 0), (234, "cache_base", 0))),
    "set_vesa_mode": (0x73b4, 272, (
        (61, "real_mode_registers", 0), (79, "real_mode_registers", 28), (91, "real_mode_registers", 24),
        (98, "real_mode_registers", 34), (106, "real_mode_registers", 0), (137, "real_mode_registers", 0),
        (150, "real_mode_registers", 0), (173, "real_mode_registers", 28),
        (225, "vesa_bank_shift", 0), (240, "vesa_bank_shift", 0))),
    "setup_copy_display": (0x74c4, 300, ((24, "video_mode_error", 0),)),
    "angle_and_sqrt": (-0x34ab, 352, (
        (156, "radar_angle", 320), (192, "radar_angle", 0), (252, "sqrt_table", 0), (275, "sqrt_table", 0))),
    "initialize_engine_tables": (-0x5881, 254, (
        (5, "tables_ready", 0), (31, "sqrt_table", 0), (55, "tables_filename", 0), (75, "sine", 0),
        (92, "table_block", 0), (109, "radar_angle", 0), (126, "font", 0), (143, "small_font", 0),
        (175, "setup_filename", 0), (195, "setup", 0), (212, "setup_extra", 0), (234, "view_width", 0),
        (245, "tables_ready", 0))),
    "draw_translucent_pass": (-0x5cc3, 254, (
        (11, "texture_tile", 0), (20, "tile_widths", 0), (34, "tile_heights", 0), (47, "setup", 0),
        (60, "view_frame_offset", 0), (91, "view_frame_offset", 0), (152, "clip_upper", 0),
        (159, "clip_lower", 0), (220, "clip_upper", 0), (227, "clip_lower", 0))),
    "load_palette": (-0x5783, 467, (
        (7, "palette_loaded", 0), (29, "palette_filename", 0), (67, "shade_count", 0),
        (87, "shade_count", 0), (100, "shade_count", 0), (106, "translucency_enabled", 0),
        (126, "translucency", 0), (141, "translucency_enabled", 0), (150, "cache_size", 0),
        (167, "cache_size", 0), (179, "cache_size", 0), (184, "cache_base", 0),
        (191, "translucency", 0), (200, "shade_count", 0), (207, "rgb_palette", 0),
        (224, "shade_count", 0), (237, "shade_tables", 0), (253, "shade_count", 0),
        (262, "cache_size", 0), (270, "cache_size", 0), (275, "cache_base", 0),
        (282, "shade_tables", 0), (289, "current_palette", 0), (294, "shade_tables", 0),
        (306, "shade_count", 0), (314, "current_palette", 0), (321, "shade_tables", 0),
        (334, "translucency_enabled", 0), (359, "translucency", 0), (387, "translucency", 0),
        (432, "translucency", 0), (457, "palette_loaded", 0))),
    "remap_palette": (0x7305, 175, (
        (11, "palette_loaded", 0), (29, "shade_tables", 0), (39, "shade_count", 0),
        (53, "shade_tables", 0), (69, "shade_count", 0), (78, "cache_size", 0),
        (86, "cache_size", 0), (91, "cache_base", 0), (99, "shade_tables", 0),
        (117, "shade_tables", 0), (124, "shade_tables", 0), (153, "shade_count", 0))),
    "setup_effect_palette": (0x7715, 308, (
        (82, "effect_remap", 0), (97, "effect_remap", 0), (121, "rgb_palette", 1),
        (129, "rgb_palette", 0), (139, "rgb_palette", 2), (149, "shade_tables", 56),
        (218, "rgb_palette", 1), (226, "rgb_palette", 0), (236, "rgb_palette", 2), (246, "shade_tables", 60))),
    "install_serial_vectors": (0x5b60, 255, (
        (15, "serial_irq", 0), (62, "dos_segment", 0), (71, "dos_offset", 0), (83, "serial_irq", 0),
        (113, "dpmi_segment", 0), (125, "dpmi_offset", 0), (143, "serial_irq", 0), (203, "serial_irq", 0))),
    "restore_serial_vectors": (0x5c5f, 122, (
        (13, "serial_irq", 0), (23, "dos_offset", 0), (33, "dos_segment", 0), (75, "serial_irq", 0),
        (84, "dpmi_segment", 0), (93, "dpmi_offset", 0))),
    "initialize_art": (-0x40c4, 743, (
        (21, "tile_length", 0), (39, "archive_name", 0), (59, "tile_widths", 0), (67, "tile_heights", 0),
        (76, "tile_flags", 0), (90, "total_tile_bytes", 0), (96, "archive_number", 0),
        (102, "archive_number", 0), (132, "archive_name", 7), (157, "archive_name", 6),
        (192, "archive_name", 5), (207, "archive_name", 0), (236, "art_version", 0), (252, "art_version", 0),
        (272, "tile_count", 0), (290, "first_tile", 0), (309, "last_tile", 0),
        (329, "last_tile", 0), (335, "first_tile", 0), (350, "tile_widths", 0),
        (363, "last_tile", 0), (369, "first_tile", 0), (380, "first_tile", 0), (388, "tile_heights", 0),
        (401, "last_tile", 0), (407, "first_tile", 0), (426, "tile_flags", 0),
        (439, "last_tile", 0), (445, "first_tile", 0), (458, "first_tile", 0), (469, "tile_archive", 0),
        (478, "tile_file_offset", 0), (486, "tile_widths", 0), (494, "tile_heights", 0),
        (504, "tile_length", 0), (514, "total_tile_bytes", 0), (529, "last_tile", 0),
        (545, "archive_number", 0), (555, "archive_number", 0), (566, "total_tile_bytes", 0),
        (571, "cache_size", 0), (576, "cache_size", 0), (586, "cache_base", 0), (596, "cache_size", 0),
        (628, "tile_widths", 0), (651, "tile_log_size", 0), (675, "tile_heights", 0),
        (701, "tile_log_size", 0), (720, "archive_handle", 0), (726, "open_archive", 0))),
    "tile_cache": (-0x4489, 685, CACHE_SITES),
    "load_tile": (-0x41dc, 280, (
        (17, "tile_length", 0), (30, "tile_cache", 0), (43, "diagnostic_stage", 0),
        (49, "diagnostic_stage", 0), (59, "tile_archive", 0), (71, "open_archive", 0),
        (83, "archive_handle", 0), (101, "open_archive", 0), (124, "archive_name", 7),
        (149, "archive_name", 6), (184, "archive_name", 5), (199, "archive_name", 0),
        (212, "archive_handle", 0), (229, "tile_file_offset", 0), (234, "archive_handle", 0),
        (248, "tile_cache", 0), (255, "tile_length", 0), (260, "archive_handle", 0),
        (271, "diagnostic_stage", 0))),
    "sector_and_input": (0x270d, 423, (
        (24, "sector_count", 0), (59, "sectors", 0), (66, "sectors", 2), (91, "walls", 20),
        (162, "sector_count", 0), (223, "sine", 0), (271, "sine", 0), (316, "sine", 0), (346, "sine", 0))),
    "drag_point": (0x164e, 234, (
        (15, "walls", 0), (21, "walls", 4), (41, "walls", 22), (68, "walls", 22),
        (90, "walls", 22), (102, "walls", 0), (108, "walls", 4), (136, "walls", 8),
        (148, "walls", 0), (154, "walls", 4), (199, "walls", 8))),
    "tile_copy": (-0x334b, 318, (
        (13, "tile_widths", 0), (25, "tile_heights", 0), (41, "tile_widths", 0), (53, "tile_heights", 0),
        (109, "tile_cache", 0), (133, "tile_cache", 0), (223, "tile_cache", 0), (239, "tile_cache", 0))),
    "sprite_movement": (-0x204, 372, (
        (26, "sprites", 0), (32, "sprites", 4), (38, "sprites", 8), (45, "sprites", 28),
        (79, "sprites", 28), (128, "sprites", 28), (138, "sprites", 8), (149, "sprites", 16),
        (157, "tile_heights", 0), (169, "sprites", 15), (225, "sprites", 0), (256, "sprites", 28),
        (301, "sprites", 8), (321, "sectors", 8), (329, "sectors", 20), (337, "sprites", 8))),
    "animation_register": (0x49f, 153, (
        (14, "animation_count", 0), (23, "animation_pointers", 0), (55, "animation_count", 0),
        (85, "animation_pointers", 0), (98, "animation_count", 0), (107, "animation_pointers", 0),
        (114, "animation_goals", 0), (121, "animation_speeds", 0), (126, "animation_count", 0),
        (139, "animation_count", 0), (144, "animation_count", 0))),
    "animation_advance": (-0x9fdc, 182, (
        (10, "animation_count", 0), (26, "animation_pointers", 0), (34, "animation_goals", 0),
        (42, "animation_speeds", 0), (53, "animation_goals", 0), (70, "animation_goals", 0),
        (80, "animation_speeds", 0), (102, "animation_pointers", 0), (110, "animation_goals", 0),
        (118, "animation_count", 0), (125, "animation_count", 0), (132, "animation_pointers", 0),
        (138, "animation_pointers", 0), (145, "animation_goals", 0), (151, "animation_goals", 0),
        (158, "animation_speeds", 0), (164, "animation_speeds", 0))),
    "init_packet_checksum": (0x5ac5, 87, ((69, "packet_checksum_table", 0),)),
    "neighbor_height": (0x538, 195, (
        (44, "sectors", 0), (51, "sectors", 2), (75, "walls", 20), (97, "walls", 20),
        (106, "sectors", 20), (141, "walls", 20), (150, "sectors", 8), (175, "walls", 20))),
    "tile_animation_offset": (-0x90, 144, ((15, "tile_flags", 0), (27, "animation_tick", 0),
                                           (35, "tile_flags", 0), (48, "tile_flags", 0))),
    "packet_checksum": (0x5b1c, 68, ((44, "packet_checksum_table", 0),)),
    "point_in_sector": (-0x358b, 224, (
        (19, "sector_count", 0), (51, "sectors", 0), (58, "sectors", 2),
        (83, "walls", 0), (90, "walls", 8), (99, "walls", 0),
        (120, "walls", 4), (127, "walls", 8), (136, "walls", 4))),
}

ENGINE_PROFILE_LABELS = b"".join(name.ljust(19, b" ") + b"\0" for name in (
    b"Game code", b"Room calculations", b"Sorting", b"Hline calculations", b"Vline calculations",
    b"Hline drawing", b"Vline drawing", b"Mask calc/draw", b"Screen copying", b"Disk access"))

# Stored PCX defaults from engine_data. The VGA low-intensity brown
# uses half green. The upper eight colors add one intensity step.
PCX_HEADER = (struct.pack("<4B2H4H", 10, 5, 1, 8, 0, 0, 319, 199, 320, 200)
              + bytes(shade * 8 for shade in range(16) for _ in range(3))
              + struct.pack("<HH", 0x100, 320) + bytes(60))
PLANAR_PALETTE = bytes(21 if color == 6 and bit == 2 else
                       21 * (color >> 3) + (42 if color & bit else 0)
                       for color in range(16) for bit in (4, 2, 1))

# Anchor, displacement, byte length, LE target width, independent instruction or stored data.
ENGINE_STATE = {
    "hit_lines": ("SECTOR_QUEUE", 0xe68, 8, 4, "clip_move", 841, 659, b"\x66\x89\x14\x45"),
    "clip_objects": ("SECTOR_QUEUE", -0x2400, 1024, 4, "clip_build", 2274, 973, b"\x66\x89\x14\x6d"),
    "queue_count": ("SECTOR_COUNT", -0x2c, 2, 4, "clip_build", 2274, 178, b"\x66\xc7\x05"),
    "clip_count": ("SECTOR_COUNT", -0x22, 2, 4, "clip_build", 2274, 15, b"\x66\x89\x15"),
    "clip_x1": ("SECTOR_QUEUE", -0x2000, 2048, 4, "clip_build", 2274, 931, b"\x89\x14\xad"),
    "clip_x2": ("SECTOR_QUEUE", -0x1800, 2048, 4, "clip_build", 2274, 945, b"\x89\x1c\xad"),
    "clip_y1": ("SECTOR_QUEUE", -0x1000, 2048, 4, "clip_build", 2274, 938, b"\x89\x04\xad"),
    "clip_y2": ("SECTOR_QUEUE", -0x0800, 2048, 4, "clip_build", 2274, 952, b"\x89\x34\xad"),
    "scan_left": ("MAP_VERSION", -0xb3bdc, 16384, 4, "draw_masked_pass", 847, 444, b"\x3b\x90"),
    "scan_right": ("MAP_VERSION", -0xafbdc, 16384, 4, "draw_masked_pass", 847, 452, b"\x3b\x90"),
    "scan_left_x": ("MAP_VERSION", -0x9b3dc, 16384, 4, "draw_masked_wall", 1708, 185, b"\x8b\x04\xbd"),
    "scan_right_x": ("MAP_VERSION", -0x973dc, 16384, 4, "draw_masked_wall", 1708, 287, b"\x2b\x04\xbd"),
    "scan_left_z": ("MAP_VERSION", -0x913dc, 16384, 4, "draw_masked_wall", 1708, 163, b"\x8b\x04\xbd"),
    "scan_right_z": ("MAP_VERSION", -0x8d3dc, 16384, 4, "draw_masked_wall", 1708, 254, b"\x8b\x04\xbd"),
    "scan_left_depth": ("MAP_VERSION", -0xa7bdc, 16384, 4, "draw_masked_wall", 1708, 632, b"\x8b\x0c\xbd"),
    "scan_right_depth": ("MAP_VERSION", -0xa3bdc, 16384, 4, "draw_masked_wall", 1708, 653, b"\x8b\x34\xbd"),
    "scan_sector": ("MAP_VERSION", -0x933dc, 8192, 4, "draw_masked_wall", 1708, 36, b"\x0f\xbf\x04\x7d"),
    "sector_stack": ("MAP_VERSION", -0xd3edc, 512, 4, "wall_visibility", 1481, 25, b"\x66\xa3"),
    "sector_stack_count": ("MAP_VERSION", 0x10d8, 2, 4, "wall_visibility", 1481, 32, b"\x66\xc7\x05"),
    "view_x": ("MAP_VERSION", -0x52c, 4, 4, "draw_flat_planes", 2148, 357, b"\x2b\x05"),
    "view_y": ("MAP_VERSION", -0x55c, 4, 4, "draw_flat_planes", 2148, 373, b"\x2b\x05"),
    "view_angle": ("MAP_VERSION", 0x10da, 2, 4, "draw_wall_group", 3664, 2118, b"\x0f\xbf\x15"),
    "view_sector": ("MAP_VERSION", -0x534, 4, 4, "draw_rooms", 939, 54, b"\xa3"),
    "view_cos": ("MAP_VERSION", -0x560, 4, 4, "draw_height_column", 2024, 366, b"\x8b\x15"),
    "view_sin": ("MAP_VERSION", -0x564, 4, 4, "draw_height_column", 2024, 379, b"\x8b\x15"),
    "unscaled_horizon": ("MAP_VERSION", -0x544, 4, 4, "project_wall_rows", 1890, 21, b"\x8b\x15"),
    "pan_step": ("MAP_VERSION", -0x59c, 4, 4, "timer", 626, 112, b"\x8b\x1d"),
    "pan_distance": ("MAP_VERSION", -0x598, 4, 4, "engine_display_init", 1386, 1363, b"\xc7\x05"),
    "visited_sectors": ("MAP_VERSION", -0xc3cdc, 1024, 4, "draw_portal_walls", 3258, 3146, b"\x80\xb8"),
    "column_depth": ("MAP_VERSION", -0xb9adc, 1280, 4, "draw_masked_wall", 1708, 809, b"\x05"),
    "open_columns": ("MAP_VERSION", 0x10c2, 2, 4, "draw_portal_walls", 3258, 507, b"\x66\xff\x0d"),
    "scan_count": ("MAP_VERSION", 0x10b6, 2, 4, "project_wall_span", 1028, 527, b"\x0f\xbf\x05"),
    "wall_group_count": ("MAP_VERSION", 0x10c4, 2, 4, "wall_visibility", 1481, 178, b"\x66\x8b\x0d"),
    "masked_scan_count": ("MAP_VERSION", 0x10e0, 2, 4, "draw_masked_pass", 847, 281, b"\x66\x8b\x15"),
    "occlusion_count": ("MAP_VERSION", 0x10e2, 2, 4, "draw_masked_wall", 1708, 1503, b"\x0f\xbf\x05"),
    "saved_clip_count": ("MAP_VERSION", 0x10e4, 2, 4, "draw_portal_walls", 3258, 744, b"\x0f\xbf\x05"),
    "visible_sprite_count": ("MAP_VERSION", 0x24, 4, 4, "draw_masked_pass", 847, 11, b"\x8b\x3d"),
    "record_walls": ("MAP_VERSION", 0x1113, 1, 4, "engine_display_init", 1386, 282, b"\x88\x35"),
    "group_first": ("MAP_VERSION", -0x9f3dc, 8192, 4, "draw_portal_walls", 3258, 16, b"\x66\x8b\x34\x75"),
    "scan_wall": ("MAP_VERSION", -0x853dc, 8192, 4, "draw_masked_pass", 847, 309, b"\x0f\xbf\x14\x6d"),
    "next_scan": ("MAP_VERSION", -0x9d3dc, 8192, 4, "draw_portal_walls", 3258, 3234, b"\x66\x8b\x34\x75"),
    "group_last": ("MAP_VERSION", -0xa9bdc, 8192, 4, "draw_wall_group", 3664, 1558, b"\x0f\xbf\x14\x45"),
    "requested_mode": ("MAP_VERSION", -0x594, 4, 4, "engine_display_init", 1386, 1340, b"\xa3"),
    "copy_flags": ("MAP_VERSION", -0x580, 4, 4, "timer", 626, 103, b"\xa1"),
    "copy_phase": ("MAP_VERSION", -0x584, 4, 4, "present_frame", 682, 141, b"\xa1"),
    "copy_page": ("MAP_VERSION", -0x588, 4, 4, "draw_rooms", 939, 264, b"\x83\x3d"),
    "current_bank": ("MODE_HEIGHT", -7, 1, 2, "engine_data", 976, 212, b"\0"),
    "input_state": ("MAP_VERSION", -0x507d4, 256, 4, "interrupts", 410, 393, b"\x88\x9c\x02"),
    "turn_axis": ("MAP_VERSION", 0x34, 4, 4, "keyboard_axes", 507, 39, b"\xa1"),
    "strafe_axis": ("MAP_VERSION", 0x38, 4, 4, "keyboard_axes", 507, 136, b"\x8b\x15"),
    "forward_axis": ("MAP_VERSION", 0x3c, 4, 4, "keyboard_axes", 507, 228, b"\x8b\x2d"),
    "planar_height": ("MAP_VERSION", -0x5a4, 4, 4, "draw_automap", 3112, 825, b"\x8b\x15"),
    "mode_change": ("MODE_HEIGHT", -0x5, 4, 2, "engine_data", 976, 214, b"\x00\x00\x00\x00"),
    "view_angles": ("MAP_VERSION", -0x7315c, 640, 4, "draw_wall_group", 3664, 3288, b"\x0f\xbf\x14\x75"),
    "view_left": ("MAP_VERSION", -0x520, 4, 4, "engine_display_init", 1386, 65, b"\x89\x15"),
    "view_top": ("MAP_VERSION", -0x50c, 4, 4, "engine_display_init", 1386, 71, b"\x89\x15"),
    "view_right": ("MAP_VERSION", -0x51c, 4, 4, "engine_display_init", 1386, 77, b"\xc7\x05"),
    "view_bottom": ("MAP_VERSION", -0x508, 4, 4, "engine_display_init", 1386, 87, b"\xc7\x05"),
    "width_ratio": ("MAP_VERSION", -0x510, 4, 4, "draw_wall_group", 3664, 277, b"\x8b\x1d"),
    "inverse_width_ratio": ("MAP_VERSION", -0x514, 4, 4, "draw_wall_group", 3664, 3101, b"\x8b\x1d"),
    "view_left_copy": ("MAP_VERSION", -0x524, 4, 4, "engine_display_init", 1386, 124, b"\x89\x15"),
    "initial_upper": ("MAP_VERSION", -0x51cd4, 1280, 4, "draw_rooms", 939, 463, b"\xbe"),
    "initial_lower": ("MAP_VERSION", -0x521d4, 1280, 4, "draw_rooms", 939, 481, b"\xbe"),
    "projected_depth": ("MAP_VERSION", -0xbeedc, 16384, 4, "wall_visibility", 1481, 558, b"\x89\x2c\x85"),
    "projected_x": ("MAP_VERSION", -0xc2edc, 16384, 4, "wall_visibility", 1481, 551, b"\x89\x14\x85"),
    "projected_sprite": ("MAP_VERSION", -0x571d4, 8192, 4, "wall_visibility", 1481, 593, b"\x66\x89\x34\x45"),
    "projected_tile": ("MAP_VERSION", -0x541d4, 8192, 4, "wall_visibility", 1481, 573, b"\x66\x89\x14\x45"),
    "view_z": ("MAP_VERSION", -0x558, 4, 4, "draw_rooms", 939, 29, b"\x89\x1d"),
    "view_center_y": ("MAP_VERSION", -0x530, 4, 4, "draw_rooms", 939, 154, b"\xa3"),
    "engine_seed": ("MAP_VERSION", 0x30, 4, 4, "screen_text_and_projection", 535, 506, b"\x8b\x15"),
    "sector_queue": ("SECTOR_QUEUE", 0, 1024, 4, "hit_scan", 1632, 87, b"\x66\x89\x0d"),
    "video_offset": ("MAP_VERSION", -0x5a0, 4, 4, "present_frame", 682, 667, b"\xa3"),
    "video_page": ("MAP_VERSION", -0x57c, 4, 4, "draw_wall_columns", 2801, 1337, b"\x8b\x15"),
    "linear_framebuffer": ("MAP_VERSION", -0x5a8, 4, 4, "draw_wall_columns", 2801, 1386, b"\x03\x05"),
    "mode_height": ("MODE_HEIGHT", 0, 4, 2, "engine_data", 976, 219, b"\x00\x00\x00\x00"),
    "capture_number": ("MAP_VERSION", 0x10c8, 2, 4, "engine_display_init", 1386, 1034, b"\x66\x89\x3d"),
    "capture_name": ("CAPTURE_NAME", 0, 13, 2, "shared_data", 4008, 157, b"capturxx.pcx\0"),
    "pcx_header": ("MODE_HEIGHT", 0x9, 128, 2, "engine_data", 976, 228, PCX_HEADER),
    "planar_palette": ("MODE_HEIGHT", 0x89, 48, 2, "engine_data", 976, 356, PLANAR_PALETTE),
    "receive_length": ("MAP_VERSION", -0x658, 4, 4, "engine_display_init", 1386, 1001, b"\xa3"),
    "uart_reason": ("MAP_VERSION", -0x664, 4, 4, "communications_interrupts", 604, 256, b"\xa3"),
    "receive_copy_index": ("MAP_VERSION", -0x6c0, 4, 4, "communications_interrupts", 604, 133, b"\x89\x15"),
    "transmit_budget": ("MAP_VERSION", -0x684, 4, 4, "communications_interrupts", 604, 282, b"\xa3"),
    "profile_counts": ("MAP_VERSION", -0xd7174, 40, 4, "timer", 626, 303, b"\xff\x04\x85"),
    "frame_count": ("MAP_VERSION", 0x40, 4, 4, "present_frame", 682, 673, b"\xff\x05"),
    "profile_format": ("ROW_FORMAT", 0, 74, 2, "shared_data", 4008, 83, b"%d - %2d.%1d%1d%% - %s\0(%3d.%1d%1dms) \0\xdb\0\xdd\0\n\0%d.%1d%1d frames per second\n\0"),
    "profile_labels": ("ENGINE_LABELS", 0, 200, 2, "engine_data", 976, 0, ENGINE_PROFILE_LABELS),
    "serial_stop": ("MAP_VERSION", -0x507b8, 1, 4, "serial_shutdown", 271, 28, b"\x80\x3d"),
    "ipx_allocation_error": ("ALLOC_FAILURE", 0, 31, 2, "shared_data", 4008, 233, b"Can't allocate memory for IPX\n\0"),
    "packet_sequence": ("MAP_VERSION", -0x64c, 4, 4, "engine_display_init", 1386, 695, b"\x89\x2d"),
    "send_payload": ("MAP_VERSION", -0x6cc, 4, 4, "ipx_init", 968, 161, b"\xa3"),
    "send_descriptor": ("MAP_VERSION", -0x6bc, 4, 4, "ipx_init", 968, 103, b"\xa3"),
    "packet_offsets": ("MAP_VERSION", -0xe244c, 256, 2, "receive_game_packet", 1032, 236, b"\x66\x8b\x0c\x85"),
    "send_header": ("MAP_VERSION", -0x6c8, 4, 4, "ipx_init", 968, 131, b"\xa3"),
    "receive_descriptor": ("MAP_VERSION", -0x6b8, 4, 4, "ipx_init", 968, 95, b"\xa3"),
    "receive_payload": ("MAP_VERSION", -0x6d4, 4, 4, "communications_interrupts", 604, 141, b"\x8b\x15"),
    "timer_stub": ("MAP_VERSION", -0x6c4, 4, 4, "ipx_init", 968, 206, b"\xa3"),
    "receive_header": ("MAP_VERSION", -0x6d0, 4, 4, "communications_interrupts", 604, 29, b"\xa1"),
    "no_conventional_memory": ("ALLOCATION_ERROR", 0, 37, 2, "shared_data", 4008, 274, b"Can't allocate conventional memory.\n\0"),
    "serial_template": ("SERIAL_TEMPLATE", 0, 384, 2, "engine_data", 976, 545, b""),
    "receive_buffer": ("MAP_VERSION", -0x674, 4, 4, "receive_game_packet", 1032, 90, b"\x8b\x1d"),
    "send_buffer": ("MAP_VERSION", -0x678, 4, 4, "receive_game_packet", 1032, 318, b"\xa1"),
    "receive_head": ("MAP_VERSION", -0x67c, 4, 4, "receive_game_packet", 1032, 63, b"\xa1"),
    "receive_tail": ("MAP_VERSION", -0x65c, 4, 4, "receive_game_packet", 1032, 69, b"\x8b\x15"),
    "send_head": ("MAP_VERSION", -0x680, 4, 4, "receive_game_packet", 1032, 310, b"\xa1"),
    "send_tail": ("MAP_VERSION", -0x660, 4, 4, "send_game_packet", 412, 60, b"\xa1"),
    "uart": ("MAP_VERSION", -0x650, 4, 4, "receive_game_packet", 1032, 287, b"\xa1"),
    "fifo_depth": ("MAP_VERSION", -0x68c, 4, 4, "communications_interrupts", 604, 543, b"\xa1"),
    "serial_status": ("MAP_VERSION", -0x690, 4, 4, "receive_game_packet", 1032, 447, b"\xa1"),
    "control_byte": ("MAP_VERSION", -0x688, 4, 4, "receive_game_packet", 1032, 492, b"\xa1"),
    "last_receive": ("MAP_VERSION", 0x14, 4, 4, "communications_interrupts", 604, 519, b"\x8b\x15"),
    "serial_tick": ("MAP_VERSION", 0x18, 4, 4, "communications_interrupts", 604, 513, b"\xa1"),
    "tick": ("MAP_VERSION", 0x44, 4, 4, "communications_interrupts", 604, 22, b"\x8b\x15"),
    "dos_buffer": ("MAP_VERSION", -0x6a8, 4, 4, "ipx_init", 968, 55, b"\xa3"),
    "buffer_segment": ("MAP_VERSION", -0x6ac, 4, 4, "ipx_init", 968, 85, b"\xa3"),
    "network_regs": ("MAP_VERSION", 0x1116, 50, 4, "dos_memory_and_interrupt", 267, 78, b"\xb8"),
    "com": ("MAP_VERSION", -0x654, 4, 4, "engine_display_init", 1386, 838, b"\xa3"),
    "baud": ("MAP_VERSION", -0x694, 4, 4, "engine_display_init", 1386, 915, b"\xc7\x05"),
    "serial_state": ("MAP_VERSION", -0x698, 4, 4, "receive_game_packet", 1032, 128, b"\xff\x05"),
    "receive_state": ("MAP_VERSION", -0x668, 4, 4, "receive_game_packet", 1032, 442, b"\x89\x1d"),
    "ipx_timer": ("MAP_VERSION", 0x60, 6, 4, "ipx_init", 968, 415, b"\xa3"),
    "local_slot": ("MAP_VERSION", 0x10e6, 2, 4, "ipx_init", 968, 580, b"\x66\xa3"),
    "local_node": ("MAP_VERSION", 0x10ec, 2, 4, "ipx_init", 968, 463, b"\x66\xa3"),
    "first_node": ("MAP_VERSION", 0x10ee, 2, 4, "ipx_nodes", 723, 225, b"\x66\xa3"),
    "node_head": ("MAP_VERSION", 0x10ea, 2, 4, "engine_display_init", 1386, 789, b"\x66\x89\x15"),
    "slot_to_node": ("MAP_VERSION", -0x689f4, 34, 4, "engine_display_init", 1386, 796, b"\x66\x89\x15"),
    "next_slot": ("MAP_VERSION", -0x68e14, 32, 4, "engine_display_init", 1386, 803, b"\x66\x89\x1d"),
    "node_to_slot": ("MAP_VERSION", -0x68edc, 200, 4, "engine_display_init", 1386, 740, b"\x66\x89\x1c\x4d"),
    "node_request": ("MAP_VERSION", -0x6b0, 4, 4, "ipx_init", 968, 176, b"\xa3"),
    "node_reply": ("MAP_VERSION", -0x6b4, 4, 4, "ipx_init", 968, 191, b"\xa3"),
    "node_addresses": ("MAP_VERSION", -0xe256c, 96, 2, "ipx_and_serial_send", 758, 343, b"\x81\xc2"),
    "network_addresses": ("MAP_VERSION", -0xe250c, 192, 2, "ipx_and_serial_send", 758, 106, b"\xba"),
    "node_names": ("MAP_VERSION", -0xe288c, 800, 2, "ipx_and_serial_send", 758, 343, b"\x81\xc2"),
    "map_version": ("MAP_VERSION", 0, 4, 4, "load_map", 490, 37, b"\xc7\x05"),
    "wall_count": ("MAP_VERSION", 0x10f4, 2, 4, "load_map", 490, 400, b"\x0f\xbf\x05"),
    "sprite_visibility": ("MAP_VERSION", -0x68df4, 512, 4, "load_map", 490, 87, b"\xb8"),
    "wall_visibility": ("MAP_VERSION", -0x68bf4, 512, 4, "load_map", 490, 104, b"\xb8"),
    "map_file": ("MAP_FILE", 0, 4, 2, "main_resources", 238, 100, b"\xa3"),
    "map_offsets": ("MAP_OFFSETS", 0, 34 * 4, 2, "main_resources", 238, 126, b"\xb8"),
    "network_ready": ("MAP_VERSION", 0x10e8, 2, 4, "engine_display_init", 1386, 1013, b"\x66\x89\x35"),
    "network_mode": ("MAP_VERSION", 0x1092, 1, 4, "engine_display_init", 1386, 833, b"\xa0"),
    "input_device": ("MAP_VERSION", 0x1091, 1, 4, "engine_display_init", 1386, 361, b"\xa0"),
    "input_ready": ("MAP_VERSION", 0x10f2, 2, 4, "engine_display_init", 1386, 424, b"\x66\xc7\x05"),
    "saved_timer": ("MAP_VERSION", 0x5a, 6, 4, "engine_display_init", 1386, 603, b"\xa3"),
    "saved_keyboard": ("MAP_VERSION", 0x54, 6, 4, "engine_display_init", 1386, 546, b"\xa3"),
    "saved_divide": ("MAP_VERSION", 0x4e, 6, 4, "engine_display_init", 1386, 500, b"\xa3"),
    "real_mode_registers": ("MAP_VERSION", 0x1148, 50, 4, "set_vesa_mode", 272, 61, b"\xb8"),
    "vesa_bank_shift": ("MAP_VERSION", 0x110d, 1, 4, "copy_display_buffer", 161, 21, b"\x8a\x0d"),
    "video_mode_error": ("VIDEO_MODE_ERROR", 0, 16, 2, "shared_data", 4008, 311, b"Vesa not found\n\0"),
    "radar_angle": ("MAP_VERSION", -0x833dc, 320 * 2, 4, "initialize_engine_tables", 254, 109, b"\xba"),
    "sqrt_table": ("MAP_VERSION", -0x8315c, 2048 * 4, 4, "project_wall_span", 1028, 193, b"\x8b\x04\x85"),
    "tables_ready": ("CACHE_BASE", 18, 1, 2, "initialize_engine_tables", 254, 5, b"\x80\x3d"),
    "tables_filename": ("TABLES_FILE", 0, 11, 2, "shared_data", 4008, 0, b"tables.dat\0"),
    "setup_filename": ("TABLES_FILE", 11, 10, 2, "shared_data", 4008, 11, b"setup.dat\0"),
    "table_block": ("MAP_VERSION", -0x8115c, 4096, 4, "initialize_engine_tables", 254, 92, b"\xba"),
    "font": ("MAP_VERSION", -0x9f7dc, 1024, 4, "draw_planar_text", 807, 84, b"\xc7\x44\x24\x1c"),
    "small_font": ("MAP_VERSION", -0x9fbdc, 1024, 4, "draw_planar_text", 807, 66, b"\xc7\x44\x24\x1c"),
    "setup": ("MAP_VERSION", 0x108e, 6, 4, "draw_flat_planes", 2148, 654, b"\x80\x3d"),
    "setup_extra": ("MAP_VERSION", 0x10f8, 17, 4, "keyboard_axes", 507, 213, b"\xa0"),
    "view_width": ("MAP_VERSION", -0x528, 4, 4, "draw_wall_group", 3664, 582, b"\xa1"),
    "texture_tile": ("MAP_VERSION", 0x10de, 2, 4, "draw_portal_walls", 3258, 1094, b"\x0f\xbf\x05"),
    "view_frame_offset": ("MAP_VERSION", -0x518, 4, 4, "draw_wall_columns", 2801, 2310, b"\x8b\x1d"),
    "clip_upper": ("MAP_VERSION", -0xc33dc, 320 * 4, 4, "draw_rooms", 939, 468, b"\xbf"),
    "clip_lower": ("MAP_VERSION", -0xc38dc, 320 * 4, 4, "draw_rooms", 939, 486, b"\xbf"),
    "palette_filename": ("PALETTE_FILENAME", 0, 12, 2, "shared_data", 4008, 21, b"palette.dat\0"),
    "palette_loaded": ("MAP_VERSION", 0x110c, 1, 4, "engine_display_init", 1386, 153, b"\x88\x15"),
    "shade_count": ("MAP_VERSION", 0x10f0, 2, 4, "draw_wall_columns", 2801, 2557, b"\x0f\xbf\x15"),
    "shade_tables": ("MAP_VERSION", -0xd4324, 16 * 4, 4, "draw_wall_columns", 2801, 2580, b"\x8b\x14\x95"),
    "rgb_palette": ("MAP_VERSION", -0xd4624, 768, 4, "setup_display", 676, 188, b"\x8a\x83"),
    "effect_remap": ("MAP_VERSION", -0x6eedc, 4096, 4, "draw_rooms", 939, 730, b"\x80\xbb"),
    "current_palette": ("MAP_VERSION", -0x538, 4, 4, "draw_rooms", 939, 336, b"\xc7\x05"),
    "translucency": ("CACHE_BASE", 0x17, 4, 2, "engine_shutdown", 253, 217, b"\x8b\x1d"),
    "translucency_enabled": ("CACHE_BASE", 0x1b, 1, 2, "draw_translucent_column", 550, 451, b"\x80\x3d"),
    "serial_irq": ("MAP_VERSION", -0x69c, 4, 4, "serial_init_and_ipx_shutdown", 579, 39, b"\xa3"),
    "dos_segment": ("MAP_VERSION", -0x66c, 4, 4, "restore_serial_vectors", 122, 33, b"\x66\xa1"),
    "dos_offset": ("MAP_VERSION", -0x6a4, 4, 4, "restore_serial_vectors", 122, 23, b"\xa1"),
    "dpmi_segment": ("MAP_VERSION", -0x670, 4, 4, "restore_serial_vectors", 122, 84, b"\xa1"),
    "dpmi_offset": ("MAP_VERSION", -0x6a0, 4, 4, "restore_serial_vectors", 122, 93, b"\xa1"),
    "total_tile_bytes": ("CACHE_BASE", 8, 4, 2, "initialize_art", 743, 566, b"\xa1"),
    "archive_number": ("MAP_VERSION", -0x61c, 4, 4, "initialize_art", 743, 96, b"\x89\x35"),
    "art_version": ("MAP_VERSION", 4, 4, 4, "initialize_art", 743, 252, b"\x83\x3d"),
    "tile_count": ("MAP_VERSION", 0x1c, 4, 4, "initialize_art", 743, 272, b"\xba"),
    "first_tile": ("MAP_VERSION", -0xd7994, 260 * 4, 4, "initialize_art", 743, 290, b"\xba"),
    "last_tile": ("MAP_VERSION", -0xd7584, 260 * 4, 4, "initialize_art", 743, 309, b"\xba"),
    "cache_base": ("CACHE_BASE", 0, 4, 2, "load_palette", 467, 184, b"\xa1"),
    "cache_size": ("CACHE_BASE", 4, 4, 2, "load_palette", 467, 179, b"\x89\x1d"),
    "cache_cursor": ("MAP_VERSION", 8, 4, 4, "tile_cache", 685, 70, b"\x89\x2d"),
    "fifo_head": ("MAP_VERSION", 12, 4, 4, "tile_cache", 685, 58, b"\x89\x2d"),
    "fifo_tail": ("MAP_VERSION", 16, 4, 4, "tile_cache", 685, 64, b"\x89\x2d"),
    "fifo_offset": ("MAP_VERSION", -0x7b15c, 4096 * 4, 4, "tile_cache", 685, 442, b"\x89\x1c\x95"),
    "fifo_tile": ("MAP_VERSION", -0x72edc, 4096 * 4, 4, "tile_cache", 685, 426, b"\x89\x04\x95"),
    "tile_log_size": ("MAP_VERSION", -0x7c15c, 4096, 4, "initialize_art", 743, 651, b"\x88\x82"),
    "tile_length": ("MAP_VERSION", -0x8015c, 4096 * 4, 4, "initialize_art", 743, 504, b"\x89\x14\x85"),
    "diagnostic_stage": ("MAP_VERSION", -0x5c4, 4, 4, "timer", 626, 296, b"\xa1"),
    "tile_archive": ("MAP_VERSION", -0x6dedc, 4096, 4, "initialize_art", 743, 469, b"\x88\x82"),
    "open_archive": ("MAP_VERSION", -0x5c0, 4, 4, "initialize_art", 743, 726, b"\x89\x35"),
    "archive_handle": ("MAP_VERSION", -0x614, 4, 4, "initialize_art", 743, 720, b"\x89\x35"),
    "archive_name": ("MAP_VERSION", -0x5d8, 20, 4, "initialize_art", 743, 207, b"\x68"),
    "tile_file_offset": ("MAP_VERSION", -0x7715c, 4096 * 4, 4, "initialize_art", 743, 478, b"\x89\x0c\x95"),
    "sine": ("SPRITES", -0x1100, 2048 * 2, 4, "draw_rooms", 939, 85, b"\x0f\xbf\x04\x45"),
    "tile_widths": ("MAP_VERSION", -0x609d4, 4096 * 2, 4, "initialize_art", 743, 59, b"\x66\x89\x0c\x55"),
    "tile_heights": ("MAP_VERSION", -0x5e9d4, 4096 * 2, 4, "initialize_art", 743, 67, b"\x66\x89\x0c\x55"),
    "tile_cache": ("MAP_VERSION", -0x6cedc, 4096 * 4, 4, "load_tile", 280, 30, b"\x83\xba"),
    "sprites": ("SPRITES", 0, 4096 * 40, 4, "load_map", 490, 430, b"\xb8"),
    "sector_heads": ("MAP_VERSION", 0x8a, 1025 * 2, 4, "wall_visibility", 1481, 412, b"\x66\x8b\x34\x75"),
    "status_heads": ("MAP_VERSION", 0x88c, 1025 * 2, 4, "save_map_file", 408, 190, b"\x66\x8b\x0c\x4d"),
    "next_sector": ("SPRITES", -0x14300, 4096 * 2, 4, "wall_visibility", 1481, 610, b"\x66\x8b\x34\x75"),
    "next_status": ("SPRITES", -0xab00, 4096 * 2, 4, "save_map_file", 408, 206, b"\x66\x8b\x0c\x45"),
    "prev_sector": ("SPRITES", -0x12300, 4096 * 2, 4, "sprite_lists", 1183, 0x131, b"\x66\xc7\x04\x45"),
    "prev_status": ("SPRITES", -0x8b00, 4096 * 2, 4, "sprite_lists", 1183, 0x1d0, b"\x66\xc7\x04\x45"),
    "animation_count": ("MAP_VERSION", 0x20, 4, 4, "animation_advance", 182, 10, b"\x8b\x1d"),
    "animation_pointers": ("SPRITES", -0xc300, 512 * 4, 4, "animation_advance", 182, 26, b"\x8b\x82"),
    "animation_goals": ("SPRITES", -0xb300, 512 * 4, 4, "animation_advance", 182, 34, b"\x3b\x82"),
    "animation_speeds": ("SPRITES", -0xbb00, 512 * 4, 4, "animation_advance", 182, 42, b"\x8b\x8a"),
    "sector_count": ("SECTOR_COUNT", 0, 2, 4, "load_map", 490, 353, b"\x0f\xbf\x05"),
    "sectors": ("SECTORS", 0, 1024 * 32, 4, "load_map_file", 428, 270, b"\xba"),
    "walls": ("SECTORS", 0x8000, 4096 * 32, 4, "load_map_file", 428, 313, b"\x81\xc2"),
    "tile_flags": ("MAP_VERSION", -0x689d4, 4096 * 4, 4, "initialize_art", 743, 76, b"\x89\x34\x95"),
    "animation_tick": ("MAP_VERSION", -0x610, 4, 4, "draw_rooms", 939, 64, b"\xa3"),
    "packet_checksum_table": ("MAP_VERSION", -0xe234c, 256 * 4, 2, "init_packet_checksum", 87, 69, b"\x89\x14\xbd"),
}


# Private fields pair an initialization or read request with a later
# access in the same object. The ART header's reported count is read
# once and never consumed. Check that request separately.
ENGINE_PRIVATE_SITES = {
    "hit_lines": (449, b"\x0f\xbf\x04\x55"),
    "view_sector": (512, b"\x8b\x1d"),
    "turn_axis": (88, b"\x8b\x0d"), "strafe_axis": (182, b"\x8b\x35"), "forward_axis": (274, b"\x8b\x1d"),
    "engine_seed": (529, b"\xa3"),
    "uart_reason": (577, b"\xf6\x05"), "receive_copy_index": (179, b"\xff\x05"),
    "transmit_budget": (288, b"\x8b\x0d"),
    "receive_descriptor": (514, b"\xa1"), "timer_stub": (214, b"\xa1"),
    "network_regs": (214, b"\xb8"),
    "real_mode_registers": (106, b"\x89\x1d"),
    "tables_ready": (245, b"\xc6\x05"),
    "total_tile_bytes": (514, b"\x01\x2d"), "archive_number": (102, b"\x66\xa1"),
    "art_version": (236, b"\xba"), "first_tile": (335, b"\x8b\x96"), "last_tile": (329, b"\x8b\x9e"),
    "cache_cursor": (92, b"\xa1"), "fifo_head": (133, b"\xa1"), "fifo_tail": (122, b"\x8b\x35"),
    "fifo_offset": (204, b"\x8b\x98"), "fifo_tile": (160, b"\x8b\x80"),
}
ENGINE_OTHER_USER = {
    "scan_count": ("draw_rooms", 939, 549, b"\x66\x89\x15"),
    "sqrt_table": ("angle_and_sqrt", 352, 252, b"\x8b\x04\x85"),
    "view_z": ("draw_flat_planes", 2148, 31, b"\x8b\x1d"),
    "view_center_y": ("draw_height_column", 2024, 1281, b"\x8b\x35"),
    "animation_tick": ("timing_and_box_test", 365, 32, b"\x89\x1d"),
    "sine": ("draw_automap", 3112, 2751, b"\x66\x8b\x04\x45"),
    "copy_page": ("present_frame", 682, 81, b"\xa1"),
    "current_palette": ("draw_clipped_tile", 1209, 71, b"\xa1"),
    "initial_lower": ("draw_masked_wall", 1708, 1170, b"\x8b\x14\xb5"),
    "initial_upper": ("draw_masked_wall", 1708, 1156, b"\x8b\x14\xb5"),
    "clip_lower": ("draw_flat_planes", 2148, 790, b"\x8b\x98"),
    "clip_upper": ("draw_flat_planes", 2148, 750, b"\x8b\x34\xad"),
    "effect_remap": ("screen_capture", 1265, 944, b"\xba"),
    "rgb_palette": ("load_palette", 467, 207, b"\xba"),
    "vesa_bank_shift": ("set_vesa_mode", 272, 225, b"\x88\x35"),
    "setup_extra": ("initialize_engine_tables", 254, 212, b"\xba"),
    "font": ("screen_text_and_projection", 535, 211, b"\xc7\x44\x24\x10"),
    "small_font": ("screen_text_and_projection", 535, 193, b"\xc7\x44\x24\x10"),
    "tick": ("timing_and_box_test", 365, 26, b"\x89\x1d"),
    "last_receive": ("prepare_serial_buffers", 177, 120, b"\xa3"),
    "serial_tick": ("prepare_serial_buffers", 177, 128, b"\xa3"),
    "receive_payload": ("ipx_init", 968, 146, b"\xa3"),
    "receive_header": ("ipx_init", 968, 116, b"\xa3"),
    "fifo_depth": ("serial_init_and_ipx_shutdown", 579, 268, b"\xa1"),
    "ipx_timer": ("serial_init_and_ipx_shutdown", 579, 556, b"\x8b\x1d"),
    "dos_buffer": ("dos_memory_and_interrupt", 267, 138, b"\xa1"),
    "buffer_segment": ("dos_memory_and_interrupt", 267, 168, b"\x66\xa1"),
    "local_node": ("engine_display_init", 1386, 765, b"\x66\x89\x3d"),
    "local_slot": ("engine_display_init", 1386, 773, b"\x66\xa3"),
    "node_request": ("ipx_nodes", 723, 230, b"\xa1"),
    "node_reply": ("ipx_nodes", 723, 267, b"\xa1"),
    "send_descriptor": ("ipx_and_serial_send", 758, 18, b"\x8b\x15"),
    "send_header": ("ipx_and_serial_send", 758, 43, b"\x8b\x15"),
    "send_payload": ("send_game_packet", 412, 321, b"\xa1"),
    "node_addresses": ("ipx_nodes", 723, 553, b"\x05"),
    "network_addresses": ("ipx_nodes", 723, 454, b"\xbd"),
    "send_tail": ("communications_interrupts", 604, 394, b"\x8b\x15"),
    "first_node": ("control_packets", 373, 123, b"\x0f\xbf\x15"),
    "serial_irq": ("install_serial_vectors", 255, 15, b"\x8b\x15"),
    "sectors": ("save_map_file", 408, 252, b"\xba"),
    "walls": ("save_map_file", 408, 292, b"\xba"),
    "status_heads": ("sprite_lists", 1183, 119, b"\x66\x89\x1c\x45"),
    "next_status": ("sprite_lists", 1183, 444, b"\x66\x8b\x04\x45"),
    "map_version": ("load_map_file", 428, 48, b"\xc7\x05"),
    "sprite_visibility": ("load_map_file", 428, 105, b"\xbf"),
    "wall_visibility": ("load_map_file", 428, 119, b"\xbf"),
    "sector_count": ("load_map_file", 428, 212, b"\xba"),
    "wall_count": ("load_map_file", 428, 229, b"\xba"),
    "sprites": ("load_map_file", 428, 360, b"\xba"),
    "translucency": ("load_palette", 467, 126, b"\xa3"),
    "radar_angle": ("angle_and_sqrt", 352, 192, b"\x0f\xbf\x04\x55"),
    "cache_base": ("initialize_art", 743, 586, b"\xa3"),
    "cache_size": ("initialize_art", 743, 571, b"\xa3"),
    "dos_segment": ("install_serial_vectors", 255, 62, b"\xa3"),
    "dos_offset": ("install_serial_vectors", 255, 71, b"\xa3"),
    "dpmi_segment": ("install_serial_vectors", 255, 113, b"\xa3"),
    "dpmi_offset": ("install_serial_vectors", 255, 125, b"\xa3"),
    "tile_length": ("tile_cache", 685, 99, b"\x03\x04\x95"),
    "tile_flags": ("tile_cache", 685, 593, b"\x89\x14\x85"),
    "tile_log_size": ("tile_cache", 685, 627, b"\x88\x82"),
    "tile_widths": ("tile_cache", 685, 569, b"\x66\x89\x34\x55"),
    "tile_heights": ("tile_cache", 685, 577, b"\x66\x89\x1c\x55"),
    "tile_archive": ("load_tile", 280, 59, b"\x8a\x9b"),
    "archive_handle": ("load_tile", 280, 83, b"\x8b\x15"),
    "archive_name": ("load_tile", 280, 199, b"\x68"),
    "tile_file_offset": ("load_tile", 280, 229, b"\x8b\x14\x8d"),
    "open_archive": ("load_tile", 280, 71, b"\x3b\x1d"),
    "tile_cache": ("tile_cache", 685, 33, b"\x3b\x98"),
    "animation_count": ("animation_register", 153, 14, b"\x8b\x15"),
    "animation_pointers": ("animation_register", 153, 23, b"\x3b\x1c\x85"),
    "animation_goals": ("animation_register", 153, 114, b"\x89\x3c\x9d"),
    "animation_speeds": ("animation_register", 153, 121, b"\x89\x34\x9d"),
    "packet_checksum_table": ("packet_checksum", 68, 44, b"\x33\x14\x9d"),
}
# Controls size, lookup and setter call sites, update caller, size and call.
ANIMATION_CALLS = {
    ("retail-1.00", "LAART000.DAT"): (5163, 1915, 2120, "campaign_game_logic", 53068, 41049),
    ("retail-1.00", "LTART000.DAT"): (3795, 1398, 1607, "prologue_tick", 269, 163),
    ("patched-1994-11-04", "LAART000.DAT"): (5283, 2035, 2240, "campaign_game_logic", 52849, 40795),
    ("patched-1994-11-04", "LTART000.DAT"): (3902, 1505, 1714, "prologue_tick", 269, 163),
}
ENGINE_RETURNS = {
    "sprite_lists": (0xd4, "lot7p_return_five_", "install_serial_vectors", 249),
    "animation_advance": (178, "lot7p_return_six_", "initialize_art", 737),
    "init_packet_checksum": (83, "lot7p_return_five_", "install_serial_vectors", 249),
}


def direct_transfer(blob, pages, data_at, site, opcode, target):
    length = len(opcode) + 4
    operand = (target - site - length).to_bytes(4, "little", signed=True)
    if blob[data_at+site:data_at+site+length] != opcode + operand:
        raise ValueError("Incorrect direct control transfer")
    require_no_intersecting_fixups(pages, site, length)


def sprite_fields():
    """Name the independent assembly verifier's targets, including both free heads."""
    from verify import sprite_list_targets

    layout = MAP_LOAD_LAYOUT["retail-1.00", "LAART000.DAT"]
    anchors = {"MAP_VERSION": layout[6], "SPRITES": layout[-1]}
    ranges = {}
    for name in ("sector_heads", "status_heads", "next_sector", "prev_sector",
                 "next_status", "prev_status", "sprites"):
        anchor, bias, size = ENGINE_STATE[name][:3]
        ranges[name] = range(anchors[anchor] + bias, anchors[anchor] + bias + size)
    result = []
    for site, (_, address, _) in sorted(sprite_list_targets(layout[6], layout[-1]).items()):
        field, = [(name, address - block.start) for name, block in ranges.items() if address in block]
        result.append((site, *field))
    return tuple(result)


ENGINE_SPANS["sprite_lists"] = (0, 1183, sprite_fields())
SPRITE_CALLS = {
    ("retail-1.00", "LAART000.DAT"): ("campaign_game_logic", 53068, 4142, 4507),
    ("retail-1.00", "LTART000.DAT"): ("prologue_interface_controls", 4335, 3863, None),
    ("patched-1994-11-04", "LAART000.DAT"): ("campaign_game_logic", 52849, 4135, 4500),
    ("patched-1994-11-04", "LTART000.DAT"): ("prologue_interface_controls", 4406, 3934, None),
}
SPRITE_INTERNAL = {
    0xdf: ("insert_status", 0x18c), 0xe7: ("insert_sector", 0xed),
    0x232: ("remove_status", 0x31f), 0x239: ("remove_sector", 0x23f),
    0x43a: ("remove_sector", 0x23f), 0x446: ("insert_sector", 0xed),
    0x48a: ("remove_status", 0x31f), 0x496: ("insert_status", 0x18c),
}


def sprite_edges(blob, pages, data_at, position, key, start, operands):
    load = position("load_map", 490)
    direct_transfer(blob, pages, data_at, load + 81, b"\xe8", start)
    direct_transfer(blob, pages, data_at, load + 465, b"\xe8", start + 0xd8)
    direct_transfer(blob, pages, data_at, position("sprite_movement", 372) + 90, b"\xe8", start + 0x3ff)
    owner, length, change, unlink = SPRITE_CALLS[key]
    caller = position(owner, length)
    direct_transfer(blob, pages, data_at, caller + change, b"\xe8", start + 0x44f)
    if unlink is not None:
        direct_transfer(blob, pages, data_at, caller + unlink, b"\xe8", start + 0x22b)
    calls, source = [], "src/game/sprite_lists.asm"
    for site, (name, entry) in SPRITE_INTERNAL.items():
        expected = Mixed32Binding("rel32", site, f"lot7p_{name}_", "LOCAL_PUBLIC", source)
        if operands.get(site) != expected:
            raise ValueError("Wrong sprite list call or public")
        direct_transfer(blob, pages, data_at, start + site - 1, b"\xe8", start + entry)
        calls.append(dict(offset=site, symbol=expected.symbol, target_source=source,
                          code_offset=start + entry, target_source_offset=entry))
    return calls


# Source, size, position setter, mover and wall drag. The prologue does
# not call the mover. Its predecessor lookup lives in the interface code.
ANGLE_CALLERS = {
    ("retail-1.00", "LAART000.DAT"): ("campaign_game_logic", 53068, 9770, 18522),
    ("retail-1.00", "LTART000.DAT"): ("prologue_sector_tags", 5240, 1256, 4046),
    ("patched-1994-11-04", "LAART000.DAT"): ("campaign_game_logic", 52849, 9636, 18373),
    ("patched-1994-11-04", "LTART000.DAT"): ("prologue_sector_tags", 5242, 1256, 4046),
}

MOVEMENT_CALLERS = {
    ("retail-1.00", "LAART000.DAT"): ("campaign_game_logic", 53068, 14210, 7399, 14730, 2639),
    ("patched-1994-11-04", "LAART000.DAT"): ("campaign_game_logic", 52849, 14076, 7265, 14596, 2632),
    ("retail-1.00", "LTART000.DAT"): ("prologue_sector_tags", 5240, 1304, None, 1824, 2205),
    ("patched-1994-11-04", "LTART000.DAT"): ("prologue_sector_tags", 5242, 1304, None, 1824, 2276),
}

# Operand site, opcode, public, binding, complete target placement and entry.
ENGINE_TRANSFERS = {
    "clip_move": (
        (125, b"\xe8", "build_clip_lines", "BUILD_CLIP_LINES", "clip_build", 2274, 0),
        (212, b"\xe8", "trace_clip_lines", "TRACE_CLIP_LINES", "clip_trace", 938, 351),
        (592, b"\xe8", "nudge_from_clip_line", "NUDGE_FROM_CLIP_LINE", "clip_trace", 938, 0),
        (724, b"\xe8", "point_in_sector", "POINT_IN_SECTOR", "point_in_sector", 224, 0),
        (786, b"\xe8", "point_in_sector", "POINT_IN_SECTOR", "point_in_sector", 224, 0),
        (837, b"\xe9", "return_move", "MOVE_RETURN", "near_tag", 1535, 1529)),
    "clip_trace": (
        (262, b"\x0f\x8f", "return_nudge", "RETURN_GREATER", "draw_flat_planes", 2148, 2140),
        (934, b"\xe9", "return_trace", "TRACE_RETURN", "draw_wall_columns", 2801, 2795)),
    "project_wall_span": (
        (468, b"\xe9", "return_span", "RETURN_SAVED", "wall_visibility", 1481, 1128),
        (1024, b"\xe9", "return_span", "RETURN_SAVED", "wall_visibility", 1481, 1128)),
    "draw_rooms": (
        (430, b"\xe8", "set_shade_table", "SET_SHADE_TABLE", "renderer_patch_setup", 309, 238),
        (528, b"\xe8", "update_sector", "UPDATE_SECTOR", "sector_and_input", 423, 0),
        (598, b"\xe8", "scan_visible_sectors", "SCAN_VISIBLE_SECTORS", "wall_visibility", 1481, 0),
        (686, b"\xe8", "compare_wall_groups", "COMPARE_WALL_GROUPS", "wall_visibility", 1481, 1236),
        (744, b"\xe8", "compare_wall_groups", "COMPARE_WALL_GROUPS", "wall_visibility", 1481, 1236),
        (802, b"\xe8", "draw_wall_group", "DRAW_WALL_GROUP", "draw_wall_group", 3664, 0),
        (809, b"\xe8", "draw_portal_walls", "DRAW_PORTAL_WALLS", "draw_portal_walls", 3258, 0)),
    "setup_display": (
        (49, b"\xe8", "setup_copy_display", "FUNCTION_21AAF", "setup_copy_display", 300, 0),
        (87, b"\xe8", "measure_retrace", "FUNCTION_21C7C", "measure_retrace", 132, 0),
        (167, b"\xe8", "setup_effect_palette", "FUNCTION_21D00", "setup_effect_palette", 308, 0),
        (672, b"\xe9", "return_five", "RETURN_SAVED", "install_serial_vectors", 255, 249)),
    "copy_display_buffer": (
        (62, b"\xe8", "write_port_word", "WRITE_PORT_WORD", "write_port_word", 11, 0),
        (114, b"\xe8", "write_port_word", "WRITE_PORT_WORD", "write_port_word", 11, 0),
        (157, b"\xe9", "return_palette", "RETURN_SAVED", "wall_visibility", 1481, 1131)),
    "keyboard_axes": (
        (459, b"\xe9", "return_six", "RETURN_SAVED", "initialize_art", 743, 737),
        (473, b"\x0f\x8e", "return_six", "RETURN_NONPOSITIVE", "initialize_art", 743, 737),
        (490, b"\x0f\x8d", "return_six", "RETURN_NONNEGATIVE", "initialize_art", 743, 737),
        (503, b"\xe9", "return_six", "RETURN_SAVED", "initialize_art", 743, 737),),
    "draw_vga_line": (
        (1456, b"\xe9", "return_grid", "RETURN_SAVED", "timing_and_box_test", 365, 359),),
    "view_window": (
        (187, b"\xe9", "return_six", "RETURN_SAVED", "initialize_art", 743, 737),
        (306, b"\xe8", "build_view_angles", "LOCAL_PUBLIC", "view_window", 608, 0),
        (463, b"\xe8", "load_tile", "LOAD_TILE", "load_tile", 280, 0),
        (491, b"\xe8", "load_tile", "LOAD_TILE", "load_tile", 280, 0),
        (535, b"\xe8", "load_tile", "LOAD_TILE", "load_tile", 280, 0),
        (593, b"\xe8", "load_tile", "LOAD_TILE", "load_tile", 280, 0)),
    "draw_map_grid": (
        (680, b"\xe8", "draw_vga_line", "DRAW_VGA_LINE", "draw_vga_line", 1460, 0),
        (714, b"\xe9", "return_grid", "RETURN_SAVED", "timing_and_box_test", 365, 359)),
    "draw_planar_text": (
        (718, b"\xe9", "return_screen_text", "RETURN_SAVED", "draw_wall_columns", 2801, 2795),
        (796, b"\xe8", "draw_planar_text", "LOCAL_PUBLIC", "draw_planar_text", 807, 0)),
    "screen_text_and_projection": (
        (479, b"\xe8", "strlen", "STRING_LENGTH", "string_tail", 103, 23),
        (499, b"\xe9", "return_screen_text", "RETURN_SAVED", "draw_wall_columns", 2801, 2795)),
    "can_see": (
        (213, b"\xe8", "intersect_segments", "INTERSECT_SEGMENTS", "intersect_segments", 563, 0),
        (376, b"\xe9", "return_visibility", "RETURN_SAVED", "tile_copy", 318, 312)),
    "draw_number": (
        (459, b"\xe8", "draw_atlas_text", "DRAW_ATLAS_TEXT", "draw_atlas_text", 610, 0),
        (467, b"\xe9", "return_text", "RETURN_SAVED", "timing_and_box_test", 365, 359)),
    "screen_capture": (
        (220, b"\xe9", "return_pixel", "RETURN_SAVED", "install_serial_vectors", 255, 249),
        (311, b"\xe8", "open_handle", "OPEN_FILE", "open_handle", 31, 0),
        (525, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (734, b"\xe8", "read_planar_pixel", "LOCAL_PUBLIC", "screen_capture", 1265, 0),
        (802, b"\xe8", "read_planar_pixel", "LOCAL_PUBLIC", "screen_capture", 1265, 0),
        (951, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (962, b"\xe8", "close_handle", "CLOSE_FILE", "close_handle", 51, 0),
        (1018, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (1059, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (1125, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (1197, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (1234, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (1249, b"\xe8", "close_handle", "CLOSE_FILE", "close_handle", 51, 0),
        (1261, b"\xe9", "return_capture", "CAPTURE_RETURN", "initialize_art", 743, 737)),
    "draw_atlas_text": (
        (23, b"\xe8", "load_tile", "LOAD_TILE", "load_tile", 280, 0),
        (606, b"\xe9", "return_text", "RETURN_SAVED", "timing_and_box_test", 365, 359)),
    "communications_interrupts": (
        (11, b"\xe8", "__GETDS", "RESTORE_DS", "runtime_entry", 690, 608),
        (221, b"\xe9", "interrupt_return", "RETURN_SAVED", "communications_interrupts", 604, 596),
        (236, b"\xe8", "__GETDS", "RESTORE_DS", "runtime_entry", 690, 608),
        (564, b"\xe8", "read_port_byte", "READ_PORT", "read_port_byte", 8, 0)),
    "report_profile": (
        (166, b"\xe8", "print_formatted", "PRINT_FORMATTED", "print_formatted", 36, 0),
        (280, b"\xe8", "print_formatted", "PRINT_FORMATTED", "print_formatted", 36, 0),
        (309, b"\xe8", "print_formatted", "PRINT_FORMATTED", "print_formatted", 36, 0),
        (345, b"\xe8", "print_formatted", "PRINT_FORMATTED", "print_formatted", 36, 0),
        (358, b"\xe8", "print_formatted", "PRINT_FORMATTED", "print_formatted", 36, 0),
        (385, b"\x0f\x84", "return_six", "RETURN_EQUAL", "initialize_art", 743, 737),
        (488, b"\xe8", "print_formatted", "PRINT_FORMATTED", "print_formatted", 36, 0),
        (496, b"\xe9", "return_six", "RETURN_SAVED", "initialize_art", 743, 737)),
    "ipx_init": (
        (40, b"\xe8", "prepare_serial_buffers", "INITIALIZE_NETWORK_STATE", "prepare_serial_buffers", 177, 0),
        (50, b"\xe8", "allocate_dos_memory", "ALLOCATE_DOS_MEMORY", "dos_memory_and_interrupt", 267, 0),
        (69, b"\xe8", "print_formatted", "PRINT_ERROR", "print_formatted", 36, 0),
        (403, b"\xe8", "get_interrupt_vector", "GET_INTERRUPT_VECTOR", "get_interrupt_vector", 55, 0),
        (420, b"\xe8", "disable_interrupts", "DISABLE_INTERRUPTS", "runtime_entry", 690, 641),
        (437, b"\xe8", "runtime_set_interrupt_vector", "SET_INTERRUPT_VECTOR", "runtime_entry", 690, 643),
        (442, b"\xe8", "enable_interrupts", "ENABLE_INTERRUPTS", "runtime_entry", 690, 688),
        (559, b"\xe8", "register_node", "INITIALIZE_NODE", "ipx_nodes", 723, 0),
        (957, b"\xe8", "call_real_mode_interrupt", "CALL_REAL_MODE_INTERRUPT", "dos_memory_and_interrupt", 267, 64)),
    "serial_shutdown": (
        (51, b"\xe8", "read_port_byte", "READ_PORT", "read_port_byte", 8, 0),
        (197, b"\xe8", "disable_interrupts", "DISABLE_INTERRUPTS", "runtime_entry", 690, 641),
        (258, b"\xe8", "enable_interrupts", "ENABLE_INTERRUPTS", "runtime_entry", 690, 688),
        (263, b"\xe8", "restore_serial_vectors", "RESTORE_SERIAL_STATE", "restore_serial_vectors", 122, 0)),
    "ipx_and_serial_send": (
        (116, b"\xe8", "copy_bytes", "COPY_BYTES", "copy_bytes", 37, 0),
        (235, b"\xe8", "copy_bytes", "COPY_BYTES", "copy_bytes", 37, 0),
        (361, b"\xe8", "copy_bytes", "COPY_BYTES", "copy_bytes", 37, 0),
        (607, b"\xe8", "call_real_mode_interrupt", "CALL_REAL_MODE_INTERRUPT", "dos_memory_and_interrupt", 267, 64)),
    "send_game_packet": (
        (103, b"\xe8", "queue_serial_byte", "QUEUE_SERIAL_BYTE", "ipx_and_serial_send", 758, 617),
        (126, b"\xe8", "queue_serial_byte", "QUEUE_SERIAL_BYTE", "ipx_and_serial_send", 758, 617),
        (138, b"\xe8", "packet_checksum", "PACKET_CHECKSUM", "packet_checksum", 68, 0),
        (149, b"\xe8", "queue_serial_byte", "QUEUE_SERIAL_BYTE", "ipx_and_serial_send", 758, 617),
        (161, b"\xe8", "queue_serial_byte", "QUEUE_SERIAL_BYTE", "ipx_and_serial_send", 758, 617),
        (199, b"\xe8", "disable_interrupts", "DISABLE_INTERRUPTS", "runtime_entry", 690, 641),
        (215, b"\xe8", "read_port_byte", "READ_PORT", "read_port_byte", 8, 0),
        (289, b"\xe8", "enable_interrupts", "ENABLE_INTERRUPTS", "runtime_entry", 690, 688),
        (388, b"\xe8", "send_ipx", "SEND_IPX", "ipx_and_serial_send", 758, 0)),
    "prepare_serial_buffers": (
        (9, b"\xe8", "allocate_dos_memory", "ALLOCATE_DOS_MEMORY", "dos_memory_and_interrupt", 267, 0),
        (25, b"\xe8", "print_formatted", "PRINT_ERROR", "print_formatted", 36, 0),
        (168, b"\xe8", "copy_bytes", "COPY_BYTES", "copy_bytes", 37, 0),
        (173, b"\xe9", "return_serial", "RETURN_SAVED", "animation_register", 153, 38)),
    "dos_memory_and_interrupt": (
        (32, b"\xe8", "dos_interrupt", "DPMI_REGISTERS", "dos_interrupt", 30, 0),
        (90, b"\xe8", "fill_bytes", "FILL_BYTES", "fill_bytes", 30, 0),
        (106, b"\xe8", "fill_bytes", "FILL_BYTES", "fill_bytes", 30, 0),
        (245, b"\xe8", "dos_interrupt_segments", "SIMULATE_INTERRUPT", "dos_interrupt_segments", 29, 0)),
    "control_packets": (
        (73, b"\xe8", "send_game_packet", "SEND_GAME_PACKET", "send_game_packet", 412, 0),
        (131, b"\xe8", "register_node", "REGISTER_NODE", "ipx_nodes", 723, 0),
        (227, b"\xe8", "send_game_packet", "SEND_GAME_PACKET", "send_game_packet", 412, 0),
        (283, b"\xe8", "register_node", "REGISTER_NODE", "ipx_nodes", 723, 0),
        (301, b"\xe8", "register_node", "REGISTER_NODE", "ipx_nodes", 723, 0),
        (319, b"\xe8", "unregister_node", "UNREGISTER_NODE", "ipx_nodes", 723, 577),
        (352, b"\xe8", "send_game_packet", "SEND_GAME_PACKET", "send_game_packet", 412, 0)),
    "serial_init_and_ipx_shutdown": (
        (44, b"\xe8", "install_serial_vectors", "INSTALL_SERIAL", "install_serial_vectors", 255, 0),
        (138, b"\xe8", "disable_interrupts", "DISABLE_INTERRUPTS", "runtime_entry", 690, 641),
        (512, b"\xe8", "enable_interrupts", "ENABLE_INTERRUPTS", "runtime_entry", 690, 688),
        (543, b"\xe8", "disable_interrupts", "DISABLE_INTERRUPTS", "runtime_entry", 690, 641),
        (566, b"\xe8", "runtime_set_interrupt_vector", "SET_INTERRUPT_VECTOR", "runtime_entry", 690, 643),
        (571, b"\xe8", "enable_interrupts", "ENABLE_INTERRUPTS", "runtime_entry", 690, 688)),
    "ipx_nodes": (
        (39, b"\xe9", "return_node", "RETURN_SAVED", "initialize_art", 743, 734),
        (314, b"\xe8", "call_real_mode_interrupt", "CALL_REAL_MODE_INTERRUPT", "dos_memory_and_interrupt", 267, 64),
        (341, b"\xe8", "copy_bytes", "COPY_BYTES", "copy_bytes", 37, 0),
        (430, b"\xe8", "call_real_mode_interrupt", "CALL_REAL_MODE_INTERRUPT", "dos_memory_and_interrupt", 267, 64),
        (468, b"\xe8", "copy_bytes", "COPY_BYTES", "copy_bytes", 37, 0),
        (499, b"\xe8", "copy_bytes", "COPY_BYTES", "copy_bytes", 37, 0),
        (533, b"\xe8", "call_real_mode_interrupt", "CALL_REAL_MODE_INTERRUPT", "dos_memory_and_interrupt", 267, 64),
        (563, b"\xe8", "copy_bytes", "COPY_BYTES", "copy_bytes", 37, 0),
        (573, b"\xe9", "return_node", "RETURN_SAVED", "initialize_art", 743, 734)),
    "load_map_file": (
        (27, b"\xe8", "open_handle", "OPEN_FILE", "open_handle", 31, 0),
        (76, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (100, b"\xe8", "reset_sprites", "INITIALIZE_SPRITE_LISTS", "sprite_lists", 1183, 0),
        (142, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (157, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (173, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (189, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (205, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (222, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (239, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (255, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (287, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (328, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (377, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (396, b"\xe8", "link_sprite", "INSERT_SPRITE", "sprite_lists", 1183, 216),
        (414, b"\xe8", "close_handle", "CLOSE_FILE", "close_handle", 51, 0),
        (424, b"\xe9", "return_map", "RETURN_SAVED", "draw_wall_columns", 2801, 2795)),
    "save_map_file": (
        (25, b"\xe8", "open_handle", "OPEN_FILE", "open_handle", 31, 0),
        (62, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (76, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (90, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (105, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (121, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (137, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (154, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (171, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (237, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (267, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (307, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (368, b"\xe8", "write_handle", "WRITE_FILE", "write_handle", 467, 0),
        (394, b"\xe8", "close_handle", "CLOSE_FILE", "close_handle", 51, 0),
        (404, b"\xe9", "return_map", "RETURN_SAVED", "draw_wall_columns", 2801, 2795)),
    "load_map": (
        (27, b"\xe8", "seek_stream", "SEEK_STREAM", "seek_stream", 385, 0),
        (77, b"\xe8", "read_stream_items", "READ_ITEMS", "read_stream_items", 265, 0),
        (82, b"\xe8", "reset_sprites", "RESET_SPRITES", "sprite_lists", 1183, 0),
        (99, b"\xe8", "fill_pattern", "FILL_PATTERN", "fill_pattern", 140, 0),
        (116, b"\xe8", "fill_pattern", "FILL_PATTERN", "fill_pattern", 140, 0),
        (139, b"\xe8", "read_stream_items", "READ_ITEMS", "read_stream_items", 265, 0),
        (162, b"\xe8", "read_stream_items", "READ_ITEMS", "read_stream_items", 265, 0),
        (185, b"\xe8", "read_stream_items", "READ_ITEMS", "read_stream_items", 265, 0),
        (210, b"\xe8", "read_stream_items", "READ_ITEMS", "read_stream_items", 265, 0),
        (235, b"\xe8", "read_stream_items", "READ_ITEMS", "read_stream_items", 265, 0),
        (261, b"\xe8", "read_stream_items", "READ_ITEMS", "read_stream_items", 265, 0),
        (287, b"\xe8", "read_stream_items", "READ_ITEMS", "read_stream_items", 265, 0),
        (310, b"\xe8", "read_stream_items", "READ_ITEMS", "read_stream_items", 265, 0),
        (345, b"\xe8", "read_stream_items", "READ_ITEMS", "read_stream_items", 265, 0),
        (392, b"\xe8", "read_stream_items", "READ_ITEMS", "read_stream_items", 265, 0),
        (447, b"\xe8", "read_stream_items", "READ_ITEMS", "read_stream_items", 265, 0),
        (466, b"\xe8", "link_sprite", "LINK_SPRITE", "sprite_lists", 1183, 216)),
    "engine_shutdown": (
        (30, b"\xe8", "shutdown_serial", "FUNCTION_1F0CD", "serial_shutdown", 271, 0),
        (44, b"\xe8", "shutdown_ipx", "FUNCTION_1F095", "serial_init_and_ipx_shutdown", 579, 523),
        (68, b"\xe8", "shutdown_input", "FUNCTION_22A60", "driver_function_1f", 43, 0),
        (91, b"\xe8", "runtime_set_interrupt_vector", "SET_INTERRUPT_VECTOR", "runtime_entry", 690, 643),
        (114, b"\xe8", "runtime_set_interrupt_vector", "SET_INTERRUPT_VECTOR", "runtime_entry", 690, 643),
        (135, b"\xe8", "disable_interrupts", "DISABLE_INTERRUPTS", "runtime_entry", 690, 641),
        (155, b"\xe8", "runtime_set_interrupt_vector", "SET_INTERRUPT_VECTOR", "runtime_entry", 690, 643),
        (160, b"\xe8", "enable_interrupts", "ENABLE_INTERRUPTS", "runtime_entry", 690, 688),
        (211, b"\xe8", "close_handle", "CLOSE_FILE", "close_handle", 51, 0),
        (228, b"\xe8", "release_memory", "FREE_MEMORY", "release_memory", 36, 0),
        (245, b"\xe8", "release_memory", "FREE_MEMORY", "release_memory", 36, 0)),
    "set_vesa_mode": (
        (22, b"\xe8", "fill_bytes", "FILL_BYTES", "fill_bytes", 30, 0),
        (53, b"\xe8", "dos_interrupt_segments", "SIMULATE_INTERRUPT", "dos_interrupt_segments", 29, 0),
        (73, b"\xe8", "fill_bytes", "FILL_BYTES", "fill_bytes", 30, 0),
        (168, b"\xe8", "dos_interrupt_segments", "SIMULATE_INTERRUPT", "dos_interrupt_segments", 29, 0),
        (193, b"\xe9", "return_vesa", "RETURN_SAVED", "install_serial_vectors", 255, 246),
        (268, b"\xe9", "return_vesa", "RETURN_SAVED", "install_serial_vectors", 255, 246)),
    "setup_copy_display": (
        (14, b"\xe8", "set_vesa_mode", "SET_VESA_MODE", "set_vesa_mode", 272, 0),
        (29, b"\xe9", "report_mode_error", "RETURN_SAVED", "engine_display_init", 1386, 1142)),
    "initialize_engine_tables": (
        (24, b"\xe8", "iterative_sqrt", "INTEGER_SQUARE_ROOT", "angle_and_sqrt", 352, 290),
        (60, b"\xe8", "open_handle", "OPEN_FILE", "open_handle", 31, 0),
        *((site, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0)
          for site in (85, 102, 119, 136, 153)),
        (160, b"\xe8", "close_handle", "CLOSE_FILE", "close_handle", 51, 0),
        (180, b"\xe8", "open_handle", "OPEN_FILE", "open_handle", 31, 0),
        (205, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (222, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (229, b"\xe8", "close_handle", "CLOSE_FILE", "close_handle", 51, 0),
        (239, b"\xe8", "build_view_angles", "INITIALIZE_VIEW_TABLE", "view_window", 608, 0)),
    "draw_translucent_pass": (
        (181, b"\xe8", "draw_translucent_column", "DRAW_TRANSLUCENT_COLUMN", "draw_translucent_column", 550, 0),
        (247, b"\xe8", "draw_translucent_column", "DRAW_TRANSLUCENT_COLUMN", "draw_translucent_column", 550, 0)),
    "load_palette": (
        (14, b"\x0f\x85", "return_five", "RETURN_NOT_EQUAL", "install_serial_vectors", 255, 249),
        (34, b"\xe8", "open_handle", "OPEN_FILE", "open_handle", 31, 0),
        (53, b"\xe8", "handle_length", "FILE_LENGTH", "handle_length", 61, 0),
        (119, b"\xe8", "allocate_memory", "ALLOCATE_BYTES", "allocate_memory", 107, 0),
        (135, b"\xe8", "set_translucency_table", "SET_TRANSLUCENCY_TABLE", "renderer_columns", 1260, 88),
        (161, b"\xe8", "reset_tile_cache", "RESET_TILE_CACHE", "tile_cache", 685, 0),
        (217, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (232, b"\xe8", "allocate_memory", "ALLOCATE_BYTES", "allocate_memory", 107, 0),
        (246, b"\xe8", "reset_tile_cache", "RESET_TILE_CACHE", "tile_cache", 685, 0),
        (299, b"\xe8", "set_shade_table", "SET_SHADE_TABLE", "renderer_patch_setup", 309, 238),
        (328, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (369, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (451, b"\xe8", "close_handle", "CLOSE_FILE", "close_handle", 51, 0),
        (463, b"\xe9", "return_five", "RETURN_SAVED", "install_serial_vectors", 255, 249)),
    "remap_palette": (
        (18, b"\x0f\x84", "return_palette", "RETURN_EQUAL", "wall_visibility", 1481, 1131),
        (47, b"\xe8", "allocate_memory", "ALLOCATE_BYTES", "allocate_memory", 107, 0),
        (62, b"\xe8", "reset_tile_cache", "RESET_TILE_CACHE", "tile_cache", 685, 0),
        (171, b"\xe9", "return_palette", "RETURN_SAVED", "wall_visibility", 1481, 1131)),
    "setup_effect_palette": (
        (87, b"\xe8", "remap_palette", "REMAP_PALETTE", "remap_palette", 175, 0),
        (102, b"\xe8", "remap_palette", "REMAP_PALETTE", "remap_palette", 175, 0)),
    "install_serial_vectors": (
        (50, b"\xe8", "dos_interrupt_segments", "SIMULATE_INTERRUPT", "dos_interrupt_segments", 29, 0),
        (101, b"\xe8", "dos_interrupt", "DPMI_REGISTERS", "dos_interrupt", 30, 0),
        (130, b"\xe8", "prepare_serial_buffers", "PREPARE_SERIAL_BUFFERS", "prepare_serial_buffers", 177, 0),
        (191, b"\xe8", "dos_interrupt_segments", "SIMULATE_INTERRUPT", "dos_interrupt_segments", 29, 0),
        (242, b"\xe8", "dos_interrupt", "DPMI_REGISTERS", "dos_interrupt", 30, 0)),
    "restore_serial_vectors": (
        (63, b"\xe8", "dos_interrupt_segments", "SIMULATE_INTERRUPT", "dos_interrupt_segments", 29, 0),
        (111, b"\xe8", "dos_interrupt", "DPMI_REGISTERS", "dos_interrupt", 30, 0)),
    "initialize_art": (
        (34, b"\xe8", "reset_tile_cache", "RESET_TILE_CACHE", "tile_cache", 685, 0),
        (44, b"\xe8", "string_copy", "NORMALIZE_PATH", "string_copy", 33, 0),
        (212, b"\xe8", "open_handle", "OPEN_FILE", "open_handle", 31, 0),
        *((site, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0)
          for site in (246, 282, 304, 323, 357, 395, 433)),
        (539, b"\xe8", "close_handle", "CLOSE_FILE", "close_handle", 51, 0),
        (581, b"\xe8", "allocate_memory", "ALLOCATE_BYTES", "allocate_memory", 107, 0),
        (739, b"\xe9", "return_five", "RETURN_SAVED", "install_serial_vectors", 255, 249)),
    "tile_cache": (
        (464, b"\x0f\x84", "return_six", "RETURN_EQUAL", "initialize_art", 743, 737),
        (483, b"\xe9", "return_six", "RETURN_SAVED", "initialize_art", 743, 737),
        (669, b"\xe8", "reset_tile_cache", "LOCAL_PUBLIC", "tile_cache", 685, 0)),
    "load_tile": (
        (24, b"\x0f\x8e", "return_five", "RETURN_NONPOSITIVE", "install_serial_vectors", 255, 249),
        (37, b"\x0f\x8d", "return_five", "RETURN_NONNEGATIVE", "install_serial_vectors", 255, 249),
        (95, b"\xe8", "close_handle", "CLOSE_FILE", "close_handle", 51, 0),
        (204, b"\xe8", "open_handle", "OPEN_FILE", "open_handle", 31, 0),
        (222, b"\xe8", "allocate_tile", "ALLOCATE_TILE", "tile_cache", 685, 80),
        (241, b"\xe8", "seek_handle", "SEEK_FILE", "seek_handle", 50, 0),
        (265, b"\xe8", "read_handle", "READ_FILE", "read_handle", 208, 0),
        (276, b"\xe9", "return_five", "RETURN_SAVED", "install_serial_vectors", 255, 249)),
    "sector_and_input": tuple(
        (site, b"\xe8", "point_in_sector", "POINT_IN_SECTOR", "point_in_sector", 224, 0)
        for site in (37, 108, 149)),
    "drag_point": (
        (58, b"\xe8", "previous_wall", "LOCAL_PUBLIC", "drag_point", 234, 177),
        (78, b"\xe8", "previous_wall", "LOCAL_PUBLIC", "drag_point", 234, 177),
        (222, b"\x0f\x8f", "return_wall", "RETURN_GREATER", "wall_vertex_return", 7, 0),
        (230, b"\xe9", "return_wall", "RETURN_SAVED", "wall_vertex_return", 7, 0)),
    "tile_copy": (
        (122, b"\xe8", "load_tile", "LOAD_TILE", "load_tile", 280, 0),
        (146, b"\xe8", "load_tile", "LOAD_TILE", "load_tile", 280, 0)),
    "sprite_movement": (
        (57, b"\xe8", "update_sector", "UPDATE_SECTOR", "sector_and_input", 423, 0),
        (91, b"\xe8", "change_sector", "CHANGE_SPRITE_SECTOR", "sprite_lists", 1183, 0x3ff),
        (243, b"\xe8", "clip_move", "CLIP_MOVE", "clip_move", 841, 0),
        (273, b"\xe8", "change_sector", "CHANGE_SPRITE_SECTOR", "sprite_lists", 1183, 0x3ff)),
}


def shared_engine_exit(blob, pages, data_at, position, restore_ebp):
    five = position("install_serial_vectors", 255) + 249
    if blob[data_at+five:data_at+five+6] != bytes.fromhex("5f5e5a595bc3"):
        raise ValueError("Unexpected five-register return")
    require_no_intersecting_fixups(pages, five, 6)
    if not restore_ebp:
        return five
    six = position("initialize_art", 743) + 737
    if blob[data_at+six:data_at+six+1] != b"\x5d":
        raise ValueError("Missing EBP restore")
    require_no_intersecting_fixups(pages, six, 1)
    direct_transfer(blob, pages, data_at, six + 1, b"\xe9", five)
    return six


def palette_patch_targets(blob, pages, data_at, position):
    # Both callees still execute in the original renderer. Each takes
    # EAX and writes it to one or more relocated instruction operands.
    a = position("renderer_span_3bbfa", 349)
    b = position("renderer_span_3bd6c", 503)
    columns = position("renderer_columns", 1260)
    shades = [a + i for i in (100, 140, 173, 236, 267, 301, 329)]
    shades.extend(b + i for i in (209, 249, 282, 333, 364, 398, 423))
    for start, targets in ((position("renderer_patch_setup", 309) + 238, shades),
                           (columns + 88, [columns + 131])):
        stores = b"".join(b"\xa3" + dest.to_bytes(4, "little") for dest in targets) + b"\xc3"
        if blob[data_at+start:data_at+start+len(stores)] != stores:
            raise ValueError("Unexpected renderer palette patch targets")
        fixups = {1 + 5 * i: (1, target, 4) for i, target in enumerate(targets)}
        require_canonical_page_fixups(pages, start, len(stores), fixups)


# Calls from the common controls, then the campaign or prologue body.
SHUTDOWN_CALLERS = dict(zip(DOS_ORDER, (
    (5163, 702, "campaign_game_logic", 53068, (5047, 44651)),
    (3795, 799, "prologue_interface_controls", 4335, (336,)),
    (5283, 543, "campaign_game_logic", 52849, (4967, 44409)),
    (3902, 669, "prologue_interface_controls", 4406, (407,)),
), strict=True))


def display_edges(blob, pages, data_at, position, key, stem, start):
    def fixed(site, expected):
        if blob[data_at+site:data_at+site+len(expected)] != expected:
            raise ValueError("Unexpected display exit or interrupt instruction")
        require_no_intersecting_fixups(pages, site, len(expected))

    if stem == "set_vesa_mode":
        direct_transfer(blob, pages, data_at, position("setup_copy_display", 300) + 13, b"\xe8", start)
        tail = shared_engine_exit(blob, pages, data_at, position, False) - 3
        fixed(tail, b"\x83\xc4\x28")
    elif stem == "setup_display":
        if key[1] == "LAART000.DAT":
            size = SHUTDOWN_CALLERS[key][0]
            site = position("early_interface_controls", size) + (1050 if key[0] == "retail-1.00" else 1170)
        else:
            site = position("prologue_sequence", 125) + 116
        direct_transfer(blob, pages, data_at, site, b"\xe8", start)
        shared_engine_exit(blob, pages, data_at, position, False)
    elif stem == "copy_display_buffer":
        direct_transfer(blob, pages, data_at, position("present_frame", 682) + 90, b"\xe8", start)
        if position("write_port_word", 11) != position("runtime_entry", 690) + 2454:
            raise ValueError("Unexpected VGA word output entry")
        fixed(position("wall_visibility", 1481) + 1131, bytes.fromhex("5d5f5e595bc3"))
    elif stem == "setup_copy_display":
        direct_transfer(blob, pages, data_at, position("setup_display", 676) + 48, b"\xe8", start)
        # The stack argument is consumed by a shared print-and-exit path.
        error = position("engine_display_init", 1386) + 1142
        direct_transfer(blob, pages, data_at, error, b"\xe8", position("print_formatted", 36))
        fixed(error + 5, b"\x83\xc4\x04\x31\xc0")
        direct_transfer(blob, pages, data_at, error + 10, b"\xe9", position("terminate_process_chain", 37))
    else:
        size, control, caller, length, sites = SHUTDOWN_CALLERS[key]
        direct_transfer(blob, pages, data_at, position("early_interface_controls", size) + control, b"\xe8", start)
        for site in sites:
            direct_transfer(blob, pages, data_at, position(caller, length) + site, b"\xe8", start)
        init = position("engine_display_init", 1386)
        version = MAP_LOAD_LAYOUT[key][6]
        for site, selector in ((495, 0x52), (541, 0x58), (598, 0x5e)):
            data_reference(blob, pages, data_at, init + site, b"\x66\x89\x15", version + selector, 4)
        runtime = position("runtime_entry", 690)
        fixed(runtime + 641, b"\xfa\xc3")
        fixed(runtime + 688, b"\xfb\xc3")
        fixed(position("serial_init_and_ipx_shutdown", 579) + 523, b"\x53\x51\x52\x31\xc0")


SERIAL_TEMPLATE_SHA256 = "81b5cb9940f252e85e0fa767eba8fcebc66a3a2b9d4aac5dc07b9dcebbaf5f45"
SERIAL_STOP_USERS = dict(zip(DOS_ORDER, (
    ("early_interface_controls", 5163, 599), ("early_interface_controls", 3795, 696),
    ("early_interface_controls", 5283, 1248), ("prologue_interface_controls", 4406, 447),
), strict=True))

NETWORK_CALLERS = {
    "communications_interrupts": (),  # The two entries are installed by address.
    "ipx_init": (("engine_display_init", 1386, 1101, 0),),
    "serial_shutdown": (("engine_shutdown", 253, 29, 0),),
    "ipx_and_serial_send": (("send_game_packet", 412, 387, 0), ("send_game_packet", 412, 102, 617),
                            ("send_game_packet", 412, 125, 617), ("send_game_packet", 412, 148, 617),
                            ("send_game_packet", 412, 160, 617)),
    "send_game_packet": (("control_packets", 373, 72, 0), ("control_packets", 373, 226, 0),
                         ("control_packets", 373, 351, 0)),
    "prepare_serial_buffers": (("ipx_init", 968, 39, 0), ("install_serial_vectors", 255, 129, 0)),
    "dos_memory_and_interrupt": (
        ("ipx_init", 968, 49, 0), ("prepare_serial_buffers", 177, 8, 0),
        ("ipx_init", 968, 956, 64), ("ipx_and_serial_send", 758, 606, 64),
        ("ipx_nodes", 723, 313, 64), ("ipx_nodes", 723, 429, 64), ("ipx_nodes", 723, 532, 64)),
    "serial_init_and_ipx_shutdown": (("engine_display_init", 1386, 935, 0), ("engine_shutdown", 253, 43, 523)),
    "control_packets": (("receive_game_packet", 1032, 732, 0),),
    "ipx_nodes": (("ipx_init", 968, 558, 0), ("control_packets", 373, 130, 0),
                  ("control_packets", 373, 282, 0), ("control_packets", 373, 300, 0),
                  ("control_packets", 373, 318, 577)),
}


def network_edges(blob, pages, data_at, position, key, stem, start):
    def fixed(site, expected):
        if blob[data_at+site:data_at+site+len(expected)] != expected:
            raise ValueError("Unexpected network setup or return sequence")
        require_no_intersecting_fixups(pages, site, len(expected))

    for owner, size, site, entry in NETWORK_CALLERS[stem]:
        direct_transfer(blob, pages, data_at, position(owner, size) + site, b"\xe8", start + entry)
    if stem == "communications_interrupts":
        for caller, size in (("ipx_init", 968), ("install_serial_vectors", 255)):
            site, _, _, entry, opcode = NETWORK_HANDLERS[caller]
            operand = position(caller, size) + site
            check_handler_address(blob, pages, data_at, operand, opcode, start + entry)
        # The audio IRQ also acknowledges the PIC. The timer joins after the OUT.
        if position("acknowledge_audio_interrupt", 16) != start + 588:
            raise ValueError("Wrong PIC acknowledgement placement")
        fixed(start + 588, bytes.fromhex("ba2000000089d0ee0fa90fa1071f61cf"))
        direct_transfer(blob, pages, data_at, position("audio_interrupt", 165) + 160, b"\xe9", start + 588)
        direct_transfer(blob, pages, data_at, position("timer", 626) + 621, b"\xe9", start + 596)
    elif stem == "ipx_init":
        # The shutdown path supplies the saved selector as well as the offset.
        data_reference(blob, pages, data_at, position("serial_init_and_ipx_shutdown", 579) + 550,
                       b"\x66\x8b\x0d", MAP_LOAD_LAYOUT[key][6] + 0x64, 4)
        fixed(start + 424, bytes.fromhex("b81c0000008cc9"))
    elif stem == "serial_shutdown":
        owner, size, site = SERIAL_STOP_USERS[key]
        data_reference(blob, pages, data_at, position(owner, size) + site,
                       b"\x80\x3d", MAP_LOAD_LAYOUT[key][6] - 0x507b8, 4)
    elif stem == "prepare_serial_buffers":
        fixed(position("animation_register", 153) + 38, bytes.fromhex("89c85a595bc3"))
    elif stem == "dos_memory_and_interrupt":
        fixed(start + 249, bytes.fromhex("fc8cd88ec0"))
        fixed(start + 259, bytes.fromhex("83c42c5f5ec20c00"))
    elif stem == "serial_init_and_ipx_shutdown":
        data_reference(blob, pages, data_at, position("ipx_init", 968) + 410,
                       b"\x66\x89\x15", MAP_LOAD_LAYOUT[key][6] + 0x64, 4)
        runtime = position("runtime_entry", 690)
        fixed(runtime + 641, b"\xfa\xc3")
        fixed(runtime + 688, b"\xfb\xc3")
    elif stem == "ipx_nodes":
        tail = shared_engine_exit(blob, pages, data_at, position, True)
        fixed(tail - 3, bytes.fromhex("83c404"))
    elif stem == "control_packets":
        # Both exported broadcast helpers survive without direct callers.
        # The leave helper jumps back into the join helper's send sequence.
        fixed(start + 330, bytes.fromhex("535283ec04c60424fd"))
        fixed(start + 362, bytes.fromhex("535283ec04c60424ffebde"))
        if start + 373 != position("vertical_bounds", 1225):
            raise ValueError("Wrong end of network controls")


# Archive calls in both games, plus the campaign's standalone file commands.
MAP_CALLERS = dict(zip(DOS_ORDER, (
    ("campaign_game_logic", 53068, 328, 279, 40721),
    ("prologue_interface_controls", 4335, 483, None, None),
    ("campaign_game_logic", 52849, 330, 281, 40467),
    ("prologue_interface_controls", 4406, 554, None, None),
), strict=True))


def map_edges(blob, pages, data_at, position, key, stem, start):
    owner, size, archive, load, save = MAP_CALLERS[key]
    call = {"load_map": archive, "load_map_file": load, "save_map_file": save}[stem]
    if call is not None:
        direct_transfer(blob, pages, data_at, position(owner, size) + call, b"\xe8", start)
    if stem == "load_map":
        # This call uses the byte-count entry despite the old CLEAR_DWORDS label.
        entry = position("fill_pattern", 140)
        if blob[data_at+entry:data_at+entry+2] != b"\x0b\xc9":
            raise ValueError("Wrong archive visibility fill entry")
        require_no_intersecting_fixups(pages, entry, 2)
        return
    # In the prologue both file routines survive without a campaign caller.
    first = position("draw_translucent_pass", 254) + 254
    if (position("load_map_file", 428) != first or position("save_map_file", 408) != first + 428
            or position("initialize_engine_tables", 254) != first + 428 + 408):
        raise ValueError("Unexpected map file boundaries")
    tail = position("draw_wall_columns", 2801) + 2795
    if blob[data_at+tail:data_at+tail+6] != bytes.fromhex("5d5f5ec20800"):
        raise ValueError("Wrong map file argument cleanup")
    require_no_intersecting_fixups(pages, tail, 6)


# The prologues retain the sector walk but contain no direct calls to it.
VISIBILITY_CALLERS = dict(zip(DOS_ORDER, (
    (53068, (12397, 20146, 20645, 26820)), None,
    (52849, (12263, 19969, 20468, 26593)), None,
), strict=True))


def visibility_edges(blob, pages, data_at, position, key, start):
    if (position("divide_error", 69) + 69 != start or position("hit_scan", 1632) != start + 380):
        raise ValueError("Incorrect visibility boundaries")
    if VISIBILITY_CALLERS[key]:
        size, sites = VISIBILITY_CALLERS[key]
        owner = position("campaign_game_logic", size)
        for site in sites:
            direct_transfer(blob, pages, data_at, owner + site, b"\xe8", start)
    tail = position("tile_copy", 318) + 312
    if blob[data_at+tail:data_at+tail+6] != bytes.fromhex("5d5f5ec21000"):
        raise ValueError("Wrong visibility register and argument cleanup")
    require_no_intersecting_fixups(pages, tail, 6)


# Only the prologues draw status messages directly. The number
# formatter, retained in all four engines, has no surviving caller.
ATLAS_CALLERS = dict(zip(DOS_ORDER, (
    None, (2439, (2340, 2367, 2430)), None, (2262, (2163, 2190, 2253)),
), strict=True))


def atlas_edges(blob, pages, data_at, position, key, stem, start):
    atlas = position("draw_atlas_text", 610)
    number = position("draw_number", 471)
    if (start != (number if stem == "draw_number" else atlas)
            or position("tile_copy", 318) + 318 != atlas or atlas + 610 != number
            or number + 471 != position("draw_masked_pass", 847)):
        raise ValueError("Unexpected text routine boundaries")
    direct_transfer(blob, pages, data_at, number + 458, b"\xe8", atlas)
    if ATLAS_CALLERS[key]:
        length, sites = ATLAS_CALLERS[key]
        caller = position("early_video_interface", length)
        for site in sites:
            direct_transfer(blob, pages, data_at, caller + site, b"\xe8", atlas)
    planar_return(blob, pages, data_at, position)


def planar_return(blob, pages, data_at, position):
    tail = position("timing_and_box_test", 365) + 359
    if blob[data_at+tail:data_at+tail+6] != bytes.fromhex("5d5f5ec20400"):
        raise ValueError("Incorrect planar argument cleanup")
    require_no_intersecting_fixups(pages, tail, 6)
    return tail


def intro_position(position, length):
    # The intro and the sound helper are two builds of the same source.
    intro = position("prologue_input", 1159) + 1159
    if position("timer", 626) != intro + length + 97:
        raise ValueError("Wrong prologue intro span")
    return intro


def timing_edges(blob, pages, data_at, position, key, start):
    # Both entries survive in both games. The renderer also enters the
    # callee-pop epilogue directly, without executing either function.
    if (position("report_profile", 500) + 500 != start or position("screen_capture", 1265) != start + 365
            or planar_return(blob, pages, data_at, position) != start + 359):
        raise ValueError("Wrong timing and square-test boundaries")
    retail = key[0] == "retail-1.00"
    reset = [("engine_display_init", 1386, 1017)]
    if key[1] == "LAART000.DAT":
        if retail:
            reset.extend((("main_initialize", 398, 352), ("early_interface_controls", 5163, 461)))
            tests = ("campaign_game_logic", 53068, 15487, 16009)
        else:
            reset.extend((("main_initialize", 391, 345), ("early_interface_controls", 5283, 420)))
            tests = ("campaign_game_logic", 52849, 15353, 15875)
    else:
        length = 1683 if retail else 1641
        reset.append(("main_initialize", 63, 37))
        intro = intro_position(position, length)
        for site in (52, 1216 if retail else 1195):
            direct_transfer(blob, pages, data_at, intro + site, b"\xe8", start)
        tests = ("prologue_sector_tags", 5240 if retail else 5242, 2586, 3108)
    for owner, size, site in reset:
        direct_transfer(blob, pages, data_at, position(owner, size) + site, b"\xe8", start)
    caller = position(*tests[:2])
    for site in tests[2:]:
        direct_transfer(blob, pages, data_at, caller + site, b"\xe8", start + 52)
    for owner, size in (("draw_atlas_text", 610), ("draw_number", 471), ("draw_world_sprite", 2024),
                        ("draw_screen_tile", 996), ("draw_vga_line", 1460), ("draw_map_grid", 718),
                        ("draw_automap", 3112), ("draw_projected_sprite", 1403)):
        direct_transfer(blob, pages, data_at, position(owner, size) + size - 5, b"\xe9", start + 359)


def capture_edges(blob, pages, data_at, position, key, start):
    if (position("timing_and_box_test", 365) + 365 != start
            or position("point_in_sector", 224) != start + 1265):
        raise ValueError("Unexpected capture boundaries")
    if key == ("retail-1.00", "LTART000.DAT"):
        intro = intro_position(position, 1683)
        for site in (114, 1291):
            direct_transfer(blob, pages, data_at, intro + site, b"\xe8", start + 224)
    # The pixel reader jumps to the five-register exit. The writer
    # reaches it through the additional EBP restore in initialize_art.
    shared_engine_exit(blob, pages, data_at, position, True)
    data_reference(blob, pages, data_at, position("present_frame", 682) + 26,
                   b"\xa1", ENGINE_DATA_LAYOUT[key][0] + 219, 2)


# The four builds initialize the same engine seed from different callers.
ENGINE_SEED_WRITES = dict(zip(DOS_ORDER, (
    ("campaign_game_logic", 53068, 217), ("prologue_interface_controls", 4335, 438),
    ("campaign_game_logic", 52849, 219), ("prologue_interface_controls", 4406, 509),
), strict=True))
SCREEN_STRLEN = dict(zip(DOS_ORDER, (0x6989, 0x69c8, 0x6976, 0x69b2), strict=True))


# The setup UI and the map load path call different entries in this object.
VIEW_CALLERS = dict(zip(DOS_ORDER, (
    (("early_interface_controls", 5163, 1069), ("campaign_game_logic", 53068, 353)),
    (("prologue_interface_controls", 4335, 4322), ("prologue_interface_controls", 4335, 575)),
    (("early_interface_controls", 5283, 1189), ("campaign_game_logic", 52849, 355)),
    (("prologue_interface_controls", 4406, 4393), ("prologue_interface_controls", 4406, 646)),
), strict=True))


def view_edges(blob, pages, data_at, position, key, start):
    direct_transfer(blob, pages, data_at, position("initialize_engine_tables", 254) + 238, b"\xe8", start)
    for (owner, size, site), entry in zip(VIEW_CALLERS[key], (191, 434), strict=True):
        direct_transfer(blob, pages, data_at, position(owner, size) + site, b"\xe8", start + entry)
    shared_engine_exit(blob, pages, data_at, position, True)


SPLIT_MODE_CALLERS = dict(zip(DOS_ORDER, (
    ("campaign_game_logic", 53068, 35169), ("prologue_player", 5959, 5577),
    ("campaign_game_logic", 52849, 34916), ("prologue_player", 5959, 5577),
), strict=True))


def grid_edges(blob, pages, data_at, position, key):
    line = position("draw_vga_line", 1460)
    modes = position("vga_modes", 571)
    grid = position("draw_map_grid", 718)
    automap = position("draw_automap", 3112)
    if line + 1460 != modes or modes + 571 != grid or grid + 718 != automap:
        raise ValueError("Unexpected planar display boundaries")
    direct_transfer(blob, pages, data_at, automap + 58, b"\xe8", grid)
    direct_transfer(blob, pages, data_at, grid + 679, b"\xe8", line)
    for site in (614, 649, 683, 717, 741, 2859, 3039, 3069, 3099):
        direct_transfer(blob, pages, data_at, automap + site, b"\xe8", line)
    direct_transfer(blob, pages, data_at, automap + 36, b"\xe8", modes + 490)
    owner, size, call = SPLIT_MODE_CALLERS[key]
    direct_transfer(blob, pages, data_at, position(owner, size) + call, b"\xe8", modes + 181)
    # Both entries discard a single stacked argument in the box test tail.
    tail = planar_return(blob, pages, data_at, position)
    direct_transfer(blob, pages, data_at, line + 1455, b"\xe9", tail)
    direct_transfer(blob, pages, data_at, grid + 713, b"\xe9", tail)
    height = MAP_LOAD_LAYOUT[key][6] - 0x5a4
    for field, rows in ((56, 350), (467, 336)):
        data_reference(blob, pages, data_at, modes + field, b"\xc7\x05", height, 4)
        initial = data_at + modes + field + 4
        if blob[initial:initial+4] != rows.to_bytes(4, "little"):
            raise ValueError("Incorrect planar mode height")
        require_no_intersecting_fixups(pages, modes + field + 4, 4)


def font_edges(blob, pages, data_at, position, key, stem, start):
    planar = position("draw_planar_text", 807)
    screen = position("screen_text_and_projection", 535)
    # Only the padded status message calls the planar entry. No other
    # direct calls survive, so require the surrounding modules as well.
    if (start != (planar if stem == "draw_planar_text" else screen)
            or position("draw_automap", 3112) + 3112 != planar or planar + 807 != screen
            or screen + 535 != position("ipx_init", 968)):
        raise ValueError("Wrong planar and screen text boundaries")
    direct_transfer(blob, pages, data_at, planar + 795, b"\xe8", planar)
    tail = position("draw_wall_columns", 2801) + 2795
    if blob[data_at+tail:data_at+tail+6] != bytes.fromhex("5d5f5ec20800"):
        raise ValueError("Unexpected font argument cleanup")
    require_no_intersecting_fixups(pages, tail, 6)
    if stem == "screen_text_and_projection":
        owner, size, site = ENGINE_SEED_WRITES[key]
        field = position(owner, size) + site
        data_reference(blob, pages, data_at, field, b"\xc7\x05", MAP_LOAD_LAYOUT[key][6] + 0x30, 4)
        if blob[data_at+field+4:data_at+field+8] != (17).to_bytes(4, "little"):
            raise ValueError("Unexpected Build random seed")
        require_no_intersecting_fixups(pages, field+4, 4)


def keyboard_edges(blob, pages, data_at, position, key, start):
    timer = position("timer", 626)
    if timer + 626 != start or shared_engine_exit(blob, pages, data_at, position, True) != start + 0x7176:
        raise ValueError("Wrong keyboard tick boundaries")
    for offset in (261, 524):
        direct_transfer(blob, pages, data_at, timer + offset, b"\xe8", start)
    # Both games read the low byte of the three signed 32-bit axes.
    if key[1] == "LAART000.DAT":
        caller, length = MOVEMENT_CALLERS[key][:2]
        first = position(caller, length) + (41191 if key[0] == "retail-1.00" else 40937)
    else:
        first = position("prologue_input", 1159) + 15
    for offset, axis in ((0, 0x3c), (11, 0x38), (22, 0x34)):
        data_reference(blob, pages, data_at, first + offset, b"\xa0", MAP_LOAD_LAYOUT[key][6] + axis, 4)


# Player array bases and call opcodes. The update has two slots per
# coordinate, the release has four. The sector array is always separate.
CLIP_PLAYERS = {
    ("retail-1.00", "LAART000.DAT"): (0x493c, 16, 0x872c, (28025, 28331, 28987)),
    ("patched-1994-11-04", "LAART000.DAT"): (0x704c, 8, 0xae34, (27799, 28103, 28767)),
    ("retail-1.00", "LTART000.DAT"): (0x4f9c, 16, 0x8dc4, (444, 861)),
    ("patched-1994-11-04", "LTART000.DAT"): (0x71b0, 8, 0xafdc, (444, 861)),
}


def clip_move_callers(blob, pages, data_at, position, key, start):
    # Check all pointer arguments to the no-alias movement routine.
    base, stride, sector, calls = CLIP_PLAYERS[key]
    player = MOVEMENT_CALLERS[key][:2] if key[1] == "LAART000.DAT" else ("prologue_player", 5959)
    for site, back in zip(calls, (30, 26, 25)[-len(calls):], strict=True):
        call = position(*player) + site
        direct_transfer(blob, pages, data_at, call, b"\xe8", start)
        data_reference(blob, pages, data_at, call - back, b"\x81\xc1" if back == 26 else b"\xb9", sector, 2)
        for n, opcode in enumerate((b"\x05", b"\xba", b"\xbb")):
            data_reference(blob, pages, data_at, call - 4 - 7*n, opcode, base + stride*n, 2)

    # Sprite X/Y are adjacent dwords. The two remaining pointers select
    # different stack locals. The exit restores three registers and pops
    # the six stack arguments common to all callers.
    move = position("sprite_movement", 372) + 242
    direct_transfer(blob, pages, data_at, move, b"\xe8", start)
    data_reference(blob, pages, data_at, move - 17, b"\xb8", MAP_LOAD_LAYOUT[key][-1], 4)
    for site, code in ((move - 13, "01f08d50048d5c241c8d4c2424"),
                       (position("near_tag", 1535) + 1529, "5d5f5ec21800")):
        expected = bytes.fromhex(code)
        if blob[data_at+site:data_at+site+len(expected)] != expected:
            raise ValueError("Wrong clip movement arguments or shared return")
        require_no_intersecting_fixups(pages, site, len(expected))


def movement_edges(blob, pages, data_at, position, key, stem, start, fragment):
    caller, length, setter, mover, drag, previous = MOVEMENT_CALLERS[key]
    if stem in NETWORK_CALLERS:
        network_edges(blob, pages, data_at, position, key, stem, start)
    elif stem == "clip_move":
        clip_move_callers(blob, pages, data_at, position, key, start)
    elif stem == "clip_trace":
        # With -oa the two output addresses must be independent. The trace
        # pushes &y then &x, so the second LEA includes a four-byte bias.
        move = position("clip_move", 841)
        for site, entry, setup in (
                (591, 0, "8d44241c8d54241889cb"),
                (211, 351, "8d442410508d442418508b54240c8b128b4424108b008b5c244c89e9")):
            setup = bytes.fromhex(setup)
            end = move + site
            if blob[data_at+end-len(setup):data_at+end] != setup:
                raise ValueError("Unexpected clip movement arguments")
            require_no_intersecting_fixups(pages, end-len(setup), len(setup))
            direct_transfer(blob, pages, data_at, end, b"\xe8", start + entry)
        # The nudge borrows a complete frame cleanup. The trace releases
        # its 52 bytes locally and jumps straight to the saved registers.
        for tail, cleanup in ((position("draw_flat_planes", 2148) + 2140, "83c4105d5f5e59c3"),
                              (position("draw_wall_columns", 2801) + 2795, "5d5f5ec20800")):
            cleanup = bytes.fromhex(cleanup)
            if blob[data_at+tail:data_at+tail+len(cleanup)] != cleanup:
                raise ValueError("Unexpected clip-line shared return")
            require_no_intersecting_fixups(pages, tail, len(cleanup))
    elif stem == "project_wall_span":
        scanner = position("wall_visibility", 1481)
        direct_transfer(blob, pages, data_at, scanner + 95, b"\xe8", start)
        tail = scanner + 1128
        cleanup = bytes.fromhex("83c4245d5f5e595bc3")
        if blob[data_at+tail:data_at+tail+len(cleanup)] != cleanup:
            raise ValueError("Unexpected wall projection cleanup")
        require_no_intersecting_fixups(pages, tail, len(cleanup))
    elif stem == "draw_rooms":
        if key[1] == "LAART000.DAT":
            owner, length = SHUTDOWN_CALLERS[key][2:4]
            site = 35640 if key[0] == "retail-1.00" else 35387
        else:
            owner, length, site = "prologue_view", 789, 327
        direct_transfer(blob, pages, data_at, position(owner, length) + site, b"\xe8", start)
        palette_patch_targets(blob, pages, data_at, position)
        # The first 256 bytes hold a temporary palette during setup. The
        # scratch area is also used for PCX rows and one byte per group.
        mv = MAP_LOAD_LAYOUT[key][6]
        scratch = mv + ENGINE_STATE["effect_remap"][1]
        if scratch + ENGINE_STATE["effect_remap"][2] != mv + ENGINE_STATE["tile_archive"][1]:
            raise ValueError("Unexpected temporary buffer extent")
        data_reference(blob, pages, data_at, position("setup_effect_palette", 308) + 82, b"\xba", scratch, 4)
        data_reference(blob, pages, data_at, position("initialize_art", 743) + 469, b"\x88\x82", scratch + 4096, 4)
    elif stem == "keyboard_axes":
        keyboard_edges(blob, pages, data_at, position, key, start)
    elif stem == "view_window":
        view_edges(blob, pages, data_at, position, key, start)
    elif stem in ("draw_vga_line", "draw_map_grid", "vga_modes"):
        grid_edges(blob, pages, data_at, position, key)
    elif stem in ("draw_planar_text", "screen_text_and_projection"):
        font_edges(blob, pages, data_at, position, key, stem, start)
    elif stem in ("draw_number", "draw_atlas_text"):
        atlas_edges(blob, pages, data_at, position, key, stem, start)
    elif stem == "screen_capture":
        capture_edges(blob, pages, data_at, position, key, start)
    elif stem == "can_see":
        visibility_edges(blob, pages, data_at, position, key, start)
    elif stem == "report_profile":
        # No surviving call. Both exits go back to the preceding ART loader.
        if (shared_engine_exit(blob, pages, data_at, position, True) != start - 6
                or position("timing_and_box_test", 365) != start + 500):
            raise ValueError("Wrong profiling routine boundaries")
    elif stem in ("load_map", "load_map_file", "save_map_file"):
        map_edges(blob, pages, data_at, position, key, stem, start)
    elif stem in ("set_vesa_mode", "setup_copy_display", "engine_shutdown", "setup_display", "copy_display_buffer"):
        display_edges(blob, pages, data_at, position, key, stem, start)
    elif stem == "initialize_engine_tables":
        direct_transfer(blob, pages, data_at, position("engine_display_init", 1386) + 213, b"\xe8", start)
    elif stem == "draw_translucent_pass":
        direct_transfer(blob, pages, data_at, position("draw_masked_wall", 1708) + 1695, b"\xe8", start)
    elif stem == "drag_point":
        direct_transfer(blob, pages, data_at, position(caller, length) + drag, b"\xe8", start)
        owner, size = SPRITE_CALLS[key][:2]
        direct_transfer(blob, pages, data_at, position(owner, size) + previous, b"\xe8", start + 177)
        tail = position("wall_vertex_return", 7)
        if blob[data_at+tail:data_at+tail+7] != bytes.fromhex("89d85e5a595bc3"):
            raise ValueError("Unexpected previous-wall return sequence")
        require_no_intersecting_fixups(pages, tail, 7)
    elif stem == "load_palette":
        direct_transfer(blob, pages, data_at, position("engine_display_init", 1386) + 1060, b"\xe8", start)
        shared_engine_exit(blob, pages, data_at, position, False)
        palette_patch_targets(blob, pages, data_at, position)
    elif stem == "remap_palette":
        for site in (86, 101):
            direct_transfer(blob, pages, data_at, position("setup_effect_palette", 308) + site, b"\xe8", start)
        tail = position("wall_visibility", 1481) + 1131
        if blob[data_at+tail:data_at+tail+6] != bytes.fromhex("5d5f5e595bc3"):
            raise ValueError("Unexpected palette remap return sequence")
        require_no_intersecting_fixups(pages, tail, 6)
    elif stem == "setup_effect_palette":
        direct_transfer(blob, pages, data_at, position("setup_display", 676) + 166, b"\xe8", start)
    elif stem == "install_serial_vectors":
        direct_transfer(blob, pages, data_at, position("serial_init_and_ipx_shutdown", 579) + 43, b"\xe8", start)
        if shared_engine_exit(blob, pages, data_at, position, False) != start + 249:
            raise ValueError("Missing shared serial exit")
    elif stem == "restore_serial_vectors":
        direct_transfer(blob, pages, data_at, position("serial_shutdown", 271) + 262, b"\xe8", start)
    elif stem == "initialize_art":
        length, *calls = ((2210, 1784, 1912, 2029), (2439, 1784, 1912, 2029),
                          (2054, 1741, 1815, 1878), (2262, 1740, 1814, 1877))[DOS_ORDER.index(key)]
        video = position("early_video_interface", length)
        for site in calls:
            direct_transfer(blob, pages, data_at, video + site, b"\xe8", start)
        # EBX, ECX, EDX, ESI, EDI, EBP and the archive number are saved.
        # EAX carries the result while the caller's stack is restored.
        art = blob[data_at+start:data_at+start+743]
        if (art[:9] != bytes.fromhex("53515256575583ec04")
                or art[732:739] != bytes.fromhex("89d083c4045de9")
                or shared_engine_exit(blob, pages, data_at, position, True) != start + 737):
            raise ValueError("Unexpected art initialization frame or shared exit")
        if art[269:272] != b"\x89\xc8\xba" or art[276:282] != b"\xbb\x04\0\0\0\xe8":
            raise ValueError("Expected a four-byte tile count read")
    elif stem == "tile_cache":
        for owner, size, site in (("load_palette", 467, 160), ("load_palette", 467, 245),
                                  ("initialize_art", 743, 33), ("remap_palette", 175, 61)):
            direct_transfer(blob, pages, data_at, position(owner, size) + site, b"\xe8", start)
        direct_transfer(blob, pages, data_at, position("load_tile", 280) + 221, b"\xe8", start + 80)
        # No separate caller of the permanent tile entry. It follows the
        # allocator's final branch and ends where the archive loader begins.
        if position("load_tile", 280) != start + 685:
            raise ValueError("Unexpected cache and tile loader boundary")
        shared_engine_exit(blob, pages, data_at, position, True)
    elif stem == "load_tile":
        for site in (121, 145):
            direct_transfer(blob, pages, data_at, position("tile_copy", 318) + site, b"\xe8", start)
        shared_engine_exit(blob, pages, data_at, position, False)
    elif stem == "sector_and_input":
        direct_transfer(blob, pages, data_at, position("sprite_movement", 372) + 56, b"\xe8", start)
        rotate = (15286, 2385, 15152, 2385)[DOS_ORDER.index(key)]
        direct_transfer(blob, pages, data_at, position(caller, length) + rotate, b"\xe8", start + 182)
        if caller == "campaign_game_logic":
            mouse = position(caller, length) + (41280 if key[0] == "retail-1.00" else 41026)
        else:
            mouse = position("prologue_input", 1159) + 104
        direct_transfer(blob, pages, data_at, mouse, b"\xe8", start + 382)
        # The last public has no direct caller. The BIOS vector and return
        # close the same CODE record as the mouse driver interface.
        if blob[data_at+start+420:data_at+start+423] != b"\xcd\x05\xc3":
            raise ValueError("Unexpected print screen vector")
    elif stem == "sprite_movement":
        direct_transfer(blob, pages, data_at, position(caller, length) + setter, b"\xe8", start)
        if mover is not None:
            direct_transfer(blob, pages, data_at, position(caller, length) + mover, b"\xe8", start + 103)
    elif stem == "tile_copy":
        # No direct caller in either game. Check both boundaries independently.
        if position("wall_vertex_return", 7) + 7 != start or position("draw_atlas_text", 610) != start + 318:
            raise ValueError("Unexpected tile copy boundaries")
    operands = {b.offset: b for b in fragment.bindings if b.kind == "rel32"}
    calls = []
    for site, opcode, name, define, owner, size, entry in ENGINE_TRANSFERS[stem]:
        symbol = name if name == "__GETDS" else f"lot7p_{name}_"
        source = f"src/game/{owner}.asm"
        if operands.pop(site, None) != Mixed32Binding("rel32", site, symbol, define, source):
            raise ValueError("Unexpected engine control transfer")
        target = position(owner, size) + entry
        direct_transfer(blob, pages, data_at, start + site - len(opcode), opcode, target)
        calls.append(dict(offset=site, symbol=symbol, target_source=source,
                          code_offset=target, target_source_offset=entry))
    if operands:
        raise ValueError("Unaccounted engine control transfer")
    return calls


def engine_edges(blob, pages, data_at, manifest, image, key, stem, start, fragment):
    def position(owner, size):
        return complete_placement(image, manifest, f"src/game/{owner}.asm", size) - data_at

    if stem in ENGINE_TRANSFERS:
        return movement_edges(blob, pages, data_at, position, key, stem, start, fragment)
    if stem == "measure_retrace":
        direct_transfer(blob, pages, data_at, position("setup_display", 676) + 86, b"\xe8", start)
        if position("copy_display_buffer", 161) + 161 != start or position("setup_effect_palette", 308) != start + 132:
            raise ValueError("Wrong retrace measurement boundaries")
    if stem == "angle_and_sqrt":
        if position("wall_vertex_return", 7) != start + 345:
            raise ValueError("Wrong shared wall and square-root return")
        caller, length, angle, table = ANGLE_CALLERS[key]
        origin = position(caller, length)
        direct_transfer(blob, pages, data_at, origin + angle, b"\xe8", start)
        direct_transfer(blob, pages, data_at, origin + table, b"\xe8", start + 230)
        direct_transfer(blob, pages, data_at, position("initialize_engine_tables", 254) + 23, b"\xe8", start + 290)
    elif stem == "intersect_segments":
        # All three walks precede the helper in every game image.
        cursor = start
        for owner, length, call in (("near_tag", 1535, 532), ("hit_scan", 1632, 346), ("can_see", 380, 212)):
            cursor -= length
            if position(owner, length) != cursor:
                raise ValueError("Displaced segment intersection caller")
            direct_transfer(blob, pages, data_at, cursor + call, b"\xe8", start)
        if position("drag_point", 234) != start + 563:
            raise ValueError("Wrong segment intersection boundary")
    elif stem == "timing_and_box_test":
        timing_edges(blob, pages, data_at, position, key, start)
    elif stem in ("animation_register", "animation_advance"):
        size, find, register, caller, length, tick = ANIMATION_CALLS[key]
        if stem == "animation_register":
            controls = position("early_interface_controls", size)
            direct_transfer(blob, pages, data_at, controls + find, b"\xe8", start)
            direct_transfer(blob, pages, data_at, controls + register, b"\xe8", start + 44)
        else:
            direct_transfer(blob, pages, data_at, position(caller, length) + tick, b"\xe8", start)
    elif stem == "init_packet_checksum":
        direct_transfer(blob, pages, data_at, position("engine_display_init", 1386) + 680, b"\xe8", start)
    if stem not in ENGINE_RETURNS:
        return []
    offset, symbol, owner, entry = ENGINE_RETURNS[stem]
    source = f"src/game/{owner}.asm"
    operands = {b.offset: b for b in fragment.bindings if b.kind == "rel32"}
    calls = []
    if stem == "sprite_lists":
        calls = sprite_edges(blob, pages, data_at, position, key, start, operands)
    if (len(operands) != 1 + len(calls)
            or operands.get(offset) != Mixed32Binding("rel32", offset, symbol, "RETURN_SAVED", source)):
        raise ValueError("Incorrect shared engine return binding")
    target = shared_engine_exit(blob, pages, data_at, position, stem == "animation_advance")
    direct_transfer(blob, pages, data_at, start + offset - 1, b"\xe9", target)
    return [dict(offset=offset, symbol=symbol, target_source=source, code_offset=target,
                 target_source_offset=entry), *calls]


def data_reference(blob, pages, data_at, start, opcode, target, width):
    site = data_at + start
    if (blob[site-len(opcode):site] != opcode or blob[site:site+4] != target.to_bytes(4, "little")):
        raise ValueError("Unexpected absolute data reference")
    require_canonical_page_fixups(pages, start, 4, {0: (2, target, width)})


def engine_layout(key, stem):
    mapping = MAP_LOAD_LAYOUT[key]
    anchors = {"MAP_VERSION": mapping[6], "SECTOR_COUNT": mapping[8],
               "SECTORS": mapping[-2], "SPRITES": mapping[-1]}
    if stem == "prepare_serial_buffers":
        delta = ENGINE_SPANS[stem][0]
        error, printer = IPX_INIT_LAYOUT[key][:2]
        anchors.update(ALLOCATION_ERROR=error + 0x29, PRINT_ERROR=printer + 0x44d7 - delta,
                       SERIAL_TEMPLATE=ENGINE_DATA_LAYOUT[key][0] + 0x221,
                       COPY_BYTES=COMMUNICATIONS_COPY_OFFSETS[key] + 0x4bf1 - delta)
    if stem == "ipx_init":
        error, printer, get_vector, _, timer = IPX_INIT_LAYOUT[key]
        anchors.update(ALLOC_FAILURE=error, PRINT_ERROR=printer, GET_INTERRUPT_VECTOR=get_vector,
                       TIMER_HANDLER=timer)
    if stem == "draw_rooms":
        start = mapping[0] + mapping[3] + ENGINE_SPANS[stem][0]
        anchors.update(MODE_HEIGHT=ENGINE_DATA_LAYOUT[key][0] + 219,
                       SET_SHADE_TABLE=MATH_ANCHORS[key][0] + 0x7d8 - start)
    if stem in ("vga_modes", "setup_display", "copy_display_buffer"):
        anchors["MODE_HEIGHT"] = ENGINE_DATA_LAYOUT[key][0] + 219
    if stem == "copy_display_buffer":
        # __GETDS and the word output entry are runtime offsets 608 and 2454.
        restore_ds = RESTORE_DS_OFFSETS[key] + 0x5fb
        anchors["WRITE_PORT_WORD"] = restore_ds - 608 + 2454 - ENGINE_SPANS[stem][0]
    if stem == "screen_text_and_projection":
        anchors["STRING_LENGTH"] = SCREEN_STRLEN[key]
    if stem == "screen_capture":
        anchors.update(MODE_HEIGHT=ENGINE_DATA_LAYOUT[key][0] + 219, CAPTURE_NAME=IPX_INIT_LAYOUT[key][0] - 0x4c)
    if stem in ("can_see", "clip_move", "clip_trace"):
        anchors["SECTOR_QUEUE"] = mapping[6] - 0xd4d4c
    if stem == "report_profile":
        anchors.update(ENGINE_LABELS=ENGINE_DATA_LAYOUT[key][0], ROW_FORMAT=IPX_INIT_LAYOUT[key][0] - 0x96,
                       PRINT_FORMATTED=ART_RUNTIME_OFFSETS[key][1] + 0x366 - 0x2e7)
    if stem == "communications_interrupts":
        anchors["RESTORE_DS"] = RESTORE_DS_OFFSETS[key] + 0x5fb - ENGINE_SPANS[stem][0]
    if stem in ("serial_shutdown", "send_game_packet", "communications_interrupts"):
        anchors["READ_PORT"] = IPX_INIT_LAYOUT[key][1] - 0x979 + 0x4ae2 - ENGINE_SPANS[stem][0]
    if stem in ("ipx_nodes", "ipx_and_serial_send"):
        anchors["COPY_BYTES"] = COMMUNICATIONS_COPY_OFFSETS[key] + 0x4bf1 - ENGINE_SPANS[stem][0]
    if stem in ("serial_init_and_ipx_shutdown", "ipx_init", "serial_shutdown", "send_game_packet"):
        anchors["INTERRUPT_GUARD"] = IPX_INIT_LAYOUT[key][3] - 2 + 0x44d7 - ENGINE_SPANS[stem][0]
    if stem == "load_map":
        resources = dict(zip(RESOURCE_SYMBOLS, MAIN_RESOURCES[key], strict=True))
        anchors.update(SEEK_STREAM=mapping[1], RESET_SPRITES=mapping[3],
                       MAP_FILE=resources["VOICE_HANDLE"] - 4, MAP_OFFSETS=resources["MAP_OFFSETS"])
    if stem in ("load_map_file", "save_map_file", "screen_capture"):
        anchors["OPEN_FILE"] = TILE_OPEN_OFFSETS[key] + ENGINE_SPANS["load_tile"][0] - ENGINE_SPANS[stem][0]
    if stem == "setup_copy_display":
        anchors["VIDEO_MODE_ERROR"] = MATH_ANCHORS[key][1] - 4008 + 311
    if stem in ("engine_shutdown", "set_vesa_mode", "dos_memory_and_interrupt"):
        delta = ENGINE_SPANS[stem][0]
        anchors["ALLOCATE_BYTES"] = ART_RUNTIME_OFFSETS[key][1] + ENGINE_SPANS["initialize_art"][0] - delta
        if stem == "engine_shutdown":
            anchors["OPEN_FILE"] = TILE_OPEN_OFFSETS[key] + ENGINE_SPANS["load_tile"][0] - delta
            anchors["INTERRUPT_GUARD"] = anchors["OPEN_FILE"] - 49
    if stem == "initialize_engine_tables":
        anchors["TABLES_FILE"] = MATH_ANCHORS[key][1] - 4008
        anchors["OPEN_FILE"] = TILE_OPEN_OFFSETS[key] + ENGINE_SPANS["load_tile"][0] - ENGINE_SPANS[stem][0]
    if stem in ("tile_cache", "initialize_art", "load_palette", "remap_palette", "initialize_engine_tables", "engine_shutdown"):
        anchors["CACHE_BASE"] = ENGINE_DATA_LAYOUT[key][0] + 0xc8
    if stem in ("load_palette", "remap_palette"):
        delta = ENGINE_SPANS[stem][0]
        anchors["ALLOCATE_BYTES"] = ART_RUNTIME_OFFSETS[key][1] + ENGINE_SPANS["initialize_art"][0] - delta
        if stem == "load_palette":
            anchors["OPEN_FILE"] = TILE_OPEN_OFFSETS[key] + ENGINE_SPANS["load_tile"][0] - delta
            # shared_data precedes the math constants and the renderer
            # patch code follows the first binary64 helper by 0x7d8.
            math_code, constants = MATH_ANCHORS[key][:2]
            anchors["PALETTE_FILENAME"] = constants - 4008 + 21
            anchors["SET_SHADE_TABLE"] = math_code + 0x7d8 - (mapping[0] + mapping[3] + delta)
    if stem == "load_tile":
        anchors["OPEN_FILE"] = TILE_OPEN_OFFSETS[key]
    if stem == "initialize_art":
        anchors["OPEN_FILE"] = TILE_OPEN_OFFSETS[key] - 280
        anchors["NORMALIZE_PATH"], anchors["ALLOCATE_BYTES"] = ART_RUNTIME_OFFSETS[key]
    if stem in ("install_serial_vectors", "restore_serial_vectors", "set_vesa_mode", "dos_memory_and_interrupt"):
        # The DOS wrapper follows get_vector by 0x12d. Both interrupt
        # wrappers have moved together in the two executable revisions.
        anchors["DPMI_REGISTERS"] = IPX_INIT_LAYOUT[key][2] + 0x12d + 0x44d7 - ENGINE_SPANS[stem][0]
        if stem == "install_serial_vectors":
            anchors["SERIAL_HANDLER"] = mapping[0] + mapping[3] + 0x4fc8
    return anchors


NETWORK_HANDLERS = {
    "ipx_init": (432, "TIMER_HANDLER", "lot7p_ipx_receive_interrupt_", 0, b"\xbb"),
    "install_serial_vectors": (153, "SERIAL_HANDLER", "lot7p_serial_handler_", 225, b"\xbf"),
}


def check_handler_address(blob, pages, data_at, operand, opcode, target):
    if blob[data_at+operand-len(opcode):data_at+operand+4] != opcode + target.to_bytes(4, "little"):
        raise ValueError("Invalid code reference")
    require_canonical_page_fixups(pages, operand, 4, {0: (1, target, 4)})


def network_handler_target(blob, pages, data_at, manifest, image, stem, start, binding, target):
    source = "src/game/communications_interrupts.asm"
    site, anchor, symbol, entry, opcode = NETWORK_HANDLERS[stem]
    expected = Mixed32Binding("abs32", site, symbol, anchor, source)
    owner = complete_placement(image, manifest, source, 604) - data_at
    handler = blob[data_at+owner+entry:data_at+owner+604]
    if (binding != expected or target != owner + entry
            or not handler.startswith(bytes.fromhex("601e060fa00fa889e5fc"))
            or not handler.endswith(bytes.fromhex("0fa90fa1071f61cf"))):
        raise ValueError("Invalid communications interrupt entry or handler reference")
    if stem == "ipx_init":
        # Both ISRs share the restore sequence and IRETD.
        direct_transfer(blob, pages, data_at, owner + 220, b"\xe9", owner + 596)
    check_handler_address(blob, pages, data_at, start + site, opcode, target)
    return dict(offset=site, symbol=binding.symbol, target_source=source, target_object=1,
                target_offset=target, symbol_addend=0, record_width=4)


def check_engine_text(blob, pages, data_at, text, data, base, stored, length, expected):
    if (text != data + base or base + length > stored
            or blob[data_at+text:data_at+text+length] != expected):
        raise ValueError("Invalid stored engine data")
    require_no_intersecting_fixups(pages, text, length)


def qualify_engine(reference, assembly, fragment):
    from omf_leaf import engine_type, matches_engine
    from build_c import engine_entry

    stem = Path(assembly).stem
    delta, size, sites = ENGINE_SPANS[stem]
    extra = len(SPRITE_INTERNAL) if stem == "sprite_lists" else len(ENGINE_TRANSFERS.get(stem, ()))
    extra += stem in NETWORK_HANDLERS
    if (type(fragment) is not engine_type(stem) or not matches_engine(stem, fragment)
            or len(fragment) != size or REPLACEMENTS[assembly] != engine_entry(stem)
            or len(fragment.bindings) != len(sites) + (stem in ENGINE_RETURNS) + extra
            or assembly != f"src/game/{stem}.asm"):
        raise ValueError("Expected a complete Build engine module")
    results = []
    for key in DOS_ORDER:
        version, name = key
        blob = reference_bytes(reference, version, name)
        manifest, image = pinned_image(blob, key)
        layout, pages, data_at = parse(blob)
        mapping = MAP_LOAD_LAYOUT[key]
        # The game reads archives before the variable-size campaign / prologue.
        # Build routines are fixed relative to the sprite list module.
        start = mapping[0] if stem == "load_map" else mapping[0] + mapping[3] + delta
        anchors = engine_layout(key, stem)
        at = complete_placement(image, manifest, assembly, size)
        if at != data_at + start or not 0 <= start <= layout.code_size - size:
            raise ValueError("Unexpected engine placement")
        stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
        if "CACHE_BASE" in anchors:
            # The cache address, size and total tile bytes are initially
            # zero in the stored DATA object and have two-byte LE targets.
            cache = anchors["CACHE_BASE"]
            data = layout.code_pages * 4096
            location = complete_placement(image, manifest, "src/game/engine_data.asm", 976) + 0xc8
            if (location != data_at + data + cache or cache + 12 > stored
                    or blob[location:location+12] != bytes(12)):
                raise ValueError("Invalid initial cache state")
            require_no_intersecting_fixups(pages, data + cache, 12)
            if stem == "initialize_engine_tables":
                if cache + 19 > stored or blob[location+18:location+19] != b"\0":
                    raise ValueError("Invalid initial table flag")
                require_no_intersecting_fixups(pages, data + cache + 18, 1)
            if stem in ("load_palette", "engine_shutdown"):
                # Packed dword at +23, followed by the one-byte enable flag.
                pointer = location + 23
                if cache + 28 > stored or blob[pointer:pointer+5] != bytes(5):
                    raise ValueError("Invalid initial translucency table")
                require_no_intersecting_fixups(pages, data + cache + 23, 5)
        relative = engine_edges(blob, pages, data_at, manifest, image, key, stem, start, fragment)
        fixups, absolute = {}, []
        arrays = [b for b in fragment.bindings if getattr(b, "kind", "abs32") == "abs32"]
        if stem in NETWORK_HANDLERS:
            site, anchor = NETWORK_HANDLERS[stem][:2]
            pointer, = (b for b in arrays if b.offset == site)
            arrays.remove(pointer)
            target = anchors[anchor]
            absolute.append(network_handler_target(blob, pages, data_at, manifest, image,
                                                   stem, start, pointer, target))
            fixups[site] = (1, target, 4)
        if len(arrays) != len(sites):
            raise ValueError("Unrecognized engine array operands")
        for binding, (site, variable, addend) in zip(arrays, sites):
            anchor, rel, length, width, owner, owner_size, other, opcode = ENGINE_STATE[variable]
            if owner == "main_resources" and key == ("patched-1994-11-04", "LAART000.DAT"):
                owner_size = 251
            if owner == stem and variable in ENGINE_PRIVATE_SITES:
                if site == other:
                    other, opcode = ENGINE_PRIVATE_SITES[variable]
            elif owner == stem and variable == "serial_stop":
                # network_edges checks the second reference in the edition-specific UI.
                if site != 28:
                    raise ValueError("Unexpected serial shutdown flag")
            elif owner == stem and variable == "table_block":
                # Only the second read refers to this block. It follows the
                # entire root table with no gap in all four editions.
                data_reference(blob, pages, data_at, start + 31, b"\x89\x04\x95", anchors[anchor] + rel - 8192, 4)
                if site != 92 or blob[at+96:at+102] != b"\xbb\x00\x10\x00\x00\xe8":
                    raise ValueError("Wrong second table read")
            elif owner == stem and variable == "tile_count":
                # This destination is only passed to read_handle once.
                if site != 272 or anchors[anchor] + rel != mapping[6] + 28:
                    raise ValueError("Unexpected ART header count field")
            elif owner == stem and variable in ("prev_sector", "prev_status"):
                # Only the sprite module writes these arrays. Corroborate
                # each list operation with another entry in the same module.
                if site == other:
                    other = 0x35 if variable == "prev_sector" else 0x9c
                    opcode = b"\x66\x89\x1c\x45"
            elif owner == stem:
                owner, owner_size, other, opcode = ENGINE_OTHER_USER[variable]
            source = f"src/game/{owner}.asm"
            expected = Abs32Binding(site, f"_lot7p_{variable}", anchor, source)
            if relative:
                expected = Mixed32Binding("abs32", **vars(expected))
            base = anchors[anchor] + rel
            packed = owner in ("shared_data", "engine_data") or variable == "translucency"
            alignment = 1 if packed else min(length & -length, 4)
            if (binding != expected or base + length > layout.data_size
                    or (base < stored and anchor not in ("CACHE_BASE", "PALETTE_FILENAME", "TABLES_FILE",
                                                          "VIDEO_MODE_ERROR", "ALLOCATION_ERROR", "SERIAL_TEMPLATE",
                                                          "ALLOC_FAILURE", "ROW_FORMAT", "ENGINE_LABELS",
                                                          "CAPTURE_NAME", "MODE_HEIGHT"))
                    or base % alignment or not 0 <= addend < length
                    or base + addend >= 1 << (width * 8)
                    or fragment.data[site:site+4] != addend.to_bytes(4, "little")):
                raise ValueError("Invalid engine array or disallowed LE width")
            witness = complete_placement(image, manifest, source, owner_size) - data_at
            if variable == "serial_template":
                # A 21-byte state prefix, hand-written real-mode ISR and padding.
                text = witness + other
                block = blob[data_at+text:data_at+text+length]
                if (text != layout.code_pages * 4096 + base or base + length > stored
                        or hashlib.sha256(block).hexdigest() != SERIAL_TEMPLATE_SHA256):
                    raise ValueError("Wrong serial interrupt image")
                require_no_intersecting_fixups(pages, text, length)
            elif owner in ("shared_data", "engine_data"):
                check_engine_text(blob, pages, data_at, witness + other, layout.code_pages * 4096,
                                  base, stored, length, opcode)
            elif variable == "node_names":
                # Only the node registrar writes the 16 names. Check the
                # 50-byte stride, copy length and adjacent IPX address table.
                if (blob[at+site-4:at+site] != bytes.fromhex("6bc63205")
                        or blob[at+site+4:at+site+9] != bytes.fromhex("bb30000000")):
                    raise ValueError("Wrong IPX node name stride or length")
                data_reference(blob, pages, data_at, witness + other, opcode, base + length, width)
            else:
                data_reference(blob, pages, data_at, witness + other, opcode, base, width)
            fixups[site] = (2, base + addend, width)
            absolute.append(dict(offset=site, symbol=binding.symbol, target_source=source, target_object=2,
                                 target_offset=base + addend, symbol_addend=addend, record_width=width))
        absolute.sort(key=lambda field: field["offset"])
        code = fragment.bind(anchors)
        if blob[at:at+size] != code:
            raise ValueError("Bound engine CODE differs")
        if stem == "sprite_lists":
            from verify import sprite_list_targets
            if fixups != sprite_list_targets(mapping[6], mapping[-1]):
                raise ValueError("Sprite list loader targets differ from the assembly layout")
        compare_fixups(pages, start, size, fixups, stem)
        physical = require_canonical_page_fixups(pages, start, size, fixups)
        results.append(dict(source=assembly, version=version, program=name, code_offset=start, file_offset=at,
                            size=size, kind="code", sha256=hashlib.sha256(code).hexdigest(),
                            omf_rel32_targets=relative, omf_abs32_targets=absolute, le_physical_fixup_records=physical,
                            le_fixups=[dict(offset=o, target_object=obj, target_offset=t, record_width=w)
                                       for o, (obj, t, w) in sorted(fixups.items())]))
    return results


# Anchor the Watcom x87 cluster to the first binary64 formatter helper.
# The data moved independently in the November releases.
MATH_ANCHORS = {
    # CODE, constants, function names, stderr
    DOS_ORDER[0]: (0x3b3db, 0x15b8, 0x377c, 0x1cb8),
    DOS_ORDER[1]: (0x336bb, 0x1528, 0x370c, 0x1c54),
    DOS_ORDER[2]: (0x3b2ab, 0x1378, 0x582c, 0x3d68),
    DOS_ORDER[3]: (0x3369b, 0x1434, 0x5908, 0x3e50),
}
MATH_MEMBERS = {
    "runtime_float_3ae5c": (-0x57f, 162), "runtime_float_3aefe": (-0x4dd, 103),
    "truncate_floating_integer": (-0xaa0b, 31),
    "check_8087": (-0x4a82, 123), "probe_fpu_generation": (-0x75f, 45),
    "runtime_binary64_helpers": (0, 386), "math_error_dispatch": (-0x6ba, 224),
    "runtime_math_error_callback": (-0x79, 99), "math_error_stack_entry": (-0x732, 120),
    "power_error_dispatch": (-0x493f, 119), "runtime_float_3af65": (-0x476, 589),
    "parse_floating_text": (-0x229, 426), "set_math_error_handler": (-0x7f, 6),
    "format_floating_argument": (-0x3b57, 215), "copy_floating_result": (-0x3a80, 68),
    "scan_floating_argument": (-0x3a3c, 14), "initialize_runtime_callbacks": (-0x4ced, 21),
    "binary64_split_exponent": (0x698, 79), "get_decimal_power_table": (0x5e1, 183),
    "put_string": (0x462, 99), "math_errno": (0x43b, 24),
    "split_floating_fraction": (0x30d, 144), "invoke_exception_callback": (0x453, 7),
    "format_float_decimal": (0x182, 395), "runtime_output_and_digits": (0x4c5, 284),
    "runtime_decimal_digits": (0x39d, 158), "runtime_zero_forward": (0x45d, 5),
    "runtime_zero_result": (0x6e7, 3), "floating_power": (-0xa5cb, 293),
    "floating_exponential": (-0x49ef, 164),
}
# Prove the stack entries from external direct calls, including both
# formatter consumers and the two distinct dispatcher addresses.
MATH_INCOMING = {
    "runtime_float_3af65": (("format_floating_argument", 159, 101), ("runtime_float_3af65", 578, 0)),
    "runtime_float_3ae5c": (("runtime_float_3af65", 512, 0),),
    "runtime_float_3aefe": (("runtime_float_3af65", 451, 0), ("runtime_float_3af65", 553, 0)),
    "fill_bytes": (("runtime_float_3af65", 91, 0), ("runtime_float_3af65", 294, 0)),
    "format_floating_argument": (),  # indirect through the callback initializer
    "parse_floating_text": (("scan_floating_argument", 5, 0),),
    "format_float_decimal": (("runtime_float_3af65", 405, 0),),
    "set_math_error_handler": (),  # setter and callback use the same pointer slot
    "math_errno": (("runtime_math_error_callback", 81, 0), ("runtime_math_error_callback", 88, 7),
                   ("parse_floating_text", 315, 7), ("parse_floating_text", 359, 7)),
    "put_string": (("runtime_math_error_callback", 28, 0), ("runtime_math_error_callback", 43, 0),
                   ("runtime_math_error_callback", 56, 0)),
    "runtime_binary64_helpers": (("runtime_float_3af65", 126, 0), ("runtime_float_3af65", 371, 175),
                                 ("parse_floating_text", 382, 175), ("format_float_decimal", 36, 0),
                                 ("format_float_decimal", 186, 114), ("format_float_decimal", 240, 114)),
    "math_error_dispatch": (("math_error_stack_entry", 101, 0), ("power_error_dispatch", 101, 10)),
    "runtime_math_error_callback": (("math_error_dispatch", 215, 0),),
    "math_error_stack_entry": (("floating_exponential", 39, 0),),
    "power_error_dispatch": (("floating_power", 34, 0),),
}
MATH_CALLS = {
    "lot7p_adjust_field_": ("runtime_float_3af65", 0),
    "lot7p_fill_bytes_": ("fill_bytes", 0),
    "__CHP": ("truncate_floating_integer", 0),
    "lot7p_format_decimal_": ("format_float_decimal", 0),
    "lot7p_format_exponent_": ("runtime_float_3ae5c", 0),
    "lot7p_format_mantissa_": ("runtime_float_3aefe", 0),
    "lot7p_float_to_text_": ("runtime_float_3af65", 101),
    "lot7p_copy_floating_result_": ("copy_floating_result", 0),
    "lot7p_classify_": ("runtime_binary64_helpers", 0),
    "lot7p_split_binary64_exponent_": ("binary64_split_exponent", 0),
    "lot7p_decimal_shift_": ("runtime_binary64_helpers", 114),
    "lot7p_digits_string_": ("runtime_output_and_digits", 170),
    "lot7p_digits_to_double_": ("runtime_decimal_digits", 0),
    "lot7p_errno_address_": ("errno_address", 0),
    "lot7p_allocate_stream_buffer_": ("allocate_stream_buffer", 0),
    "lot7p_flush_stream_": ("flush_stream", 0),
    "lot7p_scale_decimal_": ("runtime_binary64_helpers", 175),
    "lot7p_round_integer_": ("runtime_output_and_digits", 58),
    "lot7p_digit_count_": ("runtime_output_and_digits", 0),
    "lot7p_math1_error_": ("math_error_dispatch", 0),
    "lot7p_math2_error_": ("math_error_dispatch", 10),
    "lot7p_math_error_callback_": ("runtime_math_error_callback", 0),
    "lot7p_put_string_": ("put_string", 0),
    "lot7p_write_text_byte_": ("shared_library_2e64e", 0),
    "lot7p_domain_errno_": ("math_errno", 0),
    "lot7p_range_errno_": ("math_errno", 7),
}


def math_strings(blob, pages, data_at, data, table, first, strings):
    """Read each packed string and require its own 16-bit LE data target."""
    records = {}
    for i, text in enumerate(strings):
        encoded = text.encode("ascii") + b"\0"
        pos = data_at + data + first
        ptr = data_at + data + table + i * 4
        if blob[pos:pos+len(encoded)] != encoded or blob[ptr:ptr+4] != first.to_bytes(4, "little"):
            raise ValueError("Unexpected runtime diagnostic or name")
        records[i * 4] = (2, first, 2)
        first += len(encoded)
    require_canonical_page_fixups(pages, data + table, 4 * len(strings), records)


def math_data_targets(blob, pages, data_at, layout, image, manifest, key, members):
    _, constants, names, stderr = MATH_ANCHORS[key]
    data = layout.code_pages * 4096
    at = data_at + data
    size = 1336 if key[1] == "LAART000.DAT" else 1324
    for owner, offset, length in (("shared_data", constants - 4008, 4008),
                                  ("runtime_binary64_constants", constants, 136),
                                  ("runtime_voice_music_fpu_data", names + 96 - size, size),
                                  ("runtime_initialized_state", stderr - 168, 864)):
        site = complete_placement(image, manifest, f"src/game/{owner}.asm", length)
        if site != at + offset or not 0 <= offset <= layout.data_size - length:
            raise ValueError("Wrong owner of a math runtime data target")
    math_strings(blob, pages, data_at, data, names, constants - 528,
                 "acos asin sqrt exp cosh sinh pow acosh log2 log log10 atanh atan2 ipow dpowi cos sin tan y0 y1 yn".split())
    math_strings(blob, pages, data_at, data, constants, constants - 428,
                 ("Domain error", "Argument singularity", "Overflow range error", "Underflow range error",
                  "Total loss of significance", "Partial loss of significance"))
    values = struct.pack("<4Q", 0x7ff0000000000000, 0xfff0000000000000, 0x7fefffffffffffff, 0xffefffffffffffff)
    factors = b"".join(struct.pack("<hd", n, float(f"1e{n}")) for n in (216, 108, 54, 27, 14, 8, 4, 1))
    for offset, expected in ((-295, b" in \0\0\0inf\0nan\0"), (-12, values[:8] + bytes(4)), (24, values + factors)):
        pos = constants + offset
        if blob[at+pos:at+pos+len(expected)] != expected:
            raise ValueError("Wrong math constants or formatter tokens")
        require_no_intersecting_fixups(pages, data + pos, len(expected))

    handler = members["runtime_zero_forward"]
    if blob[at+names+92:at+names+96] != handler.to_bytes(4, "little"):
        raise ValueError("Wrong default math error handler")
    require_canonical_page_fixups(pages, data + names + 92, 4, {0: (1, handler, 4)})
    direct_transfer(blob, pages, data_at, handler, b"\xe9", members["runtime_zero_result"])
    site = members["initialize_standard_streams"] + 3
    data_reference(blob, pages, data_at, site, b"\xba", stderr - 52, 2)
    return {
        "_lot7p_in_text": constants - 295, "_lot7p_inf": constants - 288, "_lot7p_nan": constants - 284,
        "_lot7p_error_messages": constants - 4, "_lot7p_huge": constants - 12, "_lot7p_infinity": constants + 24,
        "_lot7p_neg_infinity": constants + 32, "_lot7p_largest": constants + 40,
        "_lot7p_neg_largest": constants + 48, "_lot7p_scale_table": constants + 56,
        "_lot7p_standard_streams": stderr - 52, "_lot7p_function_names": names, "_lot7p_math_handler": names + 92,
    }


def qualify_math(reference, assembly, fragment):
    from build_c import math_entry, numeric_entry
    from omf_leaf import MATH_EXPORTS, MATH_UNITS, MathFragment, NUMERIC_LEAVES, check_decimal_returns, check_x87_member

    stem = Path(assembly).stem
    size = 30 if stem == "fill_bytes" else MATH_MEMBERS[stem][1]
    if len(fragment) != size or assembly != f"src/game/{stem}.asm":
        raise ValueError("Wrong Watcom math member size or source")
    if stem in NUMERIC_LEAVES:
        if (type(fragment) is not bytes or fragment != NUMERIC_LEAVES[stem][2]
                or REPLACEMENTS[assembly] != numeric_entry(stem)):
            raise ValueError("Expected a complete numeric leaf")
        fragment = MathFragment(fragment, ())
    elif (type(fragment) is not MathFragment or (fragment.data, fragment.bindings) != MATH_UNITS[stem]
            or REPLACEMENTS[assembly] != math_entry(stem)):
        raise ValueError("Expected a complete Watcom math member")
    results = []
    for key, (base, _, _, _) in MATH_ANCHORS.items():
        version, name = key
        blob = reference_bytes(reference, version, name)
        manifest, image = pinned_image(blob, key)
        layout, pages, data_at = parse(blob)
        err = (-0x14e95, -0x14e9d, -0x14ea1, -0x14e99)[DOS_ORDER.index(key)]
        fill = (-0x17d18, -0x17cf8, -0x17d58, -0x17d28)[DOS_ORDER.index(key)]
        spans = dict(MATH_MEMBERS, fill_bytes=(fill, 30), errno_address=(err, 6), allocate_stream_buffer=(err + 12, 107),
                     flush_stream=(err - 171, 171), shared_library_2e64e=(-0xcd8d + (version != "retail-1.00"), 153),
                     initialize_standard_streams=(-0x6aed if name == "LAART000.DAT" else -0x6a4e, 61))
        members = {}
        for owner, (delta, length) in spans.items():
            site = complete_placement(image, manifest, f"src/game/{owner}.asm", length) - data_at
            if site != base + delta or not 0 <= site <= layout.code_size - length:
                raise ValueError("Wrong math routine or caller placement")
            members[owner] = site
        start = members[stem]
        for caller, site, entry in MATH_INCOMING[stem]:
            direct_transfer(blob, pages, data_at, members[caller] + site, b"\xe8", start + entry)
        data = math_data_targets(blob, pages, data_at, layout, image, manifest, key, members)
        if stem in ("runtime_float_3ae5c", "runtime_float_3aefe", "runtime_float_3af65"):
            fields = members["runtime_float_3ae5c"]
            check_decimal_returns(blob[data_at+fields:data_at+fields+265])
            require_no_intersecting_fixups(pages, fields, 265)
        if stem == "runtime_float_3af65":
            chop = members["truncate_floating_integer"]
            check_x87_member("chp", blob[data_at+chop:data_at+chop+31])
            require_no_intersecting_fixups(pages, chop, 31)
            probe = members["probe_fpu_generation"]
            direct_transfer(blob, pages, data_at, members["check_8087"] + 45, b"\xe9", probe)
            check_x87_member("ini87386", blob[data_at+probe:data_at+probe+45])
            require_no_intersecting_fixups(pages, probe, 45)
        if stem == "format_floating_argument":
            targets = runtime_callback_init_targets(blob, manifest, version, name)
            if targets["FLOAT_OUTPUT_HANDLER"] != (1, start, 4):
                raise ValueError("Wrong floating output callback")
            site = members["initialize_runtime_callbacks"] + 6
            require_canonical_page_fixups(pages, site, 4, {0: (1, start, 4)})
            if blob[data_at+site:data_at+site+4] != start.to_bytes(4, "little"):
                raise ValueError("Unbound output function pointer")
        elif stem == "set_math_error_handler":
            data_reference(blob, pages, data_at, members["runtime_math_error_callback"] + 6,
                           b"\xff\x15", data["_lot7p_math_handler"], 2)
        elif stem == "parse_floating_text" and start != scan_float_call_target(blob, manifest, version, name):
            raise ValueError("Wrong floating parser entry")
        defines, fixups, absolute, relative = {}, {}, [], []
        for b in fragment.bindings:
            if fragment.data[b.offset:b.offset+4] != b.symbol_addend.to_bytes(4, "little", signed=True):
                raise ValueError("Wrong math symbol addend")
            if b.kind == "abs32":
                target = data[b.symbol] + b.symbol_addend
                fixups[b.offset] = (2, target, 2)
                defines[b.define] = target
                absolute.append(dict(offset=b.offset, symbol=b.symbol, target_source=b.target_source, target_object=2,
                                     target_offset=target, symbol_addend=b.symbol_addend, record_width=2))
            else:
                owner, entry = MATH_CALLS[b.symbol]
                if (b.target_source != f"src/game/{owner}.asm" or (owner == stem) != (b.define == "LOCAL_PUBLIC")
                        or (owner in MATH_EXPORTS and MATH_EXPORTS[owner].get(b.symbol) != entry)):
                    raise ValueError("Wrong math entry")
                target = members[owner] + entry
                direct_transfer(blob, pages, data_at, start + b.offset - 1, b"\xe8", target)
                if owner != stem:
                    defines[b.define] = target - start
                relative.append(dict(offset=b.offset, symbol=b.symbol, target_source=b.target_source,
                                     code_offset=target, target_source_offset=entry))
        code = fragment.bind(defines)
        at = data_at + start
        if code != blob[at:at+size]:
            raise ValueError("Bound math CODE differs")
        compare_fixups(pages, start, size, fixups, stem)
        physical = require_canonical_page_fixups(pages, start, size, fixups)
        results.append(dict(source=assembly, version=version, program=name, code_offset=start, file_offset=at,
                            size=size, kind="code", sha256=hashlib.sha256(code).hexdigest(),
                            omf_rel32_targets=relative, omf_abs32_targets=absolute, le_physical_fixup_records=physical,
                            le_fixups=[dict(offset=o, target_object=obj, target_offset=t, record_width=w)
                                       for o, (obj, t, w) in sorted(fixups.items())]))
    return results


SUPPORT_STARTS = {
    "open_handle": (0x2589a, 0x1db72, 0x25746, 0x1db3e),
    "runtime_platform_3774b": (0x3774b, 0x2fa2b, 0x3761b, 0x2fa0b),
    "main_wrapper": (0x2e6e7, 0x269c7, 0x2e5b8, 0x269a8),
    "terminate_process_chain": (0x239e3, 0x1bce3, 0x23873, 0x1bc93),
    "scan_conversion_helpers": (0x34d8f, 0x2d06f, 0x34c5f, 0x2d04f),
    "scan_formatted_input": (0x34a7a, 0x2cd5a, 0x3494a, 0x2cd3a),
    "shared_library_2e250": (0x2e250, 0x26442, 0x2e121, 0x26422),
    "shared_library_2e249": (0x2e249, 0x2643b, 0x2e11a, 0x2641b),
    "fatal_memory_error": (0x3498e, 0x2cbce, 0x3485e, 0x2cbae),
    "shared_library_2ddae": (0x2ddae, 0x25fa0, 0x2dc7f, 0x25f80),
    "runtime_break": (0x2ee8c, 0x2716c, 0x2ed5c, 0x2714c),
    "allocate_dpmi_region": (0x2620d, 0x1e4e5, 0x260d1, 0x1e4c9),
    "heap_retry_allocation": (0x262ad, 0x1e585, 0x26171, 0x1e569),
    "allocate_memory": (0x23658, 0x1b958, 0x234e8, 0x1b908),
    "release_memory": (0x23a08, 0x1bd08, 0x23898, 0x1bcb8),
    "heap_expand": (0x26498, 0x1e770, 0x2635c, 0x1e754),
    "runtime_strings": (0x251b8, 0x1d4f8, 0x25048, 0x1d4a8),
    "string_copy": (0x251fc, 0x1d53c, 0x2508c, 0x1d4ec),
    "string_tail": (0x2521d, 0x1d55d, 0x250ad, 0x1d50d),
    "find_substring": (0x25e7f, 0x1e157, 0x25d2b, 0x1e123),
    "copy_bytes": (0x255c1, 0x1d89a, 0x2546c, 0x1d865),
    "dos_interrupt": (0x25f43, 0x1e21b, 0x25def, 0x1e1e7),
    "dos_interrupt_segments": (0x25f61, 0x1e239, 0x25e0d, 0x1e205),
    "check_8087": (0x36959, 0x2ec39, 0x36829, 0x2ec19),
}


def check_math387_text(blob, pages, data_at, start, size, digest, calls, fields):
    """Undo only verified external calls and absolute OMF operands."""
    raw = bytearray(blob[data_at+start:data_at+start+size])
    if len(raw) != size:
        raise ValueError("Truncated MATH387R contribution")
    require_canonical_page_fixups(pages, start, size, fields)
    for site, target in calls.items():
        direct_transfer(blob, pages, data_at, start + site - 1, b"\xe8", target)
        raw[site:site+4] = bytes(4)
    for site, (_, target, _) in fields.items():
        if raw[site:site+4] != target.to_bytes(4, "little"):
            raise ValueError("Misdirected MATH387R operand")
        # Segment offsets are in FIXUPP, leaving zero in LEDATA.
        raw[site:site+4] = bytes(4)
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Wrong MATH387R body or companion")


def check_math387(blob, pages, data_at, pos, slot, size, check, control, kind):
    from omf_leaf import MATH387_HASHES, MATH387_TEXT

    def verify(name, start, calls, fields):
        cursor = start
        for stem, length in MATH387_TEXT[name]:
            if pos(stem, length) != cursor:
                raise ValueError("Incorrect MATH387R member boundary")
            cursor += length
        check_math387_text(blob, pages, data_at, start, cursor-start, MATH387_HASHES[name], calls, fields)

    # DOSINITE owns 64 bytes for system registers and the old IDT entry,
    # then a far vector, the machine status word and an installed flag.
    table = slot("runtime_voice_music_fpu_data", size, 212, bytes(73))
    state = slot("runtime_initialized_state", 864, 80, b"\0\0\0\0\x20\0\0\0")
    extender = slot("sound_driver_data", 2044, 2034, bytes(2))
    hook = pos("install_emulation_exception", 209)
    unhook = pos("restore_emulation_exception", 87)
    int7 = pos("fpu_emulator_dispatch", 2909)
    level3 = pos("fpu_emulator_exception_entry", 36)
    fields = {149: (1, int7, 4), 251: (1, int7, 4), 316: (1, level3, 4), 332: (1, int7, 4)}
    for address, sites in (
            (control, (32,)), (kind, (51,)), (table+72, (58, 386, 497)),
            (table+70, (66, 73, 449, 553, 583)), (table+68, (292, 521)), (table+64, (286, 514)),
            (table, (356, 368, 375, 568, 589)), (extender+1, (97, 404)),
            (extender, (131, 166, 206, 298, 398, 530)), (state+6, (111,)),
            (state, (195, 434)), (state+4, (216, 466))):
        fields.update({site: (2, address, 2) for site in sites})
    verify("dosinite", check - 597, {223: hook, 235: hook, 473: unhook, 482: unhook}, fields)

    # EXP387 follows the 123-byte 8087 probe. __@DEXP skips MOV AL,4
    # and shares the body with IF@EXP / IF@DEXP.
    exp = check + 123
    verify("exp387", exp, {64: pos("math_error_stack_entry", 120)},
           {35: (1, exp, 4), 77: (1, exp+8, 4), 98: (2, kind, 2)})
    verify("pow387", pos("floating_power", 293),
           {35: pos("power_error_dispatch", 119), 264: exp+26}, {})


def fpu_startup_targets(blob, manifest, image, layout, pages, data_at, start):
    from omf_leaf import check_x87_member

    def pos(name, size):
        return complete_placement(image, manifest, f"src/game/{name}.asm", size) - data_at

    base = layout.code_pages * 4096
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    if not 95 <= stored <= layout.data_size or data_at + base + stored > len(blob):
        raise ValueError("Unexpected initialized DATA extent")

    def slot(name, size, offset, initial):
        origin = pos(name, size) - base
        address = base + origin + offset
        if (not 0 <= origin <= stored - size or offset + len(initial) > size
                or blob[data_at+address:data_at+address+len(initial)] != initial):
            raise ValueError("Changed initial x87 state")
        require_no_intersecting_fixups(pages, address, len(initial))
        return origin + offset

    size = 1336 if image["program"] == "LAART000.DAT" else 1324
    control = slot("runtime_voice_music_fpu_data", size, size-236, b"\x7f\x12")
    kind = slot("runtime_file_and_opl_data", 2372, 128, b"\0\0")
    disabled = slot("sound_driver_data", 2044, 2032, b"\0")
    check_math387(blob, pages, data_at, pos, slot, size, start, control, kind)
    # The two function pointers initially point to one RET. The hardware
    # branch installs the private save/restore entries at +0 and +5.
    save = control + 132
    stub = pos("extended_math_tail", 859) + 858
    table = base + save
    if (blob[data_at+stub] != 0xc3 or save + 8 > stored
            or blob[data_at+table:data_at+table+8] != stub.to_bytes(4, "little") * 2):
        raise ValueError("Wrong default x87 callbacks")
    require_no_intersecting_fixups(pages, stub, 1)
    require_canonical_page_fixups(pages, table, 8, {0: (1, stub, 4), 4: (1, stub, 4)})
    startup_callback(blob, pages, layout, data_at, image, manifest, 6, 2, start + 60)
    probe = pos("probe_fpu_generation", 45)
    check_x87_member("ini87386", blob[data_at+probe:data_at+probe+45])
    require_no_intersecting_fixups(pages, probe, 45)
    if (probe != start + 17187 or blob[data_at+start+57:data_at+start+60] != b"\x75\xce\xc3"):
        raise ValueError("Wrong x87 probe or reset branch")
    return {"__real87": kind+1, "__8087": kind, "__no87": disabled, "__8087cw": control,
            "___Save8087": save, "___Rest8087": save+4, "_TEXT": start}


def growth_targets(blob, manifest, image, layout, pages, data_at, position):
    """Check the independent DATA parents, startup stores and both public boundaries."""
    slots = heap_tail_targets(blob, manifest, image["version"], image["program"])
    head, current = slots["HEAP_BLOCK_HEAD"], slots["PROGRAM_BREAK"]
    data = layout.code_pages * 4096
    growth = complete_placement(image, manifest, "src/game/runtime_file_and_opl_data.asm", 2372)
    growth += 116 - data_at - data
    if growth != current + 172:
        raise ValueError("Wrong heap growth DATA parent")

    # The allocator's header starts at head+8. Its rover and free-list
    # sentinel are checked by heap_tail_targets in the following DATA unit.
    for field, expected in ((head-16, (256).to_bytes(4, "little")), (head+4, bytes(12)),
                            (current+20, bytes(4)), (current+46, bytes(1)),
                            (growth, (16).to_bytes(4, "little"))):
        site = data_at + data + field
        if blob[site:site+len(expected)] != expected:
            raise ValueError("Wrong initial near-heap state")
        require_no_intersecting_fixups(pages, data + field, len(expected))

    startup = position("src/game/runtime_entry.asm", 690)
    for offset, opcode, target in ((130, b"\x89\x1d", current+20), (136, b"\x89\x1d", current),
                                   (336, b"\xa2", current+46)):
        data_reference(blob, pages, data_at, startup + offset, opcode, target, 2)
    init = position("src/game/initialize_heap_growth.asm", 11)
    data_reference(blob, pages, data_at, init + 2, b"\xc7\x05", growth, 2)
    if blob[data_at+init+6:data_at+init+11] != bytes.fromhex("00800000c3"):
        raise ValueError("The heap initializer must select a 32 KiB minimum")

    # The ordinary allocation wrapper dispatches growth. The service
    # member also publishes an interior entry reached from both callers.
    allocate = position("src/game/allocate_memory.asm", 107)
    tail = position("src/game/heap_tail_size.asm", 38)
    dpmi = position("src/game/allocate_dpmi_region.asm", 160)
    grow = position("src/game/heap_retry_allocation.asm", 491)
    service = position("src/game/runtime_break.asm", 321)
    if dpmi != tail + 38 or grow != dpmi + 160:
        raise ValueError("Broken Watcom growth member boundary")
    direct_transfer(blob, pages, data_at, allocate + 60, b"\xe8", grow)
    direct_transfer(blob, pages, data_at, grow + 128, b"\xe8", dpmi)
    direct_transfer(blob, pages, data_at, grow + 200, b"\xe8", service + 150)
    direct_transfer(blob, pages, data_at, service + 139, b"\xe8", service + 150)
    direct_transfer(blob, pages, data_at, service + 316, b"\xe9", service + 144)
    if blob[data_at+service+144:data_at+service+150] != bytes.fromhex("5f5e5a595bc3"):
        raise ValueError("Wrong shared program break return")
    require_no_intersecting_fixups(pages, service + 144, 6)
    return {"_lot7p_program_break": current, "_lot7p_stack_top": current+20,
            "_lot7p_dos_extender_kind": current+46, "_lot7p_dos_limit": head-16,
            "_lot7p_heap_block_head": head, "_lot7p_heap_tail": head+4,
            "_lot7p_heap": head+8, "_lot7p_heap_grow_size": growth}


def check_interrupt_dispatcher(blob, pages, data_at, position):
    from omf_leaf import INTERRUPT_LEAS, INTERRUPT_PARTS, check_interrupt_module

    start = position("src/game/execute_dos_interrupt.asm", 55)
    for stem, offset, size in INTERRUPT_PARTS:
        if position(f"src/game/{stem}.asm", size) != start + offset:
            raise ValueError("Displaced Watcom interrupt entry")
    table = start + 216
    at = data_at + start
    check_interrupt_module(blob[at:at+984], table)
    for site, entry in ((5, 55), (99, 165)):
        direct_transfer(blob, pages, data_at, start + site, b"\xe8", start + entry)
    require_canonical_page_fixups(pages, start, 984, {site: (1, table, 4) for site in INTERRUPT_LEAS})


def check_format_lengths(blob, pages, image, manifest, data_at):
    from omf_leaf import LENGTH_CODE

    narrow = complete_placement(image, manifest, "src/game/shared_library_2e0d3.asm", 34)
    wide = complete_placement(image, manifest, "src/game/shared_library_2e0f5.asm", 33)
    if wide != narrow + 34 or blob[narrow:wide+33] != LENGTH_CODE:
        raise ValueError("Inconsistent narrow and wide string loops or shared return")
    require_no_intersecting_fixups(pages, narrow - data_at, 67)
    caller = complete_placement(image, manifest, "src/game/shared_library_2e250.asm", 998)
    for site, target in ((412, narrow), (585, wide), (972, narrow)):
        direct_transfer(blob, pages, data_at, caller - data_at + site, b"\xe8", target - data_at)


def format_callback_targets(blob, pages, image, manifest, data_at, version, name, layout, position):
    """Both initial pointers report missing floating support until the installers run."""
    targets = runtime_callback_init_targets(blob, manifest, version, name)
    slot = targets["FLOAT_OUTPUT_CALLBACK"][1]
    origin = data_at + layout.code_pages * 4096
    fallback = position("src/game/fatal_memory_error.asm", 16)
    if blob[origin+slot:origin+slot+8] != fallback.to_bytes(4, "little") * 2:
        raise ValueError("Incorrect initial floating callbacks")
    install = position("src/game/initialize_runtime_callbacks.asm", 21)
    dispatch = position("src/game/shared_library_2e249.asm", 7)
    for site in (install, dispatch):
        at = data_at + site
        opcode = b"\xc7\x05" if site == install else b"\xff\x15"
        if blob[at:at+6] != opcode + slot.to_bytes(4, "little"):
            raise ValueError("Floating callback slot disagrees with its initializer")
        require_canonical_page_fixups(pages, site + 2, 4, {0: (2, slot, 2)})
    formatter = position("src/game/shared_library_2e250.asm", 998)
    direct_transfer(blob, pages, data_at, formatter + 347, b"\xe8", dispatch)
    message = complete_placement(image, manifest, "src/game/shared_data.asm", 4008) + 3428
    text = b"Floating-point support not loaded\r\n\0"
    if message < origin or blob[message:message+len(text)] != text:
        raise ValueError("Missing floating support diagnostic")
    require_no_intersecting_fixups(pages, message - data_at, len(text))
    return {"_lot7p_float_output_callback": slot, "_lot7p_no_floating_support": message - origin}


def scan_conversion_targets(blob, pages, data_at, layout, manifest, image, version, name, position, start, code):
    """Check every driver entry, the shared epilogue, mask and floating input slot."""
    from omf_leaf import SUPPORT_EXPORTS

    entries = SUPPORT_EXPORTS["scan_conversion_helpers"]
    caller = position("src/game/scan_formatted_input.asm", 535)
    if start != caller + 789:
        raise ValueError("Displaced scanner conversion block")
    for site, role in ((319, "integer"), (370, "number"), (381, "word"), (395, "set"),
                       (406, "characters"), (436, "position"), (501, "position")):
        direct_transfer(blob, pages, data_at, caller + site, b"\xe8", start + entries[f"lot7p_scan_{role}_"])
    # Floating conversion returns through the last nine bytes of the word scanner.
    if code[315:324] != bytes.fromhex("89ec5d075f5e595bc3"):
        raise ValueError("Changed shared scanner return")
    direct_transfer(blob, pages, data_at, start + 1348, b"\xe9", start + 315)
    classes = runtime_character_class_target(blob, manifest, version, name)
    masks = complete_placement(image, manifest, "src/game/shared_data.asm", 4008) + 3988
    if (blob[masks:masks+8] != bytes(1 << bit for bit in range(8))
            or masks != data_at + layout.code_pages * 4096 + classes + 260):
        raise ValueError("Invalid scanset mask")
    require_no_intersecting_fixups(pages, masks - data_at, 8)
    slot = runtime_callback_init_targets(blob, manifest, version, name)["FLOAT_INPUT_CALLBACK"][1]
    installer = position("src/game/initialize_runtime_callbacks.asm", 21)
    if blob[data_at+installer+10:data_at+installer+16] != b"\xc7\x05" + slot.to_bytes(4, "little"):
        raise ValueError("Wrong floating input callback")
    require_canonical_page_fixups(pages, installer + 12, 4, {0: (2, slot, 2)})
    return {"_lot7p_character_class": classes, "_lot7p_scan_masks": classes + 260,
            "_lot7p_float_input_callback": slot}


def startup_support_targets(stem, blob, pages, layout, data_at, manifest, image, position, start):
    """Identify the loader's far environment, main arguments and both exit stages."""
    version, name = image["version"], image["program"]
    data_base = layout.code_pages * 4096
    entry = position("src/game/runtime_entry.asm", 690)
    if entry != layout.entry:
        raise ValueError("Displaced runtime entry")

    def initialized(owner, size, offset, initial):
        parent = complete_placement(image, manifest, "src/game/" + owner + ".asm", size) - data_at
        at = parent + offset
        stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
        if (not data_base <= parent <= data_base + min(stored, layout.data_size) - size or at % 4
                or blob[data_at+at:data_at+at+len(initial)] != initial):
            raise ValueError("Unexpected initialized runtime state")
        require_no_intersecting_fixups(pages, at, len(initial))
        return at - data_base

    if stem == "runtime_platform_3774b":
        startup_callback(blob, pages, layout, data_at, image, manifest, 7, 32, start)
        source = initialized("sound_driver_data", 2044, 2036, bytes(8))
        data_reference(blob, pages, data_at, entry + 351, b"\x89\x35", source, 2)
        data_reference(blob, pages, data_at, entry + 358, b"\x89\x0d", source + 4, 2)
        data_reference(blob, pages, data_at, entry + 424, b"\x8e\x1d", source + 4, 2)
        callbacks = runtime_callback_init_targets(blob, manifest, version, name)
        vector = initialized("runtime_voice_music_fpu_data", VOICE_INIT_DATA_ANCHORS[version, name][1], 32, bytes(8))
        if vector != callbacks["FLOAT_INPUT_CALLBACK"][1] + 4:
            raise ValueError("Displaced environment vector or mask")
        reader = position("src/game/find_environment_value.asm", 81)
        data_reference(blob, pages, data_at, reader + 11, b"\x8b\x3d", vector, 2)
        return {"_lot7p_environment_source": source, "_lot7p_environment_vector": vector,
                "_lot7p_environment_mask": vector + 4}

    if stem == "main_wrapper":
        direct_transfer(blob, pages, data_at, entry + 552, b"\xe8", start)
        scratch = initialized("sound_driver_data", 2044, 2012, bytes(8))
        args = argument_state_targets(image, manifest, layout, pages, data_at, blob)
        vector = args["GAME_ARGUMENT_VECTOR"]
        writer = position("src/game/build_command_arguments.asm", 183)
        data_reference(blob, pages, data_at, writer + 162, b"\xa3", vector + 4, 4)
        data_reference(blob, pages, data_at, writer + 172, b"\xa3", vector, 4)
        # The RET after the retail tail jump is a separate CODE pointer target.
        handler = position("src/game/shared_library_callback_ret.asm", 1)
        following = position("src/game/runtime_callbacks.asm", 130)
        anchor = start + 74 if version == "retail-1.00" else position("src/game/shared_library_2dda9.asm", 5) + 5
        if (following != start + 74 + int(version == "retail-1.00") or handler != anchor
                or blob[data_at+handler] != 0xc3):
            raise ValueError("Wrong default floating exception callback")
        require_no_intersecting_fixups(pages, handler, 1)
        slot = complete_placement(image, manifest, "src/game/runtime_file_and_opl_data.asm", 2372) - data_at
        if blob[data_at+slot:data_at+slot+4] != handler.to_bytes(4, "little"):
            raise ValueError("Incorrect floating exception callback pointer")
        require_canonical_page_fixups(pages, slot, 4, {0: (1, handler, 4)})
        return {"_lot7p_scratch_size": scratch, "_lot7p_scratch_end": scratch + 4,
                "_lot7p_game_argument_vector": vector, "_lot7p_game_argument_count": vector + 4}

    noop = position("src/game/runtime_noop.asm", 1)
    hooks = complete_placement(image, manifest, "src/game/runtime_initialized_state.asm", 864) - data_at + 32
    if (noop + 1 != start or blob[data_at+noop] != 0xc3 or hooks < data_base
            or blob[data_at+hooks:data_at+hooks+12] != noop.to_bytes(4, "little") * 3):
        raise ValueError("Invalid initial exit hooks")
    require_no_intersecting_fixups(pages, noop, 1)
    require_canonical_page_fixups(pages, hooks, 12, {i: (1, noop, 4) for i in (0, 4, 8)})
    installer = position("src/game/shared_library_2dc8e.asm", 50)
    data_reference(blob, pages, data_at, installer + 3, b"\xc7\x05", hooks - data_base, 2)
    if blob[data_at+entry+557:data_at+entry+559] != b"\xeb\x23":
        raise ValueError("Wrong common process termination branch")
    require_no_intersecting_fixups(pages, entry + 557, 2)
    return {"_lot7p_exit_hook": hooks - data_base, "_lot7p_break_exit": hooks - data_base + 4,
            "_lot7p_fpu_exit": hooks - data_base + 8}


def qualify_support(reference, assembly, fragment):
    from build_c import support_entry
    from omf_leaf import SUPPORT_EXPORTS, SUPPORT_UNITS, check_heap_module, template_bytes

    stem = Path(assembly).stem
    code, bindings = SUPPORT_UNITS[stem]
    size = len(code)
    cls = (Mixed32Fragment if bindings and isinstance(bindings[0], Mixed32Binding)
           else Rel32Fragment if bindings else bytes)
    if (assembly != f"src/game/{stem}.asm" or REPLACEMENTS[assembly] != support_entry(stem)
            or type(fragment) is not cls or template_bytes(fragment) != code
            or getattr(fragment, "bindings", ()) != bindings):
        raise ValueError("Unexpected runtime support object")
    rows = []
    for index, (version, name) in enumerate(DOS_ORDER):
        blob = reference_bytes(reference, version, name)
        manifest, image = pinned_image(blob, (version, name))
        layout, pages, data_at = parse(blob)

        def position(source, length):
            address = complete_placement(image, manifest, source, length) - data_at
            if not 0 <= address <= layout.code_size - length:
                raise ValueError("Incomplete runtime code placement")
            return address

        start = position(assembly, size)
        if start != SUPPORT_STARTS[stem][index]:
            raise ValueError("Wrong runtime support placement")
        data = {}
        if stem == "open_handle":
            entry = position("src/game/runtime_entry.asm", 690)
            shared = position("src/game/open_shared_handle.asm", 484)
            if entry != layout.entry or start != entry + 690 or shared != start + size:
                raise ValueError("Unexpected DOS open wrapper placement")
            # Use independent callers with both create and read-only modes.
            for owner, length, call in (("save_map_file", 408, 24), ("load_tile", 280, 203)):
                direct_transfer(blob, pages, data_at, position(f"src/game/{owner}.asm", length) + call,
                                b"\xe8", start)
        elif stem in ("runtime_platform_3774b", "main_wrapper", "terminate_process_chain"):
            data = startup_support_targets(stem, blob, pages, layout, data_at, manifest, image, position, start)
        elif stem == "scan_conversion_helpers":
            data = scan_conversion_targets(blob, pages, data_at, layout, manifest, image, version,
                                           name, position, start, code)
        elif stem == "scan_formatted_input":
            caller = position("src/game/scan_string_variadic.asm", 35)
            direct_transfer(blob, pages, data_at, caller + 26, b"\xe8", start)
            callbacks = {9: (1, position("src/game/scan_string_read_byte.asm", 29), 4),
                         22: (1, position("src/game/scan_string_unread_byte.asm", 4), 4)}
            require_canonical_page_fixups(pages, caller, 35, callbacks)
            for site, (_, target, _) in callbacks.items():
                address = data_at + caller + site
                if blob[address:address+4] != target.to_bytes(4, "little"):
                    raise ValueError("Incorrect scanner callback address")
            data = {"_lot7p_character_class": runtime_character_class_target(blob, manifest, version, name)}
        elif stem == "shared_library_2e250":
            writer = position("src/game/shared_library_2ddae.asm", 485)
            direct_transfer(blob, pages, data_at, writer + 206, b"\xe8", start)
            check_format_lengths(blob, pages, image, manifest, data_at)
        elif stem in ("shared_library_2e249", "fatal_memory_error"):
            data = format_callback_targets(blob, pages, image, manifest, data_at, version, name, layout, position)
        elif stem == "shared_library_2ddae":
            buffer = "format_buffer_variadic" if index % 2 else "campaign_format_buffer_variadic"
            for caller, length, site in ((buffer, 51, 32), ("format_stream", 115, 63)):
                address = position(f"src/game/{caller}.asm", length)
                direct_transfer(blob, pages, data_at, address + site, b"\xe8", start)
        elif stem in ("runtime_strings", "string_copy", "string_tail"):
            string_block(blob, manifest, image, layout, pages, data_at)
            delta = int(version != "retail-1.00")
            caller = position("src/game/main_options.asm", 426 - delta - 10*(index % 2))
            calls = {
                "runtime_strings": ((35, 0), (50, 31)),
                "string_copy": ((69, 0), (209 - 10*(index % 2), 0)),
                "string_tail": ((84, 0), (98, 23), (125, 48)),
            }
            if stem == "string_copy":
                art = position("src/game/initialize_art.asm", 743)
                direct_transfer(blob, pages, data_at, art + 43, b"\xe8", start)
            for site, entry in calls[stem]:
                direct_transfer(blob, pages, data_at, caller + site - delta, b"\xe8", start + entry)
        elif stem == "find_substring":
            caller = position("src/game/music_playback.asm", 2408)
            for site in (276, 292):
                direct_transfer(blob, pages, data_at, caller + site, b"\xe8", start)
        elif stem == "copy_bytes":
            caller = position("src/game/ipx_and_serial_send.asm", 758)
            for site in (115, 234, 360):
                direct_transfer(blob, pages, data_at, caller + site, b"\xe8", start)
        elif stem in ("allocate_memory", "release_memory", "heap_expand"):
            anchor = heap_tail_targets(blob, manifest, version, name)["HEAP_BLOCK_HEAD"]
            # The runtime clears this BSS byte four bytes before errno.
            clean = runtime_errno_target(blob, manifest, version, name) - 4
            stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
            if clean < stored or clean != (968480, 970160, 978480, 978908)[index]:
                raise ValueError("Wrong near heap activity flag")
            require_no_intersecting_fixups(pages, layout.code_pages*4096 + clean, 1)
            data = {"_lot7p_heap_anchor": anchor, "_lot7p_heap": anchor + 8, "_lot7p_heap_clean": clean}
            allocator = position("src/game/heap_allocate.asm", 171)
            release = position("src/game/heap_release.asm", 272)
            if release != allocator + 171:
                raise ValueError("Split Watcom heap member")
            check_heap_module(blob[data_at+allocator:data_at+allocator+443])
            require_no_intersecting_fixups(pages, allocator, 443)
            if stem == "heap_expand":
                caller = position("src/game/allocate_memory.asm", 107)
                direct_transfer(blob, pages, data_at, caller + 71, b"\xe8", start)
            else:
                caller = position("src/game/early_video_interface.asm", (2210, 2439, 2054, 2262)[index])
                for site in (140, 169) if stem == "allocate_memory" else (662, 674):
                    direct_transfer(blob, pages, data_at, caller + site, b"\xe8", start)
        elif stem in ("runtime_break", "allocate_dpmi_region", "heap_retry_allocation"):
            data = growth_targets(blob, manifest, image, layout, pages, data_at, position)
        elif stem == "check_8087":
            data = fpu_startup_targets(blob, manifest, image, layout, pages, data_at, start)
        else:
            caller = position("src/game/dos_memory_and_interrupt.asm", 267)
            if stem == "dos_interrupt_segments":
                check_interrupt_dispatcher(blob, pages, data_at, position)
            site = 31 if stem == "dos_interrupt" else 244
            direct_transfer(blob, pages, data_at, caller + site, b"\xe8", start)

        defs, fixups, relative, absolute = {}, {}, [], []
        for b in bindings:
            if getattr(b, "kind", None) == "abs32":
                obj = 1 if b.symbol == "_TEXT" else 2
                width = 4 if obj == 1 or b.symbol in (
                    "_lot7p_heap_clean", "_lot7p_game_argument_vector", "_lot7p_game_argument_count") else 2
                if code[b.offset:b.offset+4] != b.symbol_addend.to_bytes(4, "little"):
                    raise ValueError("Incorrect support object field addend")
                target = data[b.symbol] + b.symbol_addend
                defs[b.define] = target
                fixups[b.offset] = (obj, target, width)
                absolute.append(dict(offset=b.offset, symbol=b.symbol, target_source=b.target_source,
                                     target_object=obj, target_offset=target,
                                     symbol_addend=b.symbol_addend, record_width=width))
            else:
                length, entry = {"lot7p_open_shared_handle_": (484, 0),
                                 "lot7p_allocate_memory_": (107, 0), "lot7p_available_stack_bytes_": (9, 0),
                                 "lot7p_initialize_heap_growth_": (11, 0), "lot7p_exit_": (37, 0),
                                 "lot7p_game_main_": (251 if index == 2 else 238, 0),
                                 "lot7p_terminate_process_": (690, 557),
                                 "lot7p_scan_make_set_": (1820, 386),
                                 "lot7p_scan_read_limited_": (30, 0), "lot7p_scan_decode_hex_digit_": (39, 0),
                                 "__FDFS": (88, 0),
                                 "lot7p_scan_parse_specifier_": (205, 0),
                                 "lot7p_scan_skip_whitespace_": (49, 0),
                                 "lot7p_scan_characters_": (1820, 0),
                                 "lot7p_scan_word_": (1820, 109),
                                 "lot7p_scan_position_": (1820, 324),
                                 "lot7p_scan_set_": (1820, 467),
                                 "lot7p_scan_number_": (1820, 661),
                                 "lot7p_scan_integer_": (1820, 1353),
                                 "lot7p_format_parse_specifier_": (250, 0), "lot7p_format_value_": (998, 0),
                                 "lot7p_format_fixed_point_": (205, 0), "lot7p_dispatch_floating_output_": (7, 0),
                                 "lot7p_signed_long_to_string_": (27, 0), "lot7p_far_string_length_": (34, 0),
                                 "lot7p_signed_integer_to_string_": (27, 0), "lot7p_wide_string_length_": (33, 0),
                                 "lot7p_unsigned_long_to_string_": (79, 0), "lot7p_format_uppercase_": (24, 0),
                                 "lot7p_format_hex_field_": (102, 0), "lot7p_runtime_fatal_": (690, 559),
                                 "__MemAllocator": (171, 0), "__MemFree": (272, 5),
                                 "lot7p_heap_tail_size_": (38, 0), "lot7p_release_memory_": (36, 0),
                                 "lot7p_allocate_dpmi_region_": (160, 0), "lot7p_errno_address_": (6, 0),
                                 "lot7p_adjust_program_break_": (321, 150),
                                 "lot7p_grow_heap_": (491, 0), "lot7p_need_memory_": (3, 0),
                                 "lot7p_save_segment_registers_": (40, 0),
                                 "lot7p_dos_interrupt_segments_": (29, 0),
                                 "lot7p_execute_interrupt_": (55, 0),
                                 "__init_80x87": (45, 0), "__init_8087_": (123, 9)}[b.symbol]
                target = position(b.target_source, length) + entry
                if b.target_source == "src/game/scan_conversion_helpers.asm":
                    if SUPPORT_EXPORTS["scan_conversion_helpers"].get(b.symbol) != entry:
                        raise ValueError("Wrong conversion entry in the scanner object")
                if stem == "shared_library_2e250" and REPLACEMENTS[b.target_source]["symbol"] != b.symbol:
                    raise ValueError("Conversion helper public does not match its original owner")
                opcode = b"\xe9" if b.symbol in ("__init_80x87", "lot7p_runtime_fatal_", "lot7p_exit_") else b"\xe8"
                direct_transfer(blob, pages, data_at, start + b.offset - 1, opcode, target)
                defs[b.define] = target - start
                relative.append(dict(offset=b.offset, symbol=b.symbol, target_source=b.target_source,
                                     code_offset=target, target_source_offset=entry))
        raw = bind_replacement(fragment, defs)
        at = data_at + start
        if raw != blob[at:at+size]:
            raise ValueError("Bound runtime support differs")
        compare_fixups(pages, start, size, fixups, stem)
        physical = require_canonical_page_fixups(pages, start, size, fixups)
        rows.append(dict(source=assembly, version=version, program=name, code_offset=start, file_offset=at,
                         size=size, kind="code", sha256=hashlib.sha256(raw).hexdigest(),
                         omf_rel32_targets=relative, omf_abs32_targets=absolute, le_physical_fixup_records=physical,
                         le_fixups=[dict(offset=o, target_object=obj, target_offset=t, record_width=w)
                                    for o, (obj, t, w) in sorted(fixups.items())]))
    return rows


# The same real-mode driver module follows the mixer in all four games.
# Its external runtime calls move independently in each release.
SPACEWARE_RUNTIME = {
    "stack_probe": 19, "dos_interrupt": 30, "dos_interrupt_segments": 29,
    "print_formatted": 36, "fill_bytes": 30,
}
SPACEWARE_INPUT = dict(zip(DOS_ORDER, (
    ("campaign_game_logic", 53068, 41395), ("prologue_input", 1159, 219),
    ("campaign_game_logic", 52849, 41141), ("prologue_input", 1159, 219),
), strict=True))
SPACEWARE_MESSAGES = {
    "SPACEWARE_SIGNATURE": (328, b"SpaceWare (R)\0"),
    "REAL_MEMORY_ERROR": (342, b"Cannot allocate real memory data packet!\n\0"),
    "DRIVER_DATA_ERROR": (384, b"Cannot get real mode data packet\n\0"),
    "DRIVER_INIT_ERROR": (418, b"Cannot init driver\n\0"),
}


def spaceware_layout(blob, pages, data_at, layout, key, pos):
    from omf_leaf import SPACEWARE_UNITS

    mapping = MAP_LOAD_LAYOUT[key]
    base = mapping[0] + mapping[3] + 0x7f20
    if pos("mix_audio_samples", 147) + 147 != base or pos("initialize_mouse_extension", 347) != base + 1408:
        raise ValueError("Unexpected SpaceWare boundaries")
    entries = {}
    cursor = base
    for name, unit in SPACEWARE_UNITS.items():
        entries[name] = pos(name, unit.size)
        if entries[name] != cursor:
            raise ValueError("Unexpected SpaceWare entry")
        cursor += unit.size
    if cursor != base + 1408 or cursor > layout.code_size:
        raise ValueError("Incorrect SpaceWare extent")
    entries.update({name: pos(name, n) for name, n in SPACEWARE_RUNTIME.items()})
    owner, size, site = SPACEWARE_INPUT[key]
    for name, caller, length, call in (
            ("initialize_spaceware", "engine_display_init", 1386, 407),
            ("driver_function_20", "engine_display_init", 1386, 416),
            ("driver_function_1f", "engine_shutdown", 253, 67),
            ("call_real_mode_driver", owner, size, site)):
        direct_transfer(blob, pages, data_at, pos(caller, length) + call, b"\xe8", entries[name])
    # Both packet directions use the paragraph saved by the allocator.
    # The copy to the driver and function 24h have no surviving direct
    # callers. Check their stack arguments, neighboring RETs and data users.
    for name, size in (("copy_to_driver", 0x28), ("query_driver_fields", 0x80)):
        start = entries[name]
        if blob[data_at+start-1:data_at+start+5] != b"\xc3\x68" + size.to_bytes(4, "little"):
            raise ValueError("Unexpected unused SpaceWare entry")
        direct_transfer(blob, pages, data_at, start + 5, b"\xe8", entries["stack_probe"])
    segment = mapping[6] + 0x117c
    vector = ENGINE_DATA_LAYOUT[key][0] + 948
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    data = layout.code_pages * 4096
    if not stored <= segment <= layout.data_size - 2:
        raise ValueError("Invalid conventional memory segment slot")
    for name, site, op in (("allocate_driver_buffer", 65, "66a3"), ("copy_to_driver", 33, "66a1"),
                           ("copy_from_driver", 33, "66a1"), ("mark_driver_buffer", 28, "66a1"),
                           ("call_real_mode_driver", 81, "66a1")):
        data_reference(blob, pages, data_at, entries[name] + site, bytes.fromhex(op), segment, 4)
    check_engine_text(blob, pages, data_at, pos("engine_data", 976) + 948, data, vector, stored, 4, b"\xff\x7f\0\0")
    for name, site, op in (("initialize_spaceware", 79, "a3"), ("call_real_mode_driver", 116, "a0"),
                           ("query_driver_fields", 92, "a0")):
        data_reference(blob, pages, data_at, entries[name] + site, bytes.fromhex(op), vector, 2)
    targets = {"DRIVER_BUFFER_SEGMENT": (2, segment, 4), "DRIVER_INTERRUPT": (2, vector, 2)}
    messages = pos("shared_data", 4008)
    for name, (offset, text) in SPACEWARE_MESSAGES.items():
        target = messages + offset - data
        check_engine_text(blob, pages, data_at, messages + offset, data, target, stored, len(text), text)
        targets[name] = 2, target, 2
    return entries, targets


MOUSE_SHUTDOWN_CALLS = dict(zip(DOS_ORDER, (
    ("early_interface_controls", 5163, 716), ("prologue_interface_controls", 4335, 350),
    ("early_interface_controls", 5283, 557), ("prologue_interface_controls", 4406, 421),
)))
MOUSE_CAMPAIGN_CALLS = {
    "retail-1.00": (53068, 5061, 44670, 11330, 25935),
    "patched-1994-11-04": (52849, 4981, 44428, 11196, 25715),
}
# Independently placed in each game's BSS, relative to its map state.
MOUSE_SLOTS = {
    "MOUSE_CALLBACK": 0x1180, "SEGMENT_REGISTERS": 0x1184,
    "INTERRUPT_EAX": 0x1190, "INTERRUPT_EBX": 0x1194, "INTERRUPT_ECX": 0x1198,
    "INTERRUPT_EDX": 0x119c, "INTERRUPT_EDI": 0x11a4, "INTERRUPT_CARRY": 0x11a8,
    "MOUSE_READY": 0x11ac, "MOUSE_PACKET_OFFSET": 0x11b0, "MOUSE_PACKET_SELECTOR": 0x11b4,
    "MOUSE_REAL_MODE_REGISTERS": 0x11b6, "MOUSE_REAL_MODE_EBX": 0x11c6,
    "MOUSE_REAL_MODE_EDX": 0x11ca, "MOUSE_REAL_MODE_ECX": 0x11ce, "MOUSE_REAL_MODE_EAX": 0x11d2,
    "MOUSE_REAL_MODE_DS": 0x11d8, "MOUSE_SELECTOR_WINDOW": 0x11e6,
    "MOUSE_ALLOCATION_SELECTOR": 0x11e8, "MOUSE_ALLOCATION_SEGMENT": 0x11ea,
}


def mouse_callers(blob, pages, data_at, key, pos, entries):
    owner, size, site = MOUSE_SHUTDOWN_CALLS[key]
    direct_transfer(blob, pages, data_at, pos(owner, size) + site, b"\xe8", entries["shutdown_mouse_extension"])
    if key[1] == "LAART000.DAT":
        length, first, second, low, high = MOUSE_CAMPAIGN_CALLS[key[0]]
        campaign = pos("campaign_game_logic", length)
        for call in (first, second):
            direct_transfer(blob, pages, data_at, campaign + call, b"\xe8", entries["shutdown_mouse_extension"])
        # The only two callers pass (500,10,10) and (2000,20,30).
        # In particular the 5330h shifts are by 10 and 14.
        for call, arguments in ((low, "b8f4010000ba0a00000089d3"), (high, "b8d0070000ba14000000bb1e000000")):
            args = bytes.fromhex(arguments)
            site = campaign + call
            if blob[data_at+site-len(args):data_at+site] != args:
                raise ValueError("Unexpected mouse extension arguments")
            require_no_intersecting_fixups(pages, site - len(args), len(args))
            direct_transfer(blob, pages, data_at, site, b"\xe8", entries["set_mouse_extension_fields"])


def mouse_layout(blob, pages, data_at, layout, key, pos):
    from omf_leaf import MOUSE_UNITS

    mapping = MAP_LOAD_LAYOUT[key]
    base = mapping[0] + mapping[3] + 0x84a0
    entries = {}
    cursor = base
    for name, unit in MOUSE_UNITS.items():
        entries[name] = pos(name, unit.size)
        if entries[name] != cursor:
            raise ValueError("Unexpected mouse entry")
        cursor += unit.size
    if (pos("driver_function_1f", 43) + 43 != base or pos("allocate_pointer", 37) != cursor
            or cursor != base + 1540 or cursor > layout.code_size):
        raise ValueError("Unexpected mouse module extent")
    for name, size in (("runtime_entry", 690), ("get_interrupt_vector", 55), ("dos_interrupt", 30),
                       ("dos_interrupt_segments", 29), ("fill_bytes", 30), ("save_segment_registers", 40)):
        entries[name] = pos(name, size)
    mouse_callers(blob, pages, data_at, key, pos, entries)
    # Retained library functions with no surviving direct calls. Check
    # their frames against the preceding returns and their own data users.
    for name, frame in (("initialize_mouse_extension", "53515256575589e581ec14000000"),
                        ("get_mouse_extension_byte", "53515256575589e581ec04000000"),
                        ("read_mouse_packet", "535156575589e581ec08000000"),
                        ("mouse_extension_function_c2", "53515256575589e581ec04000000")):
        at = data_at + entries[name]
        if not blob.startswith(b"\xc3" + bytes.fromhex(frame), at - 1):
            raise ValueError("Invalid mouse library entry")

    # The protected-mode ES:EDX trampoline is a relocated code address,
    # unlike the near callback pointer stored in BSS. __GETDS loads a
    # word through a second code relocation in the runtime entry.
    handler, runtime = entries["mouse_callback_entry"], entries["runtime_entry"]
    check_handler_address(blob, pages, data_at, entries["set_mouse_callback"] + 25, b"\xc7\x45\xf0", handler)
    check_handler_address(blob, pages, data_at, runtime + 611, b"\x2e\x8e\x1d", runtime + 116)
    direct_transfer(blob, pages, data_at, handler + 1, b"\xe8", runtime + 608)
    if (blob[data_at+handler] != 0x1e or blob[data_at+handler+116:data_at+handler+118] != b"\x1f\xcb"
            or blob[data_at+runtime+615] != 0xc3):
        raise ValueError("Invalid far mouse handler or DS restore")

    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    data = layout.code_pages * 4096
    state = mapping[6]
    if not stored <= state + 0x1180 < state + 0x11ec <= layout.data_size:
        raise ValueError("Invalid mouse BSS")
    targets = {name: (2, state + offset, 4) for name, offset in MOUSE_SLOTS.items()}
    extension = ENGINE_DATA_LAYOUT[key][0] + 952
    check_engine_text(blob, pages, data_at, pos("engine_data", 976) + 952, data, extension, stored, 4, bytes(4))
    targets["MOUSE_EXTENSION_BYTE"] = 2, extension, 2
    targets["MOUSE_CALLBACK_ENTRY"] = 1, handler, 4
    for name, site, opcode, field in (
            ("set_mouse_callback", 33, "a3", "MOUSE_CALLBACK"),
            ("mouse_callback_entry", 33, "833d", "MOUSE_CALLBACK"),
            ("mouse_callback_entry", 108, "ff15", "MOUSE_CALLBACK"),
            ("initialize_mouse_extension", 139, "bb", "MOUSE_ALLOCATION_SELECTOR"),
            ("initialize_mouse_extension", 144, "ba", "MOUSE_ALLOCATION_SEGMENT"),
            ("initialize_mouse_extension", 296, "a1", "MOUSE_SELECTOR_WINDOW"),
            ("shutdown_mouse_extension", 52, "a1", "MOUSE_SELECTOR_WINDOW"),
            ("query_mouse_extension", 49, "66a1", "MOUSE_ALLOCATION_SEGMENT"),
            ("query_mouse_extension", 55, "66a3", "MOUSE_REAL_MODE_DS"),
            ("read_mouse_packet", 81, "8b35", "MOUSE_PACKET_OFFSET"),
            ("initialize_mouse_extension", 253, "a3", "MOUSE_EXTENSION_BYTE"),
            ("get_mouse_extension_byte", 15, "a1", "MOUSE_EXTENSION_BYTE"),
            ("mouse_extension_function_c2", 33, "c705", "MOUSE_REAL_MODE_EAX")):
        _, target, width = targets[field]
        data_reference(blob, pages, data_at, entries[name] + site, bytes.fromhex(opcode), target, width)
    return entries, targets


def qualify_spaceware(reference, fragments):
    from build_c import spaceware_entry
    from omf_leaf import SpaceWareFragment

    return qualify_controller(reference, fragments, SpaceWareFragment, spaceware_entry, spaceware_layout)


def qualify_mouse(reference, fragments):
    from build_c import mouse_entry
    from omf_leaf import MouseFragment

    return qualify_controller(reference, fragments, MouseFragment, mouse_entry, mouse_layout)


def qualify_controller(reference, fragments, fragment_type, build_entry, module_layout):
    for path, fragment in fragments.items():
        stem = Path(path).stem
        if (stem not in fragment_type.units or path != f"src/game/{stem}.asm"
                or type(fragment) is not fragment_type or fragment.stem != stem
                or fragment.bindings != fragment_type.units[stem].bindings or REPLACEMENTS[path] != build_entry(stem)):
            raise ValueError("Expected complete controller units")
    rows = []
    for key in DOS_ORDER:
        version, name = key
        blob = reference_bytes(reference, version, name)
        manifest, image = pinned_image(blob, key)
        layout, pages, data_at = parse(blob)

        def pos(owner, length):
            return complete_placement(image, manifest, f"src/game/{owner}.asm", length) - data_at

        entries, targets = module_layout(blob, pages, data_at, layout, key, pos)
        for path, fragment in fragments.items():
            start, size = entries[fragment.stem], len(fragment)
            defines = {"CODE_BASE": start}
            fixups, relative, absolute = {}, [], []
            for f in fragment.bindings:
                site = f.offset
                if f.kind == "rel32":
                    offset = 608 if f.symbol == "__GETDS" else 0
                    target = entries[Path(f.target_source).stem] + offset
                    direct_transfer(blob, pages, data_at, start + site - 1, b"\xe8", target)
                    defines[f.define] = target - start
                    relative.append(dict(offset=site, symbol=f.symbol, target_source=f.target_source,
                                         code_offset=target, target_source_offset=offset))
                else:
                    obj, target, width = targets[f.define]
                    defines[f.define] = target
                    absolute.append(dict(offset=site, symbol=f.symbol, target_source=f.target_source,
                                         target_object=obj, target_offset=target, symbol_addend=f.symbol_addend,
                                         record_width=width))
                    fixups[site] = obj, target, width
            code = fragment.bind(defines)
            at = data_at + start
            if code != blob[at:at+size]:
                raise ValueError("Bound controller instructions differ")
            compare_fixups(pages, start, size, fixups, fragment.stem)
            physical = require_canonical_page_fixups(pages, start, size, fixups)
            rows.append(dict(source=path, version=version, program=name, code_offset=start, file_offset=at,
                             size=size, kind="code", sha256=hashlib.sha256(code).hexdigest(),
                             omf_rel32_targets=relative, omf_abs32_targets=absolute, le_physical_fixup_records=physical,
                             le_fixups=[dict(offset=p, target_object=o, target_offset=t, record_width=w)
                                        for p, (o, t, w) in sorted(fixups.items())]))
    return rows


# The two LTART programs share instructions but reorder player state and
# initialized data independently. Each row gives both addresses and the
# storage extent, including both slots of an interpolated player field.
PROLOGUE_GLOBALS = {
    "KEY_STATE": (635796, 644536, 256), "BASE_FORWARD": (965540, 974280, 4),
    "BASE_STRAFE": (965536, 974276, 4), "BASE_TURN": (965532, 974272, 4),
    "FORWARD_INPUT": (37181, 45923, 2), "STRAFE_INPUT": (37175, 45917, 2),
    "TURN_INPUT": (37169, 45911, 2), "INPUT_DEVICE": (969818, 978558, 2),
    "DEVICE_SAMPLE": (37566, 46308, 28), "PREVIOUS_SAMPLE": (37538, 46280, 28),
    "INPUT_FLAGS": (37118, 45846, 4), "PREVIOUS_BUTTONS": (6058, 13304, 2),
    "PLAYER_CONTROL_STATE": (36276, 44968, 8), "PANEL_RESOURCE_INDEX": (5618, 5374, 2),
    "PANEL_WALL": (36200, 44900, 4), "WALL_PIC": (832676, 841416, 4096 * 32),
    "PANEL_RESOURCES": (5572, 5328, 40), "SELECTOR_RESOURCE_INDEX": (5616, 5372, 2),
    "SELECTOR_WALL": (36196, 44896, 4), "PACKED_RESOURCE_INDICES": (5851, 5609, 1),
    "SAVED_CLOCK": (36440, 45180, 4), "VIEW_CYCLE": (969852, 978592, 1),
    "PLAYER_SPRITE": (36272, 45012, 4), "VIEW_WIDTH": (36260, 44960, 4),
    "SECTOR_COUNT": (969822, 978562, 2), "SECTORS": (799892, 808632, 1024 * 32),
    "WALLS": (832660, 841400, 4096 * 32), "SPRITES": (636052, 644792, 4096 * 40),
    "SPATIAL_SOUND_ENABLED": (5612, 5368, 2),
    "FIRST_PLAYER": (969810, 978550, 2), "NEXT_PLAYER": (535892, 544632, 4),
    "PLAYER_X": (20380, 29104, 8), "OLD_PLAYER_X": (20372, 29056, 8),
    "PLAYER_Y": (20396, 29112, 8), "OLD_PLAYER_Y": (20388, 29064, 8),
    "PLAYER_Z": (20412, 29120, 8), "OLD_PLAYER_Z": (20404, 29072, 8),
    "PLAYER_ANGLE": (36256, 44980, 4), "OLD_PLAYER_ANGLE": (36244, 44956, 4),
    "VIEW_PITCH": (20444, 29144, 8), "OLD_VIEW_PITCH": (20364, 29096, 8),
    "MAP_ZOOM": (20428, 29136, 8), "OLD_MAP_ZOOM": (19700, 29080, 8),
    "ANIMATION_CLOCK": (36252, 44948, 4), "GAME_CLOCK": (36512, 45240, 4),
    "TICK_STEP": (37536, 46278, 1), "PREVIOUS_TICK_STEP": (37535, 46277, 1),
    "LOCAL_PLAYER": (6056, 13302, 2), "PLAYER_SECTOR": (36292, 45020, 4),
    "VIEW_MODE": (37146, 45874, 2), "INPUT_STATE": (635796, 644536, 256),
    "FLOOR_Z": (799912, 808652, 32768), "OVERLAY_GATE": (36468, 45200, 4),
    "OVERLAY_STARTED": (6040, 5798, 2), "OVERLAY_START": (36432, 45144, 4),
    "OVERLAY_ELAPSED": (36408, 45116, 4),
    "INTERFACE_STATE": (5855, 5613, 2), "INTERFACE_MODE": (5857, 5615, 2),
    "TAG_81_COUNT": (6084, 13330, 2), "TAG_82_COUNT": (6086, 13332, 2),
}
PROLOGUE_INITIAL = {
    "PREVIOUS_BUTTONS": (506, 7996), "PANEL_RESOURCE_INDEX": (66, 66),
    "SELECTOR_RESOURCE_INDEX": (64, 64), "PACKED_RESOURCE_INDICES": (299, 301),
    "PANEL_RESOURCES": (20, 20),
    "SPATIAL_SOUND_ENABLED": (60, 60),
    "OVERLAY_STARTED": (488, 490), "INTERFACE_STATE": (303, 305), "INTERFACE_MODE": (305, 307),
    "LOCAL_PLAYER": (504, 7994), "TAG_81_COUNT": (532, 8022), "TAG_82_COUNT": (534, 8024),
}
PROLOGUE_CALLS = {
    "READ_MOUSE": ("sector_and_input", 382), "READ_CONTROLLER": ("call_real_mode_driver", 0),
    "COPY_BYTES": ("copy_bytes", 0), "ABS_VALUE": ("absolute_integer", 0),
    "APPLY_PANEL_RESOURCE": ("fx_operation_03", 32), "APPLY_SELECTOR_RESOURCE": ("set_music_control", 0),
    "INPUT_EPILOGUE": ("prologue_interface", 1756),
    "RESTORE_REGISTERS": ("prologue_interface", 1761), "INSERT_SPRITE": ("sprite_lists", 216),
    "PREPARE_DISPLAY": ("setup_display", 0), "SET_VIEWPORT": ("view_window", 191),
    "DRAW_VIEW_BORDER": ("draw_clipped_tile", 0), "RANDOM_NUMBER": ("random_next", 0),
    "POINT_IN_SECTOR": ("point_in_sector", 0), "VECTOR_ANGLE": ("angle_and_sqrt", 0),
    "PLAY_SPATIAL_SOUND": ("early_video_interface", 1281),
    "SHOW_RESOURCE": ("early_video_interface", 336), "PLAY_SOUND": ("early_video_interface", 1281),
    "FINISH_SEQUENCE": ("setup_display", 0), "UPDATE_PLAYER": ("prologue_player", 0),
    "ADVANCE_ANIMATIONS": ("animation_advance", 0), "UPDATE_SECTORS": ("prologue_sector_tags", 0),
    "DRAW_ROOMS": ("draw_rooms", 0), "DRAW_MASKS": ("draw_masked_pass", 0),
    "DRAW_SCALED_OVERLAY": ("draw_projected_sprite", 0), "DRAW_MAP_VIEW": ("draw_automap", 0),
    "DRAW_INTERFACE_ONE": ("prologue_interface", 232), "DRAW_INTERFACE_FOUR": ("prologue_interface", 1477),
    "DRAW_INTERFACE_MENU": ("prologue_interface", 983), "SHOW_PROLOGUE_SCREENS": ("prologue_sequence", 0),
    "PRESENT_FRAME": ("present_frame", 20),
}


def prologue_sizes(edition):
    return {
        "sector_and_input": 423, "call_real_mode_driver": 222, "copy_bytes": 37, "absolute_integer": 7,
        "fx_operation_03": 100, "set_music_control": 32, "engine_display_init": 1386, "draw_wall_group": 3664,
        "main_initialize": 63, "prologue_input": 1159, "prologue_spawn": 789, "sprite_lists": 1183, "view_window": 608,
        "draw_clipped_tile": 1209, "random_next": 36, "point_in_sector": 224, "angle_and_sqrt": 352,
        "early_interface_controls": (3795, 3902)[edition], "early_video_interface": (2439, 2262)[edition],
        "game_initialized_state_tables": (556, 9500)[edition], "keyboard_axes": 507, "load_map_file": 428,
        "prologue_intro": (1683, 1641)[edition], "prologue_player": 5959, "prologue_interface": 2155,
        "prologue_sector_tags": (5240, 5242)[edition], "prologue_interface_controls": (4335, 4406)[edition],
        "prologue_view": 789, "prologue_sequence": 125, "prologue_tick": 269, "setup_display": 676,
        "animation_advance": 182, "draw_rooms": 939, "draw_masked_pass": 847, "draw_automap": 3112,
        "draw_projected_sprite": 1403, "present_frame": 682,
    }


def prologue_entries(blob, pages, data_at, pos, edition):
    view, sequence, tick = (pos(s) for s in ("prologue_view", "prologue_sequence", "prologue_tick"))
    if view != (0x5b87, 0x5b77)[edition] or sequence != view + 2944 or tick != sequence + 125:
        raise ValueError("Wrong prologue code layout")
    direct_transfer(blob, pages, data_at, view + 734, b"\xe8", sequence)
    controls = pos("early_interface_controls")
    for offset in (339, 574):
        direct_transfer(blob, pages, data_at, controls + offset - 13*edition, b"\xe8", view)
    for offset in (34, 579 - 13*edition):
        direct_transfer(blob, pages, data_at, controls + offset, b"\xe8", tick)
    direct_transfer(blob, pages, data_at, pos("prologue_sector_tags") + 892, b"\xe8", tick + 193)
    spawn = pos("prologue_spawn")
    if spawn != tick + 269 or spawn + 789 != pos("prologue_input"):
        raise ValueError("Wrong prologue spawn boundaries")
    for owner, site, entry in (("main_initialize", 32, 0), ("prologue_interface_controls", 877 + 71*edition, 232),
                               ("prologue_player", 5600, 232), ("prologue_player", 5935, 601)):
        direct_transfer(blob, pages, data_at, pos(owner) + site, b"\xe8", spawn + entry)
    # The sector picker has no direct caller. Check its whole stack frame,
    # the preceding RET and both calls between adjacent public functions.
    if (blob[data_at+spawn+399:data_at+spawn+415] != bytes.fromhex("c35156575583ec04505253bd00010000")
            or blob[data_at+spawn+593:data_at+spawn+601] != bytes.fromhex("83c4105d5f5e59c3")):
        raise ValueError("Missing sector picker frame")
    direct_transfer(blob, pages, data_at, spawn + 426, b"\xe8", pos("random_next"))
    direct_transfer(blob, pages, data_at, spawn + 561, b"\xe8", pos("point_in_sector"))
    direct_transfer(blob, pages, data_at, controls + 29, b"\xe8", pos("prologue_input"))
    tail = pos("prologue_interface") + 1756
    if blob[data_at+tail:data_at+tail+10] != bytes.fromhex("83c40c5d5f5e5a595bc3"):
        raise ValueError("Unexpected shared input and player return")
    require_no_intersecting_fixups(pages, tail, 10)
    for site in (2080, 2255, 2333, 2467):
        direct_transfer(blob, pages, data_at, pos("prologue_player") + site, b"\xe8", tick + 193)


# Each side of interpolation checks the other's loads and stores.
PROLOGUE_INTERPOLATION = {
    "FIRST_PLAYER": (4, "66a1", 35, "0fbf15"), "NEXT_PLAYER": (106, "668b0455", 257, "0fbf1455"),
    "PLAYER_X": (19, "8b1c95", 51, "8b0c95"), "OLD_PLAYER_X": (26, "891c95", 71, "030c95"),
    "PLAYER_Y": (33, "8b1c95", 81, "8b0c95"), "OLD_PLAYER_Y": (40, "891c95", 101, "030c95"),
    "PLAYER_Z": (47, "8b1c95", 112, "8b0c95"), "OLD_PLAYER_Z": (54, "891c95", 132, "030c95"),
    "VIEW_PITCH": (61, "8b1c95", 143, "8b0c95"), "OLD_VIEW_PITCH": (68, "891c95", 163, "8b3495"),
    "PLAYER_ANGLE": (76, "668b1c55", 177, "0fbf0c55"), "OLD_PLAYER_ANGLE": (84, "66891c55", 185, "0fbf3455"),
    "MAP_ZOOM": (91, "8b1c95", 225, "8b0c95"), "OLD_MAP_ZOOM": (98, "891c95", 245, "030c95"),
}


def prologue_witnesses(edition):
    e = edition
    return {
        "PLAYER_SPRITE": ("prologue_interface_controls", 741 + 71*e, "66c70455"),
        "VIEW_WIDTH": ("prologue_interface_controls", 772 + 71*e, "66c70455"),
        "SECTOR_COUNT": ("load_map_file", 212, "ba"), "SECTORS": ("load_map_file", 270, "ba"),
        "WALLS": ("load_map_file", 313, "81c2"), "SPRITES": ("load_map_file", 360, "ba"),
        "KEY_STATE": ("keyboard_axes", 127, "80b8"), "BASE_FORWARD": ("keyboard_axes", 228, "8b2d"),
        "BASE_STRAFE": ("keyboard_axes", 136, "8b15"), "BASE_TURN": ("keyboard_axes", 39, "a1"),
        "FORWARD_INPUT": ("prologue_player", 223, "80b8"), "STRAFE_INPUT": ("prologue_player", 167, "0fbe80"),
        "TURN_INPUT": ("prologue_player", 549, "0fbe9b"), "INPUT_FLAGS": ("prologue_player", 1758, "668b90"),
        "INPUT_DEVICE": ("engine_display_init", 424, "66c705"),
        "PANEL_WALL": ("prologue_interface_controls", 3631 + 71*e, "a3"),
        "SELECTOR_WALL": ("prologue_interface_controls", 3642 + 71*e, "a3"),
        "WALL_PIC": ("load_map_file", 313, "81c2"), "SAVED_CLOCK": ("prologue_interface", 2120, "a1"),
        "VIEW_CYCLE": ("draw_wall_group", 3033, "a0"), "PLAYER_CONTROL_STATE": ("prologue_input", 644, "833c95"),
        "INPUT_STATE": ("keyboard_axes", 127, "80b8"), "PLAYER_SECTOR": ("prologue_sector_tags", 37, "0fbf0445"),
        "TICK_STEP": ("prologue_sector_tags", 2809, "0fb615"),
        "PREVIOUS_TICK_STEP": ("early_interface_controls", 400 - 13*e, "0fb60d"),
        "GAME_CLOCK": ("early_interface_controls", 458 - 13*e, "a1"),
        "ANIMATION_CLOCK": ("prologue_interface_controls", 4228 + 71*e, "a3"),
        "VIEW_MODE": ("prologue_interface_controls", 701 + 71*e, "c682"),
        "OVERLAY_GATE": ("prologue_interface_controls", 818 + 71*e, "66c70445"),
        "OVERLAY_ELAPSED": ("prologue_intro", (326, 163)[e], ("813d", "a3")[e]),
        "FLOOR_Z": ("load_map_file", 270, "ba"),
    }


def prologue_state(blob, pages, data_at, pos, layout, key, edition, stem, field):
    from omf_leaf import PROLOGUE_MEMBERS
    name = "SPRITES" if field.define.startswith("SPRITE_") else field.define
    value, length = PROLOGUE_GLOBALS[name][edition], PROLOGUE_GLOBALS[name][2]
    if name == "SPRITES":
        value += PROLOGUE_MEMBERS[field.define]
    base = value - PROLOGUE_MEMBERS.get(field.define, 0)
    wide = ("FIRST_PLAYER", "NEXT_PLAYER", "INPUT_STATE", "FLOOR_Z", "SECTOR_COUNT", "SECTORS", "WALLS", "SPRITES",
            "KEY_STATE", "BASE_FORWARD", "BASE_STRAFE", "BASE_TURN", "INPUT_DEVICE", "WALL_PIC", "VIEW_CYCLE")
    width = 4 if name in wide else 2
    stored = (layout.data_pages - 1) * 4096 + layout.final_page_size
    if (not 0 <= base <= layout.data_size - length or not 0 <= field.symbol_addend < length
            or name not in PROLOGUE_INITIAL and base < stored):
        raise ValueError("Invalid prologue data span")
    if name in PROLOGUE_INITIAL:
        owner = "game_initialized_state_tables"
        site = pos(owner) + PROLOGUE_INITIAL[name][edition]
        expected = {
            "PANEL_RESOURCE_INDEX": b"\x08\0", "SELECTOR_RESOURCE_INDEX": b"\x07\0",
            "PACKED_RESOURCE_INDICES": b"\x88",
            "PANEL_RESOURCES": struct.pack("<10i", 0, 28, 56, 84, 112, 140, 168, 196, 224, 255),
        }.get(name, bytes(length))
        check_engine_text(blob, pages, data_at, site, layout.code_pages * 4096, base, stored, length, expected)
    else:
        if name in PROLOGUE_INTERPOLATION:
            row = PROLOGUE_INTERPOLATION[name]
            if stem == "prologue_tick":
                owner, (site, opcode) = "prologue_view", row[2:]
            else:
                owner, (site, opcode) = "prologue_tick", row[:2]
        elif name in ("DEVICE_SAMPLE", "PREVIOUS_SAMPLE"):
            # The driver takes the current sample. A 28-byte copy transfers it
            # to or from the preceding buffer according to the ready flag.
            owner = "prologue_input"
            if name == "DEVICE_SAMPLE":
                site, opcode = (234, "b8") if field.offset == 215 else (215, "ba")
            else:
                site, opcode = (246, "b8") if field.offset == 239 else (239, "ba")
            p = data_at + pos(owner)
            if (PROLOGUE_GLOBALS["PREVIOUS_SAMPLE"][edition] + length != PROLOGUE_GLOBALS["DEVICE_SAMPLE"][edition]
                    or blob[p+255:p+260] != bytes.fromhex("bb1c000000")):
                raise ValueError("Unexpected controller sample layout")
        elif name == "OVERLAY_START":
            owner = "prologue_view"
            site, opcode = (507, "2b05") if field.offset == 459 else (459, "a3")
        else:
            owner, site, opcode = prologue_witnesses(edition)[name]
        mapping = MAP_LOAD_LAYOUT[key]
        arrays = {"INPUT_STATE": mapping[6] - 0x507d4, "KEY_STATE": mapping[6] - 0x507d4,
                  "BASE_TURN": mapping[6] + 52, "BASE_STRAFE": mapping[6] + 56, "BASE_FORWARD": mapping[6] + 60,
                  "INPUT_DEVICE": mapping[6] + 0x10f2, "WALL_PIC": mapping[-2] + 0x8000,
                  "FLOOR_Z": mapping[-2], "SECTORS": mapping[-2], "WALLS": mapping[-2] + 0x8000,
                  "SECTOR_COUNT": mapping[8], "SPRITES": mapping[-1]}
        if name in arrays and base != arrays[name]:
            raise ValueError("Unexpected prologue map array")
        data_reference(blob, pages, data_at, pos(owner) + site, bytes.fromhex(opcode), base, width)
    if field.target_source != f"src/game/{owner}.asm":
        raise ValueError("Wrong prologue state owner")
    return value, base + field.symbol_addend, width


def qualify_prologue(reference, assembly, fragment):
    from omf_leaf import PROLOGUE_UNITS, PrologueFragment, prologue_opcode
    from build_c import prologue_entry

    stem = Path(assembly).stem
    unit = PROLOGUE_UNITS[stem]
    if (assembly != f"src/game/{stem}.asm" or type(fragment) is not PrologueFragment
            or fragment.bindings != unit.bindings or REPLACEMENTS[assembly] != prologue_entry(stem)):
        raise ValueError("Expected a complete prologue unit")
    results = []
    for edition, key in enumerate(k for k in DOS_ORDER if k[1] == "LTART000.DAT"):
        version, name = key
        blob = reference_bytes(reference, version, name)
        manifest, image = pinned_image(blob, key)
        layout, pages, data_at = parse(blob)
        sizes = prologue_sizes(edition)

        def pos(owner):
            if owner == "prologue_intro":
                # The intro and its audio helper share one NASM source.
                intro = complete_placement(image, manifest, "src/game/prologue_input.asm", 1159) + 1159
                timer = complete_placement(image, manifest, "src/game/timer.asm", 626)
                if timer != intro + sizes[owner] + 97:
                    raise ValueError("Wrong prologue intro span")
                return intro - data_at
            return complete_placement(image, manifest, f"src/game/{owner}.asm", sizes[owner]) - data_at

        prologue_entries(blob, pages, data_at, pos, edition)
        start, size = pos(stem), unit.size
        if not 0 <= start <= layout.code_size - size or sizes[stem] != size:
            raise ValueError("Unexpected prologue placement")
        at = data_at + start
        defines, fixups, relative, absolute = {}, {}, [], []
        for field in fragment.bindings:
            site = field.offset
            if field.kind == "rel32":
                owner, entry = PROLOGUE_CALLS[field.define]
                if field.target_source != f"src/game/{owner}.asm" or not 0 <= entry < sizes[owner]:
                    raise ValueError("Wrong prologue callee")
                target = pos(owner) + entry
                opcode = prologue_opcode(field)
                direct_transfer(blob, pages, data_at, start + site - len(opcode), opcode, target)
                defines[field.define] = target - start
                relative.append(dict(offset=site, symbol=field.symbol, target_source=field.target_source,
                                     code_offset=target, target_source_offset=entry))
                continue
            value, target, width = prologue_state(blob, pages, data_at, pos, layout, key, edition, stem, field)
            defines[field.define] = value
            absolute.append(dict(offset=site, symbol=field.symbol, target_source=field.target_source, target_object=2,
                                 target_offset=target, symbol_addend=field.symbol_addend, record_width=width))
            fixups[site] = (2, target, width)
        code = fragment.bind(defines)
        if blob[at:at+size] != code:
            raise ValueError("Bound prologue CODE differs")
        compare_fixups(pages, start, size, fixups, stem)
        physical = require_canonical_page_fixups(pages, start, size, fixups)
        results.append(dict(source=assembly, version=version, program=name, code_offset=start, file_offset=at,
                            size=size, kind="code", sha256=hashlib.sha256(code).hexdigest(),
                            omf_rel32_targets=relative, omf_abs32_targets=absolute, le_physical_fixup_records=physical,
                            le_fixups=[dict(offset=o, target_object=obj, target_offset=t, record_width=w)
                                       for o, (obj, t, w) in sorted(fixups.items())]))
    return results


def qualify(reference, replacements):
    token = _inputs.set({})
    try:
        return _qualify(reference, replacements)
    finally:
        _inputs.reset(token)


def fli_layout(row, assembly, fragment):
    """Select both programs for the edition compiled into this module."""
    from build_c import fli_entry
    from omf_leaf import FLI_DISPATCH, fli_source

    stem = row["source"]
    editions = row["editions"]
    if (row["size"] != FLI_UNITS[stem][0][0]
            or [(e["version"], e["name"]) for e in editions] != list(DOS_ORDER)):
        raise ValueError("Incomplete FLI layout")
    selected = []
    for edition in editions:
        update = edition["version"] == "patched-1994-11-04"
        size, _ = FLI_UNITS[stem][update]
        path = fli_source(stem, update)
        if (edition.get("source", stem) != Path(path).stem
                or edition["defines"] != {"PATCHED": int(update)}
                or edition.get("size", row["size"]) != size):
            raise ValueError("Incorrect FLI edition or stack check")
        if assembly != path:
            continue
        bindings = fli_bindings(stem, update)
        kind = Rel32Fragment if bindings else bytes
        if stem == "play_fli":
            kind = Mixed32Fragment
        elif stem == "dispatch_fli_chunks":
            kind = FLI_DISPATCH[update]
        calls = {b.define for b in bindings if getattr(b, "kind", "rel32") == "rel32"}
        if stem == "decode_fli_delta":
            calls.add("FRAME_RETURN")
        if (type(fragment) is not kind or len(fragment) != size or set(edition["calls"]) != calls
                or getattr(fragment, "bindings", ()) != bindings
                or REPLACEMENTS[assembly] != fli_entry(stem, update=update)):
            raise ValueError("Incorrect FLI object or external calls")
        selected.append(edition)
    if len(selected) != 2:
        raise ValueError("Missing FLI edition")
    return dict(row, size=len(fragment), editions=selected)


# Caller sizes and CALL opcodes in early_interface_controls, in DOS_ORDER.
FLI_PLAYERS = ((5163, (0x128, 0x139, 0x23d)), (3795, (0x29e,)),
               (5283, (0x2e7, 0x2f8, 0x31a)), (3902, (0x368,)))


def check_fli_entries(blob, pages, data_at, version, name, assembly, start, size):
    """Check the intact object, its public entries and the decoder's shared exit."""
    from omf_leaf import fli_source, fli_spans

    manifest = game_manifest()
    image, = (im for im in manifest["images"] if (im["version"], im["program"]) == (version, name))
    update = version == "patched-1994-11-04"
    positions = {}
    if assembly not in {fli_source(s, update) for s in FLI_UNITS}:
        raise ValueError("Unknown FLI assembly or release")
    for stem, offset, length, _ in fli_spans(update):
        path = fli_source(stem, update)
        pos = complete_placement(image, manifest, path, length) - data_at
        positions[stem] = pos
        if pos != positions["play_fli"] + offset or (path == assembly and (pos, length) != (start, size)):
            raise ValueError("Displaced FLI public or companion")
    player = positions["play_fli"]
    controls, calls = FLI_PLAYERS[DOS_ORDER.index((version, name))]
    origin = complete_placement(image, manifest, "src/game/early_interface_controls.asm", controls) - data_at
    for site in calls:
        direct_transfer(blob, pages, data_at, origin + site, b"\xe8", player)
    reader = positions["read_fli_frame"]
    for site in ((117, 227) if update else (127, 214)):
        direct_transfer(blob, pages, data_at, player + site, b"\xe8", reader)

    shift = 10 if update else 0
    table = positions["dispatch_fli_chunks"]
    direct_transfer(blob, pages, data_at, reader + 126 - shift, b"\xe8", table + 24)
    for at, target in ((92, "upload_fli_palette"), (103, "decode_fli_delta"),
                       (119, "decode_fli_byte_runs")):
        direct_transfer(blob, pages, data_at, table + at - shift, b"\xe8", positions[target])
    if blob[data_at+table+114-shift:data_at+table+119-shift] != bytes.fromhex("bbc8000000"):
        raise ValueError("Changed FLI scanline count")
    tail = table - 6
    if blob[data_at+tail:data_at+table] != bytes.fromhex("5d5f5e595bc3"):
        raise ValueError("Incorrect FLI frame restore sequence")
    direct_transfer(blob, pages, data_at, positions["decode_fli_delta"] + 285 - shift, b"\xe9", tail)
    return tail


def fli_targets(fragment, row, edition, assembly, start, defines, blob):
    """Resolve OMF calls, DATA operands and internal CODE addends independently."""
    from omf_leaf import template_bytes

    stem = row["source"]
    version, name = key = edition["version"], edition["name"]
    update = version == "patched-1994-11-04"
    manifest, image = pinned_image(blob, key)
    layout, pages, data_at = parse(blob)
    tail = check_fli_entries(blob, pages, data_at, version, name, assembly, start, len(fragment))
    if hashlib.sha256(template_bytes(fragment)).hexdigest() != FLI_UNITS[stem][update][1]:
        raise ValueError("Incorrect FLI compiler digest")

    def placed(source, size):
        return complete_placement(image, manifest, source, size) - data_at

    expected, fields, values, calls = {}, {}, {}, {}
    absolute, relative = [], []
    if stem == "decode_fli_delta":
        # Watcom merges this exit without an external OMF operand.
        calls["FRAME_RETURN"] = tail - start
    for binding in getattr(fragment, "bindings", ()):
        label, site, owner = binding.define, binding.offset, binding.target_source
        record = dict(offset=site, symbol=binding.symbol, target_source=owner)
        if getattr(binding, "kind", "rel32") == "rel32":
            target_entry = REPLACEMENTS.get(owner)
            if target_entry:
                if (target_entry["symbol"] != binding.symbol or target_entry.get("kind", "code") != "code"
                        or target_entry.get("le_object", 1) != 1):
                    raise ValueError("Incorrect FLI call target symbol")
                target = placed(owner, target_entry["size"]) + target_entry.get("entry_offset", 0)
            else:
                sizes = {"src/game/stack_probe.asm": 19}
                target = placed(owner, sizes[owner])
            opcode = b"\xe9" if label == "TERMINATE_WITH_ERROR" else b"\xe8"
            direct_transfer(blob, pages, data_at, start+site-1, opcode, target)
            calls[label] = target - start
            relative.append(dict(record, code_offset=target))
            continue
        if label == "READ_BINARY":
            length, offset, payload = 4008, 440, b"rb\0"
        else:
            length, offset, payload = 976, 956, struct.pack("<I", 0xa0000)
        address = placed(owner, length) + offset
        target = address - layout.code_pages * 4096
        if (not 0 <= target <= min(layout.data_size, 0x10000)-len(payload)
                or blob[data_at+address:data_at+address+len(payload)] != payload):
            raise ValueError("Incorrect FLI mode string or initial VGA pointer")
        require_no_intersecting_fixups(pages, address, len(payload))
        expected[site] = (2, target, 2)
        field = dict(symbol=label, target=2, width=2, delta=None, sites=[])
        fields.setdefault(label, field)["sites"].append(site)
        values[label] = target
        absolute.append(dict(record, target_object=2, target_offset=target, record_width=2))
    for site, delta in getattr(fragment, "internal_targets", ()):
        label = f"TABLE_TARGET_{site // 4}" if site < 24 else "FLI_CHUNK_TABLE"
        expected[site] = (1, start+delta, 4)
        fields[label] = dict(symbol=label, target=1, width=4, delta=None, sites=[site])
        values[label] = start + delta
        absolute.append(dict(offset=site, symbol=label, internal=True, target_object=1,
                             target_offset=start+delta, record_width=4))
    if (edition.get("fields", row["fields"]) != list(fields.values()) or edition["values"] != values
            or edition["calls"] != calls or defines != dict(calls, CODE_BASE=start, PATCHED=int(update))):
        raise ValueError("Incorrect FLI fields, table targets or calls")
    defines.update(values)
    return expected, absolute, relative


def _qualify(reference, replacements):
    from omf_leaf import MOUSE_UNITS, PROLOGUE_UNITS, SPACEWARE_UNITS

    drivers = {k: v for k, v in replacements.items() if Path(k).stem in SPACEWARE_UNITS}
    mouse = {k: v for k, v in replacements.items() if Path(k).stem in MOUSE_UNITS}
    results = qualify_spaceware(reference, drivers) if drivers else []
    if mouse:
        results.extend(qualify_mouse(reference, mouse))
    for assembly, fragment in replacements.items():
        if assembly in drivers or assembly in mouse:
            continue
        if Path(assembly).stem in PROLOGUE_UNITS:
            results.extend(qualify_prologue(reference, assembly, fragment))
            continue
        if Path(assembly).stem in SUPPORT_STARTS:
            results.extend(qualify_support(reference, assembly, fragment))
            continue
        if Path(assembly).stem in MATH_INCOMING:
            results.extend(qualify_math(reference, assembly, fragment))
            continue
        if Path(assembly).stem in ENGINE_SPANS:
            results.extend(qualify_engine(reference, assembly, fragment))
            continue
        if REPLACEMENTS[assembly].get("le_object", 1) == 2:
            manifest = game_manifest()
            results.extend(qualify_data_object(reference, assembly, fragment, manifest))
            continue
        if REPLACEMENTS[assembly].get("le_object", 1) != 1:
            raise ValueError("Unsupported C leaf LE object")
        stem = Path(assembly).stem
        if stem.removesuffix("_update") in FLI_UNITS:
            stem = stem.removesuffix("_update")
        matches = [item for item in ENGINE_HELPER_LAYOUTS if item["source"] == stem]
        if len(matches) != 1:
            raise ValueError(f"Expected one qualified helper layout for {assembly}")
        row = matches[0]
        if stem in FLI_UNITS:
            row = fli_layout(row, assembly, fragment)
        runtime_helper = row["source"] in RUNTIME_GETTERS or row["source"] in PORT_WRITERS
        dos_service = row["source"] in DOS_STARTS
        if dos_service:
            require_dos_editions(row)
        voice_memory = row["source"] in VOICE_MEMORY or row["source"] in GF1_LAYOUT
        if voice_memory:
            require_voice_editions(row)
        if runtime_helper:
            require_runtime_editions(row)
        if row['source'] in PORT_READER_SIZES:require_port_reader_editions(row)
        if row['source'] in CALLBACK_SETTER_SOURCES:require_callback_setter_editions(row)
        if row['source']=='fx_operation_10':require_fx10_editions(row)
        if row['source'] in ('voice_support_35c70','voice_support_35c94'):require_voice_config_editions(row)
        if row['source'] in ('available_stack_bytes','voice_operation_30140'):require_runtime_small_editions(row)
        if row['source'] in ('voice_support_35be8','voice_support_35bfb'):require_voice_critical_editions(row)
        if row['source']=='fx_operation_12':require_fx12_editions(row)
        if row['source']=='fx_operation_01':require_fx01_editions(row)
        if row['source']=='fx_operation_09':require_fx09_editions(row)
        if row['source']=='fx_operation_04':require_fx04_editions(row)
        if row['source']=='fx_operation_05':require_fx05_editions(row)
        if row['source']=='fx_operation_11':require_fx11_editions(row)
        if row["source"] in (*FX_DISPATCH_UNITS, *AUDIO_SERVICES, *GAME_AUDIO):
            keys = [(ed["version"], ed["name"]) for ed in row["editions"]]
            units = next(group for group in (AUDIO_SERVICES, FX_DISPATCH_UNITS, GAME_AUDIO)
                         if row["source"] in group)
            size = units[row["source"]][3]
            if (len(keys) != 4 or set(keys) != set(DOS_ORDER) or row["size"] != size
                    or any(ed.get("size", size) != size for ed in row["editions"])):
                raise ValueError("Audio dispatch requires four complete editions")
        physical_audit = stem in FLI_UNITS or dos_service or runtime_helper or voice_memory or row["source"] in (
            *FX_DISPATCH_UNITS, *AUDIO_SERVICES, *GAME_AUDIO,
            "build_pitch_table", "pitch_scale", "dma_program_transfer", "dma_current_address", "dma_remaining_count",
            "music_runtime_error_message", "initialize_runtime_callbacks", "shared_library_2dc8e",
            "shared_library_2dc62", "voice_support_35be8", "voice_support_35bfb", "available_stack_bytes",
            "voice_operation_30140", "voice_support_35c70", "voice_support_35c94", "fx_operation_01",
            "set_voice_callback", "set_voice_callback_alternate", "read_port_byte", "voice_support_35c58")
        if (row["fields"] and not isinstance(fragment, (Abs32Fragment, Mixed32Fragment))) or row["size"] not in (0, len(fragment)):
            raise ValueError("C leaf must cover a complete declared span without relocations")
        for edition in row["editions"]:
            if edition.get("size", row["size"]) == 0:
                # An absent release variant contributes no code or qualification.
                if edition.get("fields"):
                    raise ValueError("Absent C leaf variant cannot declare relocation fields")
                continue
            version, name = edition["version"], edition["name"]
            blob = reference_bytes(reference, version, name)
            if hashlib.sha256(blob).hexdigest() != TARGETS[version, name]:
                raise ValueError(f"Unpinned reference: {version}/{name}")
            _, pages, data_at = parse(blob)
            mapping = MAP_LOAD_LAYOUT[version, name]
            start = mapping[0] + mapping[3] - 0x40c4 + row["offset"] + edition.get("offset_delta", 0)
            defines = dict(edition["calls"], CODE_BASE=start)
            defines.update(edition.get("defines", {}))
            expected_fixups, absolute_targets, mixed_relative_targets = {}, [], []
            if row['source'] in CALLBACK_SETTER_SOURCES:qualify_callback_setter(fragment,row,edition,start,version,name,blob)
            if row['source'] in PORT_READER_SIZES:qualify_port_reader(fragment,row,edition,start,version,name,blob)
            if stem in FLI_UNITS:
                expected_fixups, absolute_targets, mixed_relative_targets = fli_targets(
                    fragment, row, edition, assembly, start, defines, blob)
            elif dos_service:
                expected_fixups, absolute_targets = dos_service_targets(
                    fragment, row, edition, start, version, name, defines, blob)
            elif voice_memory:
                check = gf1_targets if row["source"] in GF1_LAYOUT else voice_memory_targets
                expected_fixups, absolute_targets = check(fragment, row, edition, start, version, name, defines, blob)
            elif runtime_helper:
                expected_fixups, absolute_targets = runtime_helper_targets(
                    fragment, row, edition, start, version, name, defines, blob)
            elif isinstance(fragment, Abs32Fragment):
                expected_fixups, absolute_targets = absolute_leaf_targets(
                    fragment, row, edition, mapping, start, version, name, defines, blob)
            elif isinstance(fragment, Mixed32Fragment):
                expected_fixups, absolute_targets, mixed_relative_targets = mixed_leaf_targets(
                    fragment, row, edition, mapping, start, version, name, defines, blob)
            code = bind_replacement(fragment, defines)
            if (edition.get("fields") and not isinstance(fragment, (Abs32Fragment, Mixed32Fragment))) or edition.get("size", row["size"]) != len(code):
                raise ValueError("Edition-specific C leaf layout is unsupported")
            if blob[data_at+start:data_at+start+len(code)] != code:
                raise ValueError(f"{version}/{name}: C code differs at {start:#x}")
            compare_fixups(pages, start, len(code), expected_fixups, f"{version}/{name} C leaf")
            if physical_audit:
                physical_fixups=require_canonical_page_fixups(pages,start,len(code),expected_fixups)
            else:
                require_expected_intersecting_fixups(pages, start, len(code), expected_fixups,
                                                     unique=isinstance(fragment, (Mixed32Fragment, Abs32Fragment)))
            relative_targets = mixed_relative_targets
            if stem not in FLI_UNITS and (isinstance(fragment, Rel32Fragment)
                    or ((dos_service or voice_memory) and isinstance(fragment, Mixed32Fragment))):
                for binding in fragment.bindings:
                    if isinstance(fragment, Mixed32Fragment) and binding.kind != "rel32":
                        continue
                    if row['source']=='scan_floating_argument':
                        manifest=game_manifest()
                        relative_targets.append(scan_float_relative_target(fragment,binding,row,defines,start,blob,manifest,version,name))
                        continue
                    if row["source"] in ("runtime_platform_37580", "runtime_platform_375fc") and binding.symbol == "__GETDS":
                        # gf1_targets checks the internal startup entry and its selector fixup.
                        target = start + defines[binding.define]
                        direct_transfer(blob, pages, data_at, start + binding.offset - 1, b"\xe8", target)
                        relative_targets.append(dict(offset=binding.offset, symbol=binding.symbol,
                                                     target_source=binding.target_source, code_offset=target))
                        continue
                    targets = [item for item in ENGINE_HELPER_LAYOUTS
                               if item["source"] == Path(binding.target_source).stem]
                    if len(targets) != 1:
                        raise ValueError("Unknown or ambiguous C relative target")
                    target_row = targets[0]
                    if binding.target_source != f"src/game/{target_row['source']}.asm":
                        raise ValueError("Relative target must use its canonical assembly path")
                    target_edition = next(item for item in target_row["editions"]
                                          if (item["version"], item["name"]) == (version, name))
                    target = (mapping[0] + mapping[3] - 0x40c4 + target_row["offset"]
                              + target_edition.get("offset_delta", 0))
                    target_entry = REPLACEMENTS.get(binding.target_source)
                    if row["source"] == "music_operation_33e20" and binding.define == "FUNCTION_37528":
                        target = gf1_signed_target(binding, target_entry, blob, pages, data_at, target)
                    elif target_entry and (target_entry["symbol"] != binding.symbol or
                                           target_entry.get("kind", "code") != "code" or
                                           target_entry.get("le_object", 1) != 1):
                        raise ValueError("C symbol binding does not identify the declared CODE target")
                    actual = start + binding.offset+4 + int.from_bytes(
                        code[binding.offset:binding.offset+4], "little", signed=True)
                    if actual != target:
                        raise ValueError("Bound C relative branch selects a different routine")
                    relative_targets.append(dict(offset=binding.offset, symbol=binding.symbol,
                                                 target_source=binding.target_source, code_offset=target))
            results.append(dict(source=assembly, version=version, program=name,
                                code_offset=start, file_offset=data_at+start,
                                size=len(code), kind=REPLACEMENTS[assembly].get("kind", "code"),
                                sha256=hashlib.sha256(code).hexdigest(),
                                omf_rel32_targets=relative_targets, omf_abs32_targets=absolute_targets,
                                le_fixups=[dict(offset=offset, target_object=target[0],
                                                target_offset=target[1], record_width=target[2])
                                           for offset, target in sorted(expected_fixups.items())]))
            if physical_audit:
                results[-1]['le_physical_fixup_records']=physical_fixups
            if stem in FLI_UNITS:
                constants = sum(n for _, n in REPLACEMENTS[assembly].get("data_ranges", []))
                results[-1].update(c_instruction_bytes=len(code)-constants, c_data_bytes=constants,
                                   inline_assembly_instruction_bytes=0)
            if (dos_service or voice_memory or row["source"] in GAME_AUDIO
                    or row["source"] in PORT_WRITERS or row["source"] in PORT_READER_SIZES):
                inline = sum(n for _, n in REPLACEMENTS[assembly].get("inline_ranges", []))
                results[-1].update(inline_assembly_instruction_bytes=inline, c_instruction_bytes=len(code)-inline)
            if row['source'] in CALLBACK_SETTER_SOURCES:
                results[-1]['inline_assembly_instruction_bytes']=7
                results[-1]['c_instruction_bytes']=33
            if row["source"] in ("shared_library_2e0d3", "shared_library_2e0f5"):
                manifest, image = pinned_image(blob, (version, name))
                _, pages, data_at = parse(blob)
                check_format_lengths(blob, pages, image, manifest, data_at)
            if assembly in FORMAT_PARSER_SOURCES:
                manifest=game_manifest()
                results[-1]['full_module_context']=format_parser_module_context(blob,manifest,version,name)
            if row['source']=='close_runtime_streams_body':
                manifest=game_manifest()
                results[-1]['full_entry_context']=close_streams_entry_context(blob,manifest,version,name,mapping,start)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("work", type=Path, help="fresh scratch directory retaining compiler evidence")
    parser.add_argument("--wcc386", type=Path, required=True)
    parser.add_argument("--wcc386-901", type=Path, help="pinned Watcom 9.01 compiler frontend for string leaves")
    parser.add_argument("--wcc386-95b", type=Path, help="optional pinned Watcom 9.5b profile compiler")
    parser.add_argument("--dosbox", type=Path, required=True)
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=False)
    replacements = compile_replacements(args.wcc386, args.dosbox, args.work,
                                        wcc386_95b=args.wcc386_95b, wcc386_901=args.wcc386_901)
    results = qualify(args.reference, replacements)
    (args.work / "qualification.json").write_text(json.dumps(results, indent=2)+"\n",
                                                encoding="utf-8", newline="\n")
    for result in results:
        if result.get('inline_assembly_instruction_bytes'):
            print(f"{result['version']}/{result['program']}: {result['c_instruction_bytes']} C instruction bytes, "
                  f"{result['inline_assembly_instruction_bytes']} inline assembly bytes, {len(result['le_fixups'])} LE fixups")
        else:
            print(f"{result['version']}/{result['program']}: {result['size']} exact C "
                  f"{result['kind']} bytes, {len(result['le_fixups'])} LE fixups")


if __name__ == "__main__":
    main()
