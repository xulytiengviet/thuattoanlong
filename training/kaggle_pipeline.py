"""Kaggle -> LONG-FOLD -> leakage-aware split -> bigram model -> evaluation.
Training only; never replaces the bundled production model automatically.
"""
import argparse
import csv
import gzip
import hashlib
import json
import math
import sqlite3
import sys
import time
import unicodedata
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"sdk/python"))
from longfold import fold
from longfold.restore import LongRestorer, _tokens

HANDLE="ngwkhai/vietnamese-diacritics-dataset"

def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
    return h.hexdigest()

def write_json(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def download(a):
    import kagglehub
    handle=HANDLE+("/versions/"+str(a.version) if a.version else "")
    path=Path(kagglehub.dataset_download(handle)).resolve()
    print("Path to dataset files:",path)
    print("Dataset handle:",handle)
    for f in sorted(path.rglob("*")):
        if f.is_file():print(f.relative_to(path),f.stat().st_size)
    print("Check dataset license and source terms before prepare; use --version for repeatable downloads.")

def inspect(a):
    for path in sorted(a.root.rglob("*")):
        if not path.is_file():continue
        info={"path":str(path.relative_to(a.root)),"bytes":path.stat().st_size}
        if path.suffix.lower() in (".csv",".tsv"):
            with path.open(encoding="utf-8-sig",newline="") as f:
                info["columns"]=next(csv.reader(f,delimiter="\t" if path.suffix.lower()==".tsv" else ","),[])
        elif path.suffix.lower()==".jsonl":
            with path.open(encoding="utf-8-sig") as f:
                line=next((line for line in f if line.strip()),"{}")
                row=json.loads(line);info["columns"]=list(row) if isinstance(row,dict) else []
        print(json.dumps(info,ensure_ascii=False))

def rows(path,target,source):
    ext=path.suffix.lower()
    if ext==".txt":
        if source or target:raise ValueError("TXT is accented text, one row per line; no column arguments")
        with path.open(encoding="utf-8-sig") as f:
            for line in f:yield line.rstrip("\r\n"),None
    elif ext in (".csv",".tsv",".jsonl"):
        if not target:raise ValueError("Explicit --target-col is required for structured data")
        with path.open(encoding="utf-8-sig",newline="") as f:
            if ext==".jsonl":
                it=(json.loads(line) for line in f if line.strip())
            else:
                it=csv.DictReader(f,delimiter="\t" if ext==".tsv" else ",")
                if not it.fieldnames or target not in it.fieldnames or (source and source not in it.fieldnames):
                    raise ValueError("Column not found; run inspect")
            for row in it:
                if not isinstance(row,dict) or target not in row or (source and source not in row):
                    raise ValueError("Invalid row / missing column")
                yield row[target],row[source] if source else None
    else:raise ValueError("Unsupported format; convert explicitly to CSV/TSV/JSONL/TXT")

def group_key(s):
    # Case and whitespace variants of the same folded text share a split.
    return " ".join(fold(s).casefold().split())

def split(key):
    v=int.from_bytes(hashlib.sha256(("long-kaggle-split-v1:"+key).encode()).digest()[:8],"big")%100
    return "train" if v<80 else "valid" if v<90 else "test"

def prepare(a):
    if not a.license_note.strip():raise ValueError("Record license/permission before processing")
    a.out.mkdir(parents=True,exist_ok=False)
    path=a.file.resolve()
    stats=Counter(); db=sqlite3.connect(a.out/"dedup.sqlite")
    db.execute("CREATE TABLE pairs (target TEXT PRIMARY KEY, input TEXT NOT NULL, grp TEXT NOT NULL, part TEXT NOT NULL)")
    try:
        for y,x in rows(path,a.target_col,a.source_col):
            stats["read"]+=1
            if not isinstance(y,str) or not y.strip() or len(y)>a.max_chars:
                stats["invalid_or_long"]+=1;continue
            y=unicodedata.normalize("NFC",y)
            fx=fold(y)
            if a.source_col and (not isinstance(x,str) or unicodedata.normalize("NFC",x)!=fx):
                stats["pair_mismatch"]+=1;continue
            key=group_key(y)
            if not key:stats["invalid_or_long"]+=1;continue
            result=db.execute("INSERT OR IGNORE INTO pairs VALUES (?,?,?,?)",(y,fx,key,split(key)))
            stats["accepted" if result.rowcount else "duplicate"]+=1
            if stats["read"]%10000==0:db.commit()
        db.commit()
        for part in ("train","valid","test"):
            n=0
            with (a.out/(part+".jsonl")).open("w",encoding="utf-8",newline="\n") as out:
                for y,x,g in db.execute("SELECT target,input,grp FROM pairs WHERE part=? ORDER BY target",(part,)):
                    out.write(json.dumps({"input":x,"target":y,"group":hashlib.sha256(g.encode()).hexdigest()},ensure_ascii=False)+"\n")
                    n+=1
            stats[part]=n
        write_json(a.out/"manifest.json",{"dataset":HANDLE,"version":a.version,"file":path.name,"source_sha256":digest(path),"license_note":a.license_note,"fold":"LONG-VN-FOLD-1.0.0","split":"sha256 normalized folded group 80/10/10","max_chars":a.max_chars,"columns":{"target":a.target_col,"source":a.source_col},"stats":dict(stats),"python":sys.version.split()[0],"unicode":unicodedata.unidata_version})
        print(json.dumps(dict(stats),ensure_ascii=False))
    finally:db.close()
    if not all(stats[k] for k in ("train","valid","test")):raise ValueError("Empty split; add data before training/evaluation")

def pairs(path):
    with path.open(encoding="utf-8") as f:
        for line in f:
            row=json.loads(line)
            if fold(row["target"])!=row["input"]:raise ValueError("Invalid pair")
            yield row

def chains(text):
    chain=[]
    for p in _tokens(text):
        if p["kind"]=="gap":continue
        if p["kind"]=="number":chain.append("<num>")
        elif p["kind"]=="word" and not p["english"] and p["low"].isalpha() and fold(p["low"]).isascii():
            chain.append(p["low"])
        else:
            if chain:yield chain
            chain=[]
    if chain:yield chain

def train(a):
    # Two passes: vocabulary first, then adjacent transitions. No bridging pruned tokens.
    if a.min_count<1 or a.max_vocab<1 or a.min_bigram<1 or a.max_bigrams<1:raise ValueError("Positive limits required")
    uni=Counter()
    for row in pairs(a.data/"train.jsonl"):
        for chain in chains(row["target"]):uni.update(chain)
    chosen=sorted((w for w,c in uni.items() if c>=a.min_count),key=lambda w:(-uni[w],w))[:a.max_vocab]
    words=sorted(chosen);ids={w:i for i,w in enumerate(words)}
    if not words:raise ValueError("Empty vocabulary")
    # SQLite aggregation keeps the transition table on disk during training.
    a.out.mkdir(parents=True,exist_ok=False)
    db=sqlite3.connect(a.out/"counts.sqlite")
    db.execute("CREATE TABLE bi(a INTEGER,b INTEGER,n INTEGER,PRIMARY KEY(a,b)) WITHOUT ROWID")
    buf=Counter()
    def flush():
        db.executemany("INSERT INTO bi VALUES (?,?,?) ON CONFLICT(a,b) DO UPDATE SET n=n+excluded.n",((i,j,n) for (i,j),n in buf.items()));db.commit();buf.clear()
    for row in pairs(a.data/"train.jsonl"):
        for chain in chains(row["target"]):
            seq=[ids.get(w) for w in chain]
            buf.update((i,j) for i,j in zip(seq,seq[1:]) if i is not None and j is not None)
            if len(buf)>=50000:flush()
    flush()
    bi=list(db.execute("SELECT a,b,n FROM bi WHERE n>=? ORDER BY n DESC,a,b LIMIT ?",(a.min_bigram,a.max_bigrams)))
    db.close();bi.sort()
    model={"format":1,"words":words,"counts":[uni[w] for w in words],"bigrams":bi}
    raw=json.dumps(model,ensure_ascii=False,separators=(",",":")).encode()
    target=a.out/"long-kaggle-bigram.json.gz"
    with target.open("wb") as dest:
        with gzip.GzipFile(filename="",mode="wb",fileobj=dest,mtime=0) as gz:gz.write(raw)
    write_json(a.out/"model.json",{"sha256":digest(target),"bytes":target.stat().st_size,"unigrams":len(words),"bigrams":len(bi),"train_sha256":digest(a.data/"train.jsonl"),"data_manifest_sha256":digest(a.data/"manifest.json"),"config":{"min_count":a.min_count,"max_vocab":a.max_vocab,"min_bigram":a.min_bigram,"max_bigrams":a.max_bigrams},"status":"experimental; not production"})
    print("Model:",target,"SHA-256:",digest(target))

def edit(a,b):
    if a==b:return 0
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        cur=[i]
        for j,y in enumerate(b,1):cur.append(min(cur[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
        prev=cur
    return prev[-1]

def evaluate(a):
    if a.limit<1:raise ValueError("Positive --limit required")
    from itertools import islice
    test=list(islice(pairs(a.data/(a.split+".jsonl")),a.limit))
    if not test:raise ValueError("Empty evaluation")
    base=LongRestorer()
    if a.backend=="neural":
        from longfold.neural import NeuralRestorer
        candidate=NeuralRestorer.from_model(a.model,sha256_expected=a.sha256,window=a.window,min_margin=a.margin)
    else:
        candidate=LongRestorer.from_model(a.model,sha256=a.sha256)
    def measure(name,engine):
        # Warm-up excluded from per-row latency.
        engine.restore(test[0]["input"])
        t=[];correct=chars=cer=syll=ser=viol=reject=0
        for row in test:
            x,y=row["input"],row["target"];start=time.perf_counter()
            result=engine.restore(x);t.append((time.perf_counter()-start)*1000)
            out=result["restored"];correct+=out==y;chars+=len(y);cer+=edit(y,out)
            yt=y.split();ot=out.split();syll+=len(yt);ser+=edit(yt,ot)
            viol+=fold(out)!=x;reject+=bool(result.get("rejected"))
        t.sort()
        return {"model":name,"sentences":len(test),"exact_match":correct/len(test),"cer":cer/max(chars,1),"whitespace_token_error_rate":ser/max(syll,1),"fold_violations":viol,"rejected":reject,"p50_ms":t[math.ceil(len(t)*.50)-1],"p95_ms":t[math.ceil(len(t)*.95)-1]}
    b=measure("bundled-underthesea",base);c=measure(a.backend+"-experimental",candidate)
    report={"split":a.split,"limit":a.limit,"sample":"first N in deterministic sorted order; not random or representative","data_sha256":digest(a.data/(a.split+".jsonl")),"candidate_sha256":digest(a.model),"candidate_bytes":a.model.stat().st_size,"baseline_bytes":956688,"python":sys.version.split()[0],"baseline":b,"candidate":c,"exact_match_delta":c["exact_match"]-b["exact_match"],"cer_delta":c["cer"]-b["cer"],"status":"measurement only; no automatic promotion"}
    write_json(a.report,report);print(json.dumps(report,indent=2))

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="cmd",required=True)
    d=sub.add_parser("download");d.add_argument("--version",type=int);d.set_defaults(fn=download)
    i=sub.add_parser("inspect");i.add_argument("root",type=Path);i.set_defaults(fn=inspect)
    q=sub.add_parser("prepare");q.add_argument("file",type=Path);q.add_argument("out",type=Path);q.add_argument("--target-col");q.add_argument("--source-col");q.add_argument("--version",type=int,required=True);q.add_argument("--license-note",required=True);q.add_argument("--max-chars",type=int,default=1024);q.set_defaults(fn=prepare)
    t=sub.add_parser("train");t.add_argument("data",type=Path);t.add_argument("out",type=Path);t.add_argument("--min-count",type=int,default=2);t.add_argument("--max-vocab",type=int,default=20000);t.add_argument("--min-bigram",type=int,default=2);t.add_argument("--max-bigrams",type=int,default=300000);t.set_defaults(fn=train)
    e=sub.add_parser("evaluate");e.add_argument("data",type=Path);e.add_argument("model",type=Path);e.add_argument("--sha256",required=True);e.add_argument("--split",choices=["valid","test"],default="valid");e.add_argument("--limit",type=int,default=1000);e.add_argument("--report",type=Path,required=True);e.add_argument("--backend",choices=["bigram","neural"],default="bigram");e.add_argument("--window",type=int,default=128);e.add_argument("--margin",type=float,default=1.0);e.set_defaults(fn=evaluate)
    a=p.parse_args();a.fn(a)
if __name__=="__main__":main()
