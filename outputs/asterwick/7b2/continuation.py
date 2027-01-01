"""Small CPU teaching example of lossless continuation storage, independent of any GPU library.
The measured code uses private device buffers. This example models the byte comparisons only.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Parent:
    owner: str
    bundle: str
    prefix: tuple
    rows: bytes

@dataclass(frozen=True)
class Extra:
    parent: Parent
    tokens: tuple
    changes: tuple
    tail: bytes
    recurrent: bytes

    def restore(self, live_parent, owner, bundle, tokens):
        # Never try another owner or replacement document, even if it looks similar.
        if live_parent is not self.parent or owner!=live_parent.owner or bundle!=live_parent.bundle:
            return None
        if tokens[:len(self.tokens)]!=self.tokens:
            return None
        original=bytearray(live_parent.rows)
        for start,piece in self.changes:
            if start<0 or start+len(piece)>len(original):
                return None
            original[start:start+len(piece)]=piece
        return bytes(original)+self.tail,self.recurrent

def capture(parent, owner, bundle, tokens, rows, recurrent, free_bytes, stripe=16384):
    if owner!=parent.owner or bundle!=parent.bundle or stripe<1:
        return None
    k=len(parent.prefix)
    if k<1 or tokens[:k]!=parent.prefix or len(tokens)<=k or not recurrent:
        return None
    width,rem=divmod(len(parent.rows),k)
    if not width or rem or len(rows)!=width*len(tokens):
        return None
    tail=rows[len(parent.rows):]
    available=free_bytes-len(tail)-len(recurrent)-4*(len(tokens)-k)
    if available<0:
        return None
    changes=[]
    for i in range(0,len(parent.rows),stripe):
        end=min(i+stripe,len(parent.rows))
        part=rows[i:end]
        if part!=parent.rows[i:end]:
            available-=len(part)+40 # descriptor cost for this illustration
            if available<0:
                return None
            changes.append((i,part))
    return Extra(parent,tokens,tuple(changes),tail,recurrent)

def self_test():
    import random
    rng=random.Random(73)
    count=0
    for size in (1,2,16383,16384,16385,65539):
        root=Parent('desk','fixture',tuple(range(size)),rng.randbytes(size*2))
        tokens=root.prefix+(84,19)
        for position in [0,1,len(root.rows)//2,len(root.rows)-1]:
            child=bytearray(root.rows)
            child[position]^=1
            child=bytes(child)+b'tail'
            cap=len(child)+4096
            ext=capture(root,'desk','fixture',tokens,child,b'new',cap)
            assert ext and ext.restore(root,'desk','fixture',tokens+(37,))==(child,b'new')
            assert ext.restore(root,'desk','fixture',tokens[:-1]+(15,)) is None
            assert ext.restore(root,'other','fixture',tokens) is None
            assert ext.restore(root,'desk','stale',tokens) is None
            assert ext.restore(Parent(root.owner,root.bundle,root.prefix,root.rows),'desk','fixture',tokens) is None
            assert root.rows[position]!=child[position]
            assert capture(root,'desk','fixture',tokens,child,b'new',1) is None
            assert capture(root,'desk','fixture',tokens,child[:-1],b'new',cap) is None
            count+=1
    return count
if __name__=='__main__':print(self_test(),'byte cases passed.')
