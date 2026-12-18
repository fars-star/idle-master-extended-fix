# Check the actual IL of the two small constructors with deterministic library doubles.
from pathlib import Path
from reproduce import get_clr,build
def exercise(buf,fail):
    start,n=get_clr(buf)
    il=buf[start:start+n]
    stack=[]
    seen=[]
    i=0
    def arg(k):
        nonlocal i
        i+=k
        return int.from_bytes(il[i-k:i],'little')
    while i<n:
        op=arg(1)
        if op==0: continue
        if op==2: stack.append('this')
        elif op==20: stack.append(None)
        elif op==125:
            assert arg(4)==0x04000001 and stack.pop() is None and stack.pop()=='this'
        elif op==123:
            assert arg(4)==0x04000002 and stack.pop()=='this'
            stack.append('picturebox')
        elif op==114:
            stack.append({0x70000001:'start/',0x7000005d:'/image'}[arg(4)])
        elif op==15:
            assert arg(1)==1
            stack.append('id-ref')
        elif op in [40,111]:
            fn=arg(4)
            if fn in (0x0a000001,0x06000005):
                assert stack.pop()=='this'
                seen.append('form' if fn==0x0a000001 else 'controls')
            elif fn==0x0a000002:
                assert stack.pop()=='id-ref'
                stack.append('1')
            elif fn==0x0a000003:
                stack[-3:]=[''.join(stack[-3:])]
            elif fn==0x0a000004:
                assert stack.pop()=='start/1/image' and stack.pop()=='picturebox'
                seen.append('download')
                if fail: raise ConnectionError(fail)
            else: raise ValueError(fn)
        elif op==42:
            assert not stack and i==n
            return seen
        else: raise ValueError(op)
    raise ValueError('missing ret')
original=Path('steam-idle.exe').read_bytes()
fixed=Path('dist/steam-idle.exe').read_bytes()
assert build(original)==fixed
assert exercise(original,None)==['form','controls','download']
for err in [None,'404','timeout','bad jpg']:
    if err:
        try: exercise(original,err)
        except ConnectionError: pass
        else: raise AssertionError('original should fail')
    assert exercise(fixed,err)==['form','controls']
    print('simulated banner:',err or 'available','=> fixed skips request, empty stack at return')
assert original[0x290:]==fixed[0x290:] and original[:0x26f]==fixed[:0x26f]
assert len(fixed)==497664
assert sum(a!=b for a,b in zip(original,fixed))==21
print('21 changed bytes in one statement, main method / embedded resources identical')
