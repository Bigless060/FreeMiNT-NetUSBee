"""Flatten historical modules for vasm -Ftos; preserve module-private symbols."""
from pathlib import Path
import re
HERE=Path(__file__).resolve().parent

def flatten(src):
    def expand(p):
        out=[]
        for line in p.read_text().splitlines():
            m=re.match(r'\s*INCLUDE\s+(\S+)',line,re.I)
            out.append(expand(p.parent/m[1].replace('\\','/')) if m else line)
        return '\n'.join(out)+'\n'
    result=[]
    for num,name in enumerate(['ENEMNET.S','NEMNET.S','NE.S','UTI.S']):
        text=expand(src/name)
        # vasm 1.9d OFFSET 0 does not reset an existing offset section in
        # direct TOS output. Use the explicit RS counter for ABI structures.
        converted=[]; in_offset=False
        for line in text.splitlines():
            if re.match(r'\s*OFFSET\s+0\s*$',line,re.I):
                in_offset=True;line='\t\tRSRESET'
            elif re.match(r'\s*SECTION\b',line,re.I):in_offset=False
            elif in_offset:
                line=re.sub(r'\bDS\.', 'RS.',line,flags=re.I)
                line=re.sub(r'(\bEQU\s+)\*', r'\1__RS',line,flags=re.I)
            converted.append(line)
        text='\n'.join(converted)+'\n'
        extern=set(re.findall(r'^\s*(?:XDEF|XREF)\s+(\w+)',text,re.I|re.M))
        private=set(re.findall(r'^(\w+)\s',text,re.M))-extern
        # Replace identifier tokens only outside quoted strings and comments.
        pattern=re.compile(r"('[^']*'|\"[^\"]*\"|;[^\n]*|\b[A-Za-z_][A-Za-z_0-9]*\b)")
        def replace(m):
            s=m[0]
            if s.startswith(("'", '"')):
                for symbol in private:
                    s=s.replace('\\<'+symbol+'>', '\\<M'+str(num)+'_'+symbol+'>')
            return f'M{num}_{s}' if s in private else s
        lines=[]
        for line in text.splitlines():
            if line.startswith('*') or re.match(r'\s*(XDEF|XREF|END)\b',line,re.I):continue
            lines.append(pattern.sub(replace,line).replace('\\w', '.w'))
        result.append('\n'.join(lines))
    import json
    checks=json.loads((HERE/'abi.json').read_text())
    for symbol,value in checks.items():
        result.append(f'\tIFNE {symbol}-{value}\n\tFAIL ABI mismatch: {symbol}\n\tENDC')
    return '\n'.join(result)+'\n'
if __name__=='__main__':
    import sys
    Path(sys.argv[2]).write_text(flatten(Path(sys.argv[1])))
