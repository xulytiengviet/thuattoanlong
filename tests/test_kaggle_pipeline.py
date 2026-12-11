import hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"sdk/python"))
from longfold.restore import LongRestorer
from longfold import fold
class Pipeline(unittest.TestCase):
 def test_offline_fixture(self):
  with tempfile.TemporaryDirectory() as d:
   d=Path(d);src=d/"sample.txt";prep=d/"prepared";model=d/"model"
   src.write_text("\n".join([f"Tôi yêu tiếng Việt {i}." for i in range(100)]+["má","mã","ma","má"]),encoding="utf-8")
   def run(*args):
    subprocess.run([sys.executable,str(ROOT/"training/kaggle_pipeline.py"),*map(str,args)],check=True)
   run("prepare",src,prep,"--version",1,"--license-note","synthetic test fixture")
   splits={}
   for k in ("train","valid","test"):
    for line in (prep/(k+".jsonl")).read_text(encoding="utf-8").splitlines():
     row=json.loads(line);self.assertEqual(fold(row["target"]),row["input"])
     self.assertEqual(splits.setdefault(row["group"],k),k)
   self.assertEqual(json.loads((prep/"manifest.json").read_text())["stats"]["duplicate"],1)
   run("train",prep,model,"--min-count",1,"--min-bigram",1)
   path=model/"long-kaggle-bigram.json.gz";sha=hashlib.sha256(path.read_bytes()).hexdigest()
   engine=LongRestorer.from_model(path,sha256=sha)
   self.assertEqual(engine.restore("Toi yeu tieng Viet.")["restored"],"Tôi yêu tiếng Việt.")
   with self.assertRaises(ValueError):LongRestorer.from_model(path,sha256="0"*64)
   run("evaluate",prep,path,"--sha256",sha,"--limit",3,"--report",model/"report.json")
   report=json.loads((model/"report.json").read_text());self.assertEqual(report["candidate"]["fold_violations"],0)
if __name__=="__main__":unittest.main()
