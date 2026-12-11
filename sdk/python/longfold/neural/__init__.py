"""Experimental character-constrained Transformer; optional TensorFlow runtime.
Architecture inspired by Nguyen Thai Duong (2022), MIT, see LICENSE-DUONG.txt.
No upstream weights or pickle files are bundled.
"""
import hashlib
import json
import math
import unicodedata
from pathlib import Path
from .. import fold, _GROUPS
from ..restore import LongRestorer, _tokens

GROUPS={g[0]:g for g in _GROUPS}
# ASCII printable/control characters plus unknown; IDs 0=padding, 1=unknown.
def token_id(c):
    return ord(c)+2 if ord(c)<128 else 1

def allowed_positions(text):
    positions=set()
    offset=0
    for p in _tokens(text):
        raw=p["raw"]
        if p["kind"]=="word" and not p["accented"] and not p["english"]:
            positions.update(offset+i for i,c in enumerate(raw) if c in GROUPS)
        offset+=len(raw)
    if offset!=len(text):raise ValueError("Tokenizer did not cover text")
    return positions

def labels_for(x,y):
    if y!=unicodedata.normalize("NFC",y) or fold(y)!=x or len(x)!=len(y):
        raise ValueError("Expected aligned NFC target and LONG-FOLD input")
    allowed=allowed_positions(x)
    labels=[];weights=[]
    for i,(a,b) in enumerate(zip(x,y)):
        g=GROUPS.get(a)
        if i in allowed and g and b in g:
            labels.append(g.index(b));weights.append(1.0)
        else:
            labels.append(0);weights.append(0.0)
    return labels,weights

def select_variant(base,scores,min_margin):
    g=GROUPS.get(base)
    if not g:return None
    values=[float(v) for v in scores[:len(g)]]
    if len(values)!=len(g) or not all(math.isfinite(v) for v in values):return None
    order=sorted(range(len(g)),key=lambda i:(-values[i],i))
    if values[order[0]]-values[order[1]]<min_margin:return None
    return g[order[0]]

def build_model(window=128,dim=64,heads=4,ff=128,depth=2):
    # Standard Keras layers only; inspired by upstream attention/residual/FFN encoder.
    import tensorflow as tf
    if not (window>=16 and dim>0 and heads>0 and dim%heads==0 and ff>0 and depth>0):
        raise ValueError("Invalid model dimensions")
    L=tf.keras.layers
    tokens=L.Input((window,),dtype="int32",name="tokens")
    positions=L.Input((window,),dtype="int32",name="positions")
    mask=L.Input((1,window),dtype="bool",name="mask")
    x=L.Add()([L.Embedding(130,dim)(tokens),L.Embedding(window,dim)(positions)])
    for _ in range(depth):
        a=L.MultiHeadAttention(num_heads=heads,key_dim=dim//heads)(x,x,attention_mask=mask)
        x=L.LayerNormalization()(L.Add()([x,a]))
        a=L.Dense(dim)(L.Dense(ff,activation="relu")(x))
        x=L.LayerNormalization()(L.Add()([x,a]))
    return tf.keras.Model([tokens,positions,mask],L.Dense(18,name="variant_logits")(x))

def windows(text,window):
    """Overlapping windows; use center region once at inference."""
    stride=max(1,window//2)
    for start in range(0,len(text),stride):
        left=max(0,start-window//4)
        end=min(len(text),left+window)
        yield left,text[left:end],start,min(len(text),start+stride)

def model_inputs(chunk,window):
    n=len(chunk)
    return [token_id(c) for c in chunk]+[0]*(window-n),list(range(window)),[[True]*n+[False]*(window-n)]

def sha256(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()

class NeuralRestorer:
    """Optional hybrid decoder. Baseline remains default for uncertain positions."""
    def __init__(self,model,window=128,min_margin=1.0,baseline=None):
        if window<16 or not math.isfinite(min_margin) or min_margin<0:raise ValueError("Invalid configuration")
        self.model=model;self.window=window;self.min_margin=min_margin
        self.baseline=baseline or LongRestorer()

    @classmethod
    def from_model(cls,path,*,sha256_expected,window=128,min_margin=1.0):
        import tensorflow as tf
        if Path(path).suffix!=".keras" or sha256(path)!=sha256_expected:raise ValueError("Model checksum or format mismatch")
        # Only trusted local Keras archives; safe_mode is not a sandbox.
        model=tf.keras.models.load_model(path,compile=False,safe_mode=True)
        if [tuple(x.shape[1:]) for x in model.inputs]!=[(window,),(window,),(1,window)] or tuple(model.output_shape[1:])!=(window,18):
            raise ValueError("Unexpected model signature")
        return cls(model,window,min_margin)

    def restore(self,text,*,cautious=False):
        base=self.baseline.restore(text,cautious=cautious)
        raw=base["restored"]
        if not text or text!=unicodedata.normalize("NFC",text) or len(text)!=len(raw) or fold(raw)!=fold(text):
            return base
        positions=allowed_positions(text)
        if not positions:return base
        out=list(raw);changed=0
        for left,chunk,start,end in windows(text,self.window):
            if not any(i in positions for i in range(start,end)):continue
            t,p,m=model_inputs(chunk,self.window)
            scores=self._predict(t,p,m)
            for i in range(start,end):
                if i not in positions:continue
                v=select_variant(text[i],scores[i-left],self.min_margin*(2 if cautious else 1))
                if v is not None:
                    changed+=v!=out[i];out[i]=v
        result="".join(out)
        if fold(result)!=fold(text) or any(result[i]!=text[i] for i in range(len(text)) if i not in positions):
            return dict(base,neural_rejected=True)
        return dict(base,restored=result,backend="hybrid-transformer",neural_changes=changed,neural_margin=self.min_margin)

    def _predict(self,t,p,m):
        import numpy as np
        return self.model([np.asarray([t],dtype=np.int32),np.asarray([p],dtype=np.int32),np.asarray([m],dtype=bool)],training=False).numpy()[0]
