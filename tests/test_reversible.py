import sys,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"sdk/python"))
from longfold.reversible import encode,decode,pack,unpack
class Gold(unittest.TestCase):
 def test_gold(self):
  g=json.loads((ROOT/"spec/reversible-gold.json").read_text(encoding="utf-8"))
  for v in g["vectors"]:
   self.assertEqual(encode(v["input"]),v["packet"])
   self.assertEqual(decode(v["packet"]),v["expected"])
   self.assertEqual(unpack(pack(v["input"])),v["expected"])
  for p in g["malformed"]:
   with self.assertRaises((ValueError,TypeError)):decode(p)
if __name__=="__main__":unittest.main()
