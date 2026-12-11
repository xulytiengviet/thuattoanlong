"""Apache-2.0. Python port of the pinned Underthesea statistical decoder.
Copyright 2017 UndertheseaNLP; adaptation Long Ngo, 2026.
See model SOURCES.md and license notices. No network or pickle.
"""
import gzip, hashlib, json, math, re, time, unicodedata
from functools import lru_cache
from importlib.resources import files
from . import fold

MODEL_SHA256="c00688e86f93c9db54db55e209c51f5318543f0692d4e46b73ec9a0e5898eecc"
ANCHORS=set("search format test testing hello please thanks thank download upload browser javascript python rust github google windows linux server client function return const import export default async await console document query database software hardware keyboard clipboard unicode ascii email file folder button click update delete insert select source code build debug error warning success api http https json html css react typescript transformer model token network web worker".split())
ENGLISH=ANCHORS|set("a an the and or for to from with without in on at by of is are was were be been can could will would should do does did not no yes you your we our i my it its this that these those as if then else new old all some any more less than very good bad how what when where why use using open close save copy paste reset run stop start find text data page window system program computer".split())
# Protect compound identifiers, URLs, email, numbers and existing non-ASCII tokens.
CHUNKS=re.compile(r"https?://[^\s<>]+|www\.[^\s<>]+|[\w.%+\-]+@[\w.\-]+\.[^\W\d_]{2,}|[\w\u0300-\u036f]+(?:[.,:/@+\-][\w\u0300-\u036f]+)*|\s+|[^\s]",re.UNICODE)
def _strip(s):
    return "".join(c for c in unicodedata.normalize("NFD",s) if not unicodedata.category(c).startswith("M")).replace("đ","d").replace("Đ","D")

def _tokens(text):
    parts=[]
    for m in CHUNKS.finditer(text):
        raw=m.group();low=unicodedata.normalize("NFC",raw).lower()
        kind="word" if all(unicodedata.category(c)[0] in "LM" for c in raw) else "number" if re.fullmatch(r"\d+(?:[.,:]\d+)*",raw) else "gap" if re.fullmatch(r"[ \t]+",raw) else "protected"
        parts.append(dict(raw=raw,low=low,kind=kind,accented=_strip(low)!=low or not raw.isascii(),english=False))
    i=0
    while i<len(parts):
        if parts[i]["kind"]!="word" or parts[i]["low"] not in ENGLISH:
            i+=1;continue
        run=[i];j=i
        while j+2<len(parts) and parts[j+1]["kind"]=="gap" and parts[j+2]["kind"]=="word" and parts[j+2]["low"] in ENGLISH:
            j+=2;run.append(j)
        mixed=(i>=2 and parts[i-1]["kind"]=="gap" and parts[i-2]["kind"]=="word") or (j+2<len(parts) and parts[j+1]["kind"]=="gap" and parts[j+2]["kind"]=="word")
        if any(parts[k]["low"] in ANCHORS for k in run):
            for k in run:
                if not mixed or parts[k]["low"] in ANCHORS:parts[k]["english"]=True
        i=j+1
    return parts

