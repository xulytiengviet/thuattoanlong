import sys, json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"sdk/python"))
from longfold import fold
class Gold(unittest.TestCase):
 def test_gold(self):
  for v in json.loads((ROOT/"spec/gold.json").read_text(encoding="utf-8"))["vectors"]:
   with self.subTest(v=v): self.assertEqual(fold(v["input"]),v["expected"])
 def test_invalid(self):
  with self.assertRaises(UnicodeError): fold("\ud800")
if __name__=="__main__": unittest.main()
