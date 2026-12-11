import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"sdk/python"))
from longfold import fold
from longfold.neural import GROUPS,labels_for,select_variant,allowed_positions,windows,NeuralRestorer
class Contract(unittest.TestCase):
 def test_labels(self):
  y="Tôi yêu tiếng Việt. 😊";x=fold(y);labels,weights=labels_for(x,y)
  for i,w in enumerate(weights):
   if w:self.assertEqual(GROUPS[x[i]][labels[i]],y[i])
  self.assertNotIn(0,allowed_positions("search for the test"))
  self.assertEqual(select_variant("a",[0]*18,1),None)
  self.assertEqual(select_variant("a",[0,5]+[0]*16,1),"à")
 def test_windows(self):
  text="a"*333
  seen=[]
  for left,chunk,start,end in windows(text,128):
   self.assertLessEqual(len(chunk),128);self.assertLessEqual(end,left+len(chunk));seen.extend(range(start,end))
  self.assertEqual(seen,list(range(len(text))))
 def test_fake(self):
  class Base:
   def restore(self,text,**kw):return {"restored":text,"review":[]}
  class Fake(NeuralRestorer):
   def _predict(self,t,p,m):return [[0,5]+[0]*16 for _ in t]
  e=Fake(None,window=16,baseline=Base())
  x="ma 😊 https://example.com Tôi"
  y=e.restore(x)["restored"]
  self.assertEqual(fold(y),fold(x));self.assertTrue(y.endswith("https://example.com Tôi"))
if __name__=="__main__":unittest.main()