class _Engine:
    def __init__(self,m):
        if m["format"]!=1 or len(m["words"])!=len(m["counts"]):raise ValueError("Invalid model")
        self.words=m["words"];self.counts=m["counts"];self.total=sum(self.counts)+len(self.words)
        self.ids={w:i for i,w in enumerate(self.words)};self.variants={}
        for i,w in enumerate(self.words):self.variants.setdefault(_strip(w),[]).append(i)
        self.bigram={(a,b):n for a,b,n in m["bigrams"]}
    def prob(self,i):return (self.counts[i]+1)/self.total if i>=0 else 1/self.total
    def transition(self,a,b):
        n=self.bigram.get((a,b),0) if a>=0 and b>=0 else 0
        return math.log(.8*n/(self.counts[a] or 1) + .2*self.prob(b)) if a>=0 else math.log(.2*self.prob(b))
    def candidates(self,p):
        if p["kind"]=="number":return [self.ids.get("<num>",-1)]
        if p["accented"]:return [self.ids.get(p["low"],-1)]
        return self.variants.get(p["low"],[-1])
    def decode(self,options):
        scores=[math.log(self.prob(c)) for c in options[0]];forward=[scores];back=[]
        for i in range(1,len(options)):
            layer=[];parents=[]
            for cur in options[i]:
                values=[scores[j]+self.transition(prev,cur) for j,prev in enumerate(options[i-1])]
                k=max(range(len(values)),key=values.__getitem__);layer.append(values[k]);parents.append(k)
            scores=layer;forward.append(layer);back.append(parents)
        k=max(range(len(scores)),key=scores.__getitem__);path=[options[-1][k]]
        for i in range(len(options)-2,-1,-1):
            k=back[i][k];path.append(options[i][k])
        path.reverse();suffix=[0]*len(options[-1]);margins=[0]*len(path)
        for i in range(len(path)-1,-1,-1):
            chosen=options[i].index(path[i])
            alt=max((forward[i][j]+suffix[j] for j in range(len(suffix)) if j!=chosen),default=-math.inf)
            margins[i]=forward[i][chosen]+suffix[chosen]-alt
            if i>0:suffix=[max(self.transition(prev,c)+suffix[j] for j,c in enumerate(options[i])) for prev in options[i-1]]
        return path,margins
    def restore(self,text,cautious):
        start=time.perf_counter();parts=_tokens(text);chain=[];levels=dict(high=0,medium=0,low=0);review=[];unknown=[];ambiguous=[]
        def flush():
            if not chain:return
            path,margins=self.decode([self.candidates(p) for p in chain])
            for p,k,margin in zip(chain,path,margins):
                if p["kind"]!="word" or p["accented"] or k<0:continue
                level="low" if margin<math.log(2) else "medium" if margin<math.log(8) else "high";levels[level]+=1
                if level=="low":review.append(p["raw"])
                if not cautious or level!="low":
                    p["out"]="".join(c.upper() if i<len(p["raw"]) and p["raw"][i].isupper() else c for i,c in enumerate(self.words[k]))
            chain.clear()
        for p in parts:
            if p["kind"]=="gap":continue
            if p["kind"] not in ("word","number") or p["english"]:flush();continue
            opts=self.candidates(p)
            if p["kind"]=="word" and opts[0]==-1 and not p["accented"]:
                unknown.append(p["raw"]);review.append(p["raw"]);levels["low"]+=1;flush();continue
            if len(opts)>1:ambiguous.append(p["raw"])
            chain.append(p)
        flush()
        result="".join(p.get("out",p["raw"]) for p in parts)
        if fold(result)!=fold(text):return dict(restored=text,backend="local-ngram",rejected=True,review=["Base invariant failed"])
        return dict(restored=result,backend="local-ngram",levels=levels,review=list(dict.fromkeys(review)),unknown=list(dict.fromkeys(unknown)),ambiguous=list(dict.fromkeys(ambiguous)),elapsedMs=(time.perf_counter()-start)*1000)

@lru_cache(maxsize=1)
def _load():
    data=files("longfold").joinpath("models","underthesea-bigram-v1.json.gz").read_bytes()
    if hashlib.sha256(data).hexdigest()!=MODEL_SHA256:raise ValueError("Model checksum mismatch")
    return _Engine(json.loads(gzip.decompress(data)))

class LongRestorer:
    def __init__(self):
        self._custom=None

    @classmethod
    def from_model(cls,path,*,sha256:str):
        """Load a locally generated, trusted model with explicit SHA-256."""
        from pathlib import Path
        data=Path(path).read_bytes()
        if hashlib.sha256(data).hexdigest()!=sha256:
            raise ValueError("Model checksum mismatch")
        m=json.loads(gzip.decompress(data))
        if not isinstance(m,dict) or m.get("format")!=1:
            raise ValueError("Invalid model format")
        words,counts,bi=m["words"],m["counts"],m["bigrams"]
        if not words or len(words)!=len(counts) or any(not isinstance(w,str) or not w for w in words) or len(set(words))!=len(words) or any(type(n) is not int or n<1 for n in counts):
            raise ValueError("Invalid vocabulary")
        seen=set()
        for a,b,n in bi:
            if any(type(v) is not int for v in (a,b,n)) or not (0<=a<len(words) and 0<=b<len(words) and 0<n<=counts[a] and n<=counts[b]) or (a,b) in seen:
                raise ValueError("Invalid bigram")
            seen.add((a,b))
        instance=cls();instance._custom=_Engine(m);return instance

    def restore(self,text:str,*,cautious:bool=False)->dict:
        fold(text)
        return (self._custom if self._custom is not None else _load()).restore(text,cautious)

def restore(text:str,*,cautious:bool=False)->dict:
    return LongRestorer().restore(text,cautious=cautious)
