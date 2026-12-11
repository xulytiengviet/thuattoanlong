import argparse,json,sys
from . import fold,__version__
from .reversible import pack,unpack
from .restore import restore
def main():
    p=argparse.ArgumentParser();p.add_argument("--version",action="version",version=__version__);p.add_argument("command",choices=["fold","restore","pack","unpack"]);p.add_argument("text",nargs="?");a=p.parse_args()
    try:
        s=a.text if a.text is not None else sys.stdin.buffer.read().decode("utf-8")
        out=fold(s) if a.command=="fold" else restore(s)["restored"] if a.command=="restore" else json.dumps(pack(s),ensure_ascii=False) if a.command=="pack" else unpack(json.loads(s))
        sys.stdout.buffer.write(out.encode("utf-8"))
    except (ValueError,TypeError,OSError) as e:
        print(str(e),file=sys.stderr);return 1
    return 0
if __name__=="__main__":raise SystemExit(main())
