"""Execute the GAMEDEF token readers, parser and first pass on synthetic input."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {'strcmp': 2, 'printf': 3, 'atol': 1, 'toupper': 1, 'puts': 1,
             'kopen4load': 2, 'kfilelength': 1, 'kread': 3, 'kclose': 1}
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs, cdecl=('printf',))
    text, script, names, values, words, include = range(0x4a0000, 0x500000, 0x10000)
    temp = sym['_tempbuf']
    table = bytearray(256)
    for c in range(128):
        if chr(c).isalpha():
            table[c + 1] = 0x40
        if chr(c).isdigit():
            table[c + 1] = 0x20
    put(sym['__IsTable'], '256s', bytes(table))
    # Synthetic names exercise every dispatch slot, including the four
    # uninitialized pointers at the end of the shipped keyword table.
    for i in range(118):
        put(sym['_keyw'] + i * 4, 'I', words + i * 16)
        put(words + i * 16, '16s', f'w{i}'.encode('ascii'))

    def store(addr, data):
        put(addr, f'{len(data)}s', data)

    def check_bytes(addr, data, why):
        require(get(addr, f'{len(data)}s') == (data,), why)

    def read(key, fmt='I'):
        return get(sym['_' + key], fmt)[0]

    def start(source, *, count=0, line=17):
        store(text, source.encode('ascii') + b'\0\0')
        for key, value in (('textptr', text), ('scriptptr', script), ('label', names),
                           ('labelcode', values), ('labelcnt', count), ('parsing_actor', 0)):
            put(sym['_' + key], 'I', value)
        put(sym['_line_number'], 'H', line)
        put(sym['_brace_depth'], 'h', 0)
        for key in ('error', 'warning', 'checking_ifelse', 'parsing_state'):
            put(sym['_' + key], 'B', 0)
        store(script - 4, b'\xa5' * 136)
        store(names, b'\0' * 256)
        store(values, b'\xa5' * 16)
        store(temp, b'?' * 80)

    def scan(match, token=None, *, left=temp):
        # Every strcmp is checked in order. Check the constructed string too,
        # so a bad token copy cannot pass on a scripted result alone.
        def copied(a, b):
            check_bytes(a, spelling.encode('ascii') + b'\0', 'token ' + spelling)

        spelling = f'w{match}' if token is None else token
        for i in range(118 if match < 0 else match + 1):
            expect('strcmp', left, words + i * 16, result=int(i != match),
                   effect=copied if i == 0 else None)

    def number(n, *, labels=0, current=''):
        spelling = str(n)

        def check_number(addr):
            require(addr == read('textptr'), 'numeric input pointer')
            check_bytes(addr, spelling.encode('ascii'), 'numeric source')
            check_bytes(temp, spelling.encode('ascii') + b'\0', 'numeric token')

        scan(-1, current, left=names + labels * 64)
        for j in range(labels):
            expect('strcmp', temp, names + j * 64, result=1)
        expect('atol', None, result=n, effect=check_number)

    def message(key, extra=None, line=17):
        expect('printf', sym['_' + key], line, extra)

    def parse(output=(), *, name='parsecommand', done=0, errors=0, warnings=0):
        result = call(name, full=True, instruction_limit=500000)
        if name == 'parsecommand':
            require(result & 255 == done, 'command return')
        require(read('scriptptr') == script + 4 * len(output), 'script cursor')
        require(get(script, 'I' * len(output)) == tuple(n & 0xffffffff for n in output),
                f'compiled words {output}')
        require(get(script - 4, 'I') == (0xa5a5a5a5,) and get(script + 128, 'I') == (0xa5a5a5a5,),
                'script sentinels')
        require(read('error', 'B') == errors and read('warning', 'B') == warnings,
                'error and warning counts')
        return result

    # Leading whitespace and the newline terminating the label both count.
    start('\n*& Alpha-2\n', count=1, line=65535)
    call('getlabel')
    check_bytes(names + 64, b'Alpha-2\0', 'label start and stride')
    require(read('textptr') == text + 11 and read('line_number', 'H') == 1, 'label delimiter')
    for name in ('keyword', 'getlabel', 'transnum', 'transword'):
        start('\n ')
        result = call(name, full=True)
        peek = name == 'keyword'
        require(read('textptr') == text + (0 if peek else 2), 'end of input ' + name)
        require(read('line_number', 'H') == (17 if peek else 18), 'end line ' + name)
        if peek or name == 'transword':
            require(result == (0 if peek else 0xffffffff), 'empty token return')

    for token, match in (('w0', 0), ('w117', 117), ('outside', -1)):
        start('\n ' + token + ' ')
        scan(match, token)
        require(call('keyword', full=True) == match & 0xffffffff, 'keyword search')
        require(read('textptr') == text and read('line_number', 'H') == 17, 'peek side effects')
        if match >= 0:
            scan(match)
            require(parse((match,), name='transword') == match, 'word index')
            require(read('textptr') == text + 2 + len(token) and read('line_number', 'H') == 18,
                    'consuming token')

    for token, diagnostic, skip in (('{x', 'open_brace', 1), ('}x', 'close_brace', 1),
                                    ('//x', 'line_comment', 2), ('/*x', 'block_open', 2),
                                    ('*/x', 'block_close', 2), ('incfscore', 'keyword', 0)):
        start(token + ' ', line=65535)
        scan(-1, token)
        message(diagnostic + '_error', temp + skip, line=-1)
        require(parse(name='transword', errors=1) == 0xffffffff, 'unknown keyword')
        require(read('textptr') == text + len(token), 'unknown word cursor')

    start('\n Ref ', count=2)
    put(names, '64s64s', b'First', b'Ref')
    put(values, 'ii', 122, -300)
    scan(-1, '', left=names + 128)
    expect('strcmp', temp, names, result=1)
    expect('strcmp', temp, names + 64)
    parse((-300,), name='transnum')
    require(read('textptr') == text + 5 and read('line_number', 'H') == 18, 'resolved label')
    start('Mystery ')
    scan(-1, '', left=names)
    message('parameter_error', temp)
    parse(name='transnum', errors=1)
    require(read('textptr') == text + 7, 'unknown parameter')
    # A reserved current label advances the cursor before the fallback digit test.
    start('2347 ')
    put(names, '64s', b'w2')
    for i in range(118):
        expect('strcmp', names, words + i * 16, result=int(i != 2))
        if i == 2:
            message('reserved_error', names)
    message('parameter_error', temp)
    parse(name='transnum', errors=2)
    require(read('textptr') == text + 8, 'reserved label double advance')

    # Exercise each command arity and verify the branch target stored after
    # parsing a nested instruction. The final assertion guards missing cases.
    visited = set()

    def begin(code, tail='', **options):
        visited.add(code)
        start(f'w{code} ' + tail, **options)
        scan(code)

    simple = (
        ((), (12, 16, 22, 36, 38, 42, 47, 61, 66, 83, 84, 95, 96, 97, 104, 106, 114, 116, 117)),
        ((-37,), (11, 13, 15, 25, 31, 40, 52, 68, 69, 74, 77, 80, 86, 87, 88, 89, 92, 93,
                  100, 101, 102, 103, 105, 110)),
        ((-11, 32), (2, 23, 28, 37, 48, 58, 99)),
        ((1, 2, -3, 4, 5), (50,)),
    )
    for args, codes in simple:
        for code in codes:
            begin(code, ' '.join(map(str, args)))
            for n in args:
                number(n)
            parse((code, *args))

    conditions = (
        ((), (5, 6, 26, 27, 43, 44, 45, 49, 63, 64, 65, 67, 70, 71, 81, 82, 90, 91, 109, 115)),
        ((21,), (3, 8, 9, 21, 33, 34, 35, 41, 46, 53, 56, 59, 62, 72, 73, 78, 85, 94, 111)),
        ((21, -9), (75,)),
    )
    for args, codes in conditions:
        for code in codes:
            begin(code, ' '.join(map(str, (*args, 'w12 '))))
            for n in args:
                number(n)
            scan(12)
            scan(12)
            parse((code, *args, script + 4 * (len(args) + 3), 12))
            require(read('checking_ifelse', 'B') == 1, 'condition pending')

    begin(51, '2 9 w20 note\nw39 note */ w12 w10 w16 ')
    number(2)
    scan(-1, '9')
    number(9)
    scan(20)
    for code in (20, 39, 12):
        scan(code)
        scan(code)
    scan(10)
    scan(16)
    parse((51, 11, script + 16, 12, 10, script + 28, 16), name='passone')
    require(read('checking_ifelse', 'B') == 0 and read('line_number', 'H') == 18, 'if/else')
    begin(10)
    message('else_without_if')
    parse(errors=1)
    begin(29, 'w12 w30 ')
    scan(12)
    scan(30)
    parse((29, 12, 30))
    require(read('brace_depth', 'h') == 0, 'balanced block')
    begin(30)
    message('excess_close')
    parse((30,), done=1, errors=1)
    require(read('brace_depth', 'h') == -1, 'close underflow')

    begin(39, 'missing\nend')
    message('unterminated_comment', names)
    parse(errors=1)
    require(read('line_number', 'H') == 18, 'comment line')
    begin(20, 'ignored\nw12 ')
    parse()
    require(read('textptr') == text + 11, 'comment stops on newline')
    for code, name in ((60, 'running_speed'), (112, 'gc'), (113, None)):
        begin(code, '9 ')
        put(sym['_gc'], 'i', 101)
        put(sym['_running_speed'], 'i', 202)
        number(9)
        parse()
        require((read('gc'), read('running_speed')) ==
                (8 if name == 'gc' else 101, 8 if name == 'running_speed' else 202),
                'one-based setting')
    begin(112, '-2147483648 ')
    number(-2147483648)
    parse()
    require(read('gc') == 0x7fffffff, 'wrapped gravity')
    begin(14, '2 3 w16 ')
    for n in (2, 3):
        scan(-1, str(n))
        number(n)
    scan(16)
    parse((14, 2, 3, 0, 0))

    begin(19, 'New 99 ')
    scan(-1, 'New', left=names)
    number(99, current='New')
    parse()
    require(read('labelcnt') == 1 and get(values, 'I') == (99,), 'new definition')
    begin(19, 'Old 99 ', count=1)
    put(names, '64s', b'Old')
    put(values, 'I', 72)
    scan(-1, 'Old', left=names + 64)
    expect('strcmp', names + 64, names)
    message('duplicate_define', names + 64)
    number(99, labels=1, current='Old')
    parse(warnings=1)
    require(read('labelcnt') == 1 and get(values, 'I') == (72,), 'first definition wins')

    begin(17, 'State ')
    parse()
    require(read('parsing_state', 'B') == 1 and read('labelcnt') == 1 and
            get(values, 'I') == (script,), 'state definition')
    begin(17, 'State ', count=1)
    put(sym['_parsing_state'], 'B', 1)
    put(names, '64s', b'State')
    put(values, 'I', script + 40)
    scan(-1, 'State', left=names + 64)
    expect('strcmp', names, names + 64)
    parse((17, script + 40))
    begin(17, 'Empty ')
    put(sym['_parsing_state'], 'B', 1)
    scan(-1, 'Empty', left=names)
    message('state_unknown', names)
    parse((17, 0xa5a5a5a5), errors=1)
    for code, prefix in ((17, 'state'), (19, 'define'), (7, 'action'), (24, 'ai'), (32, 'move')):
        begin(code, 'w12 ')
        if code == 17:
            put(sym['_parsing_state'], 'B', 1)
        scan(12, left=names)
        message(prefix + '_reserved', names)
        parse((code,) if code in (17, 19) else (), errors=1)
    begin(18)
    put(sym['_brace_depth'], 'h', -1)
    message('ends_unknown')
    message('ends_close')
    parse((18,), errors=2)
    begin(4)
    put(sym['_brace_depth'], 'h', 1)
    message('enda_unknown')
    message('enda_open')
    parse((4,), errors=2)

    for code, width in ((7, 5), (24, 3), (32, 2)):
        begin(code, 'Fresh 7 w12 ')
        scan(-1, 'Fresh', left=names)
        scan(-1, '7')
        number(7, labels=1)
        scan(12)
        parse((7,) + (0,) * (width - 1))
        require(get(values, 'I') == (script,) and read('labelcnt') == 1, 'definition offset')
        begin(code, '29 2 5 w12 ')
        put(sym['_parsing_actor'], 'I', script)
        number(29)
        if code == 32:
            for n in (2, 5):
                scan(-1, str(n))
                number(n)
            scan(12)
            parse((32, 29, 7))
        else:
            parse((code, 29))

    begin(24, 'A 3 4 10 7 w12 ')
    scan(-1, 'A', left=names)
    for n in (3, 4, 10, 7):
        scan(-1, str(n))
        if n == 10:
            scan(-1, '10')
        number(n, labels=1)
    scan(12)
    parse((3, 4, 15))
    for code in (1, 98):
        begin(code, ('4 ' if code == 98 else '') + '8 7 9 3 2 5 w12 ')
        put(sym['_actortype'] + 8, 'B', 13)
        put(sym['_checking_ifelse'], 'B', 9)
        if code == 98:
            number(4)
        number(8)
        for n in (7, 9, 3, 2, 5):
            scan(-1, str(n))
            number(n)
        scan(12)
        parse((7, 9, 3, 7))
        require(get(sym['_actorscrptr'] + 32, 'I') == (script,) and
                get(sym['_actortype'] + 8, 'B') == (4 if code == 98 else 13,) and
                read('checking_ifelse', 'B') == 0, 'actor registration')

        begin(code, ('4 ' if code == 98 else '') + '8 w16 ')
        put(sym['_parsing_state'], 'B', 1)
        put(sym['_parsing_actor'], 'I', script + 40)
        prefix = 'actor' if code == 1 else 'user'
        message(prefix + '_in_state')
        message(prefix + '_in_actor')
        if code == 98:
            number(4)
        number(8)
        scan(16)
        # The early break clears one word and skips the three unused slots.
        parse((0, 0xa5a5a5a5, 0xa5a5a5a5, 0xa5a5a5a5), errors=2)

    # File operations are test doubles. The include body lives in memory.
    put(sym['_loadfromgrouponly'], 'B', 1)
    for ok in (False, True):
        begin(55, 'test.inc ')
        put(sym['_last_used_text'], 'I', include - 100)
        put(sym['_last_used_size'], 'I', 100)
        put(sym['_total_lines'], 'H', 71)
        put(sym['_checking_ifelse'], 'B', 4)
        expect('kopen4load', temp, 1, result=5 if ok else 0,
               effect=lambda *_: check_bytes(temp, b'test.inc\0', 'include name'))
        if ok:
            body = b'w12\nw16 '
            expect('kfilelength', 5, result=len(body))
            expect('printf', sym['_include_notice'], temp, None)
            expect('kread', 5, include, len(body), result=len(body), effect=lambda *_: store(include, body))
            expect('kclose', 5)
            scan(12)
            scan(16)
        else:
            message('include_missing', names)
        parse((12, 16) if ok else (), errors=int(not ok))
        require(read('textptr') == text + 12 and read('line_number', 'H') == 17 and
                read('total_lines', 'H') == (73 if ok else 71) and read('checking_ifelse', 'B') == 4,
                'include restores outer parser')

    # Names only. No resources are opened and no media is played.
    for volume in (0, 2):
        begin(54, f'{volume} a.zz q.x w12 ')
        number(volume)
        scan(-1, 'a.zz')
        scan(-1, 'q.x')
        scan(12)
        parse()
        base = sym['_music_fn'] + 143 if volume else sym['_env_music_fn']
        check_bytes(base, b'a.zz\0', 'filename one')
        check_bytes(base + 13, b'q.x\0', 'filename two')

    begin(76, 'build\n')
    parse()
    check_bytes(sym['_betaname'], b' build\0', 'beta name')
    for code, key in ((107, 'volume'), (108, 'skill')):
        for over in (False, True):
            name = ('x' * 34 if over else 'Name') + '\r'
            begin(code, '2 ' + name + '\n')
            number(2)
            for c in name[:32]:
                expect('toupper', ord(c), result=ord(c.upper()))
            if over:
                message(key + '_length')
            parse(errors=int(over))
            check_bytes(sym['_' + key + '_names'] + 66, name[:31].upper().rstrip('\r').encode() + b'\0',
                        key + ' name')

    begin(0, '1 2 foo.map 01:02 02:13 go\r\n')
    number(1)
    number(2)
    file = sym['_level_file_names'] + 13 * 128
    level = sym['_level_names'] + 13 * 33
    store(file, b'?' * 12)
    store(level, b'?' * 12)
    for c in 'go\r':
        expect('toupper', ord(c), result=ord(c.upper()))
    parse()
    check_bytes(file, b'foo.map?', 'unterminated filename')
    check_bytes(level, b'GO\0???\0?', 'filename terminator in level name')
    require(get(sym['_partime'] + 52, 'I') == (62 * 26,) and
            get(sym['_designertime'] + 52, 'I') == (133 * 26,), 'level times')

    begin(79, '192 x\r\n')
    number(192)
    message('quote_count', 192)
    parse(errors=1)
    check_bytes(sym['_fta_quotes'] + 192 * 64, b'x\r\0', 'quote count diagnostic still writes')
    for length in (63, 64):
        begin(79, '7 ' + 'a' * length + '\n')
        number(7)
        quote = sym['_fta_quotes'] + 7 * 64
        store(quote, b'?' * 66)
        if length == 64:
            message('quote_length')
        parse(errors=int(length == 64))
        check_bytes(quote, b'a' * length + b'\0?', 'quote terminator')

    for length in (12, 13):
        begin(57, '3 ' + 'z' * length + ' -2 5 260 7 9 ')
        number(3)
        filename = sym['_sounds'] + 42
        if length == 13:
            expect('puts', filename)
            message('sound_length')
        for n in (-2, 5, 260, 7, 9):
            number(n)
        parse(errors=int(length == 13))
        check_bytes(filename, b'z' * length + b'\0', 'sound name')
        for key, fmt, stride, value in (('ps', 'h', 2, -2), ('pe', 'h', 2, 5), ('pr', 'B', 1, 4),
                                        ('m', 'B', 1, 7), ('vo', 'h', 2, 9)):
            require(get(sym['_sound' + key] + 3 * stride, fmt) == (value,), 'sound field ' + key)

    require(visited == set(range(118)), 'unexercised command case')
    start('badword ')
    scan(-1, 'badword')
    message('keyword_error', temp)
    parse(errors=1)
    require(read('textptr') == text + 7, 'command dispatch on failed lookup')
    for source in ('', 'x'):
        start(source)
        parse(done=1)
    for errors, warnings in ((12, 0), (12, 1), (13, 0)):
        start('w12 ')
        put(sym['_error'], 'B', errors)
        put(sym['_warning'], 'B', warnings)
        if errors <= 12:
            scan(12)
        if errors + warnings > 12:
            expect('puts', sym['_too_many_errors'])
        parse((12,) if errors <= 12 else (), name='passone', errors=errors, warnings=warnings)
    return len(calls)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dependencies', type=Path, help='directory containing Unicorn')
    parser.add_argument('--build', type=Path, default=Path('work/restoration-build'))
    args = parser.parse_args()
    if args.dependencies:
        sys.path.insert(0, str(args.dependencies.resolve()))
    versions = json.loads((INPUTS / 'versions.json').read_bytes())
    layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
    for target, info in versions.items():
        rows = [r for r in registrations() if target in r['targets'] and
                r['name'] in ('gamedef', 'tokens', 'parser')]
        require(len(rows) == 3, 'Missing or ambiguous parser inputs')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'token and command calls passed')


if __name__ == '__main__':
    main()
