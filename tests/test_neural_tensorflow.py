import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"sdk/python"))
from longfold.neural import build_model,model_inputs,NeuralRestorer,sha256
class Neural(unittest.TestCase):
 def test_build_save_load(self):
  import numpy as np
  model=build_model(16,16,2,32,1)
  t,p,m=model_inputs("ma",16)
  x=[np.array([t]),np.array([p]),np.array([m],dtype=bool)]
  self.assertEqual(tuple(model(x).shape),(1,16,18))
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/"test.keras";model.save(path)
   engine=NeuralRestorer.from_model(path,sha256_expected=sha256(path),window=16)
   self.assertEqual(tuple(engine._predict(t,p,m).shape),(16,18))
if __name__=="__main__":unittest.main()
