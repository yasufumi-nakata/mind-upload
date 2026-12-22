"""Read integer tables in the five pinned FlyWire proofreading archives.

Decode only the literal containers, counters and 64-bit numbers used there.
Names in the stream are inert strings. No unpickling, imports or function
calls from the archives. This is deliberately NOT a general dill reader.
"""
import pickletools


def scalar_or_container(symbol, args):
    if symbol == 'collections defaultdict' and args in (('list',), ('dict',)):
        return {}
    if symbol == 'dill._dill _load_type' and args in (('list',), ('dict',)):
        return args[0]
    if symbol == 'dill._dill _import_module' and args == ('numpy.core._multiarray_umath',):
        return 'number_module'
    if symbol == 'dill._dill _get_attr' and args == ('number_module', 'scalar'):
        return 'number'
    if symbol == 'numpy dtype' and args in (('i8', False, True), ('u8', False, True)):
        return args[0]
    if symbol == 'number' and len(args) == 2:
        code, raw = args
        if code in ('u8', 'i8') and isinstance(raw, bytes) and len(raw) == 8:
            return int.from_bytes(raw, 'little', signed=code == 'i8')
    raise ValueError('Unexpected record in FlyWire table')


def counts(path):
    stack, saved, markers = [], {}, []
    for op, arg, pos in pickletools.genops(path.read_bytes()):
        tag = op.name
        if tag == 'PROTO' and arg == 3:
            continue
        if tag == 'MARK':
            markers.append(len(stack))
        elif tag in ('BININT1', 'BININT', 'GLOBAL', 'BINUNICODE', 'SHORT_BINBYTES'):
            stack.append(arg)
        elif tag in ('NEWFALSE', 'NEWTRUE', 'NONE'):
            stack.append({'NEWFALSE': False, 'NEWTRUE': True, 'NONE': None}[tag])
        elif tag in ('EMPTY_DICT', 'EMPTY_LIST'):
            stack.append({} if tag == 'EMPTY_DICT' else [])
        elif tag in ('BINPUT', 'LONG_BINPUT'):
            saved[arg] = stack[-1]
        elif tag in ('BINGET', 'LONG_BINGET'):
            stack.append(saved[arg])
        elif tag in ('TUPLE', 'APPENDS', 'SETITEMS'):
            mark = markers.pop()
            items = stack[mark:]
            del stack[mark:]
            if tag == 'TUPLE':
                stack.append(tuple(items))
            elif tag == 'APPENDS':
                stack[-1].extend(items)
            else:
                stack[-1].update(zip(items[::2], items[1::2], strict=True))
        elif tag in ('TUPLE1', 'TUPLE2', 'TUPLE3'):
            size = int(tag[-1])
            stack[-size:] = [tuple(stack[-size:])]
        elif tag == 'REDUCE':
            args = stack.pop()
            stack[-1] = scalar_or_container(stack[-1], args)
        elif tag == 'BUILD':
            if stack.pop() != (3, '<', None, None, None, -1, -1, 0) or stack[-1] not in ('u8', 'i8'):
                raise ValueError('Expected a little-endian 64-bit integer')
        elif tag == 'SETITEM':
            value, key = stack.pop(), stack.pop()
            stack[-1][key] = value
        elif tag == 'APPEND':
            value = stack.pop()
            stack[-1].append(value)
        elif tag == 'STOP' and not markers and len(stack) == 1 and isinstance(stack[0], dict):
            return stack[0]
        else:
            raise ValueError(f'Unexpected {tag} at offset {pos}')
    raise ValueError('Incomplete table')
