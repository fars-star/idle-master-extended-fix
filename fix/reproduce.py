"""Reproduce the narrow cover-loading fix for the exact IME 1.10.0 helper.
Source input: unmodified helper from Source/IdleMasterExtended/Resources.
This build-only script never runs EXEs and never overwrites the input file.
"""
from pathlib import Path
import struct
import hashlib
import sys

def need(ok):
    if not ok:
        raise ValueError('Unexpected helper or metadata. No file written.')

def ui(b, n, size=4):
    return int.from_bytes(b[n:n+size], 'little')

def get_clr(b):
    h = ui(b, 60)
    need(b[h:h+4] == b'PE\x00\x00' and ui(b,h+4,2) == 0x14c)
    opt = h+24
    need(ui(b,opt,2)==267 and ui(b,opt+68,2)==2)
    need(ui(b,opt+96+4*8,8)==0) # no Authenticode signature
    sections=opt+ui(b,h+20,2)
    def offset(rva):
        for i in range(ui(b,h+6,2)):
            s=sections+40*i
            pos=rva-ui(b,s+12)
            if 0<=pos<ui(b,s+16):
                return ui(b,s+20)+pos
        raise ValueError('No matching section')
    clr=offset(ui(b,opt+96+14*8))
    need(ui(b,clr+16)==3 and ui(b,clr+32,8)==0)
    md=offset(ui(b,clr+8))
    need(b[md:md+4]==b'BSJB')
    p=md+16+ui(b,md+12)
    total=ui(b,p+2,2)
    p+=4
    streams={}
    for _ in range(total):
        end=b.index(0,p+8)
        name=b[p+8:end].decode()
        streams[name]=md+ui(b,p)
        p=(end+4)&~3
    t=streams['#~']
    need(b[t+6]==0)
    flags=ui(b,t+8,8)
    rows=[0]*64
    p=t+24
    for i in range(64):
        if flags&(1<<i):
            rows[i]=ui(b,p)
            p+=4
    need(rows[3]==rows[5]==rows[7]==0 and max(rows)<2048)
    # ECMA-335 II, tables through MemberRef, small heap indices.
    sizes=(10,6,14,2,6,2,14,2,6,4,6)
    def row(table,index):
        need(1<=index<=rows[table])
        return p+sum(s*r for s,r in zip(sizes[:table],rows))+(index-1)*sizes[table]
    def string(where):
        start=streams['#Strings']+ui(b,where,2)
        return b[start:b.index(0,start)].decode()
    def typename(tag,index):
        if tag==1:
            return string(row(1,index)+2)
        if tag==0:
            return string(row(2,index)+4)
        return ''
    def ref(i):
        j=row(10,i)
        parent=ui(b,j,2)
        return typename(parent&7,parent>>3)+'.'+string(j+2)
    def method(i):
        pos=row(6,i)
        return string(pos+8),offset(ui(b,pos))
    need(string(row(2,2)+4)=='frmMain')
    need(method(2)[0]=='.ctor' and method(5)[0]=='InitializeComponent' and method(6)[0]=='Main')
    need(ref(1)=='Form..ctor' and ref(2)=='Int64.ToString' and ref(3)=='String.Concat' and ref(4)=='PictureBox.Load')
    need(string(row(4,2)+2)=='picApp')
    need(ref(36)=='SteamAPI.Init' and ref(39)=='Application.Run')
    i=method(2)[1]
    need(b[i]&3==2)
    size=b[i]>>2
    code=i+1
    return code,size

def build(b):
    need(hashlib.sha256(b).hexdigest()=='026036ed63d90e292f90aa0fc7c51e985956776727fa736855ec8a7ea37d4d5f')
    first,n=get_clr(b)
    prefix=bytes.fromhex('02 14 7d01000004 02 280100000a 00 00 02 2805000006 00')
    # One C# statement, including picApp, URL prefix, app id, URL suffix, Concat and Load.
    statement=bytes.fromhex('02 7b02000004 7201000070 0f01 280200000a 725d000070 280300000a 6f0400000a')
    tail=bytes.fromhex('00 00 2a')
    need(b[first:first+n]==prefix+statement+tail)
    cut=first+len(prefix)
    built=b[:cut]+bytes(len(statement))+b[cut+len(statement):]
    need(len(built)==len(b) and get_clr(built)==(first,n))
    need(built[first:first+n]==prefix+bytes(len(statement))+tail)
    need(built[:cut]==b[:cut] and built[cut+len(statement):]==b[cut+len(statement):])
    return built

if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit('Specify original helper and a new output file')
    out=build(Path(sys.argv[1]).read_bytes())
    with Path(sys.argv[2]).open('xb') as f:
        f.write(out)
    print(hashlib.sha256(out).hexdigest())
