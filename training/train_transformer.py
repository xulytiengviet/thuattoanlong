"""Train optional character Transformer on prepared Kaggle JSONL, no pickle."""
import argparse,json,sys,platform
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"sdk/python"))
from longfold.neural import build_model,labels_for,windows,model_inputs,sha256

def generator(path,window):
    for line in path.open(encoding="utf-8"):
        row=json.loads(line);x,y=row["input"],row["target"]
        labels,weights=labels_for(x,y)
        for left,chunk,start,end in windows(x,window):
            n=len(chunk);t,p,m=model_inputs(chunk,window)
            target=labels[left:left+n]+[0]*(window-n)
            w=[weights[i] if start<=i<end else 0.0 for i in range(left,left+n)]+[0.0]*(window-n)
            if any(w):yield (t,p,m),target,w

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("data",type=Path);p.add_argument("out",type=Path)
    p.add_argument("--window",type=int,default=128);p.add_argument("--dim",type=int,default=64)
    p.add_argument("--heads",type=int,default=4);p.add_argument("--ff",type=int,default=128)
    p.add_argument("--depth",type=int,default=2);p.add_argument("--epochs",type=int,default=10)
    p.add_argument("--batch",type=int,default=32);p.add_argument("--seed",type=int,default=20261211)
    a=p.parse_args()
    import tensorflow as tf
    tf.keras.utils.set_random_seed(a.seed)
    tf.config.experimental.enable_op_determinism()
    a.out.mkdir(parents=True,exist_ok=False)
    w=a.window
    sig=((tf.TensorSpec((w,),tf.int32),tf.TensorSpec((w,),tf.int32),tf.TensorSpec((1,w),tf.bool)),tf.TensorSpec((w,),tf.int32),tf.TensorSpec((w,),tf.float32))
    def dataset(part):
        ds=tf.data.Dataset.from_generator(lambda:generator(a.data/(part+".jsonl"),w),output_signature=sig)
        if part=="train":ds=ds.shuffle(2048,seed=a.seed,reshuffle_each_iteration=True)
        return ds.batch(a.batch).prefetch(1)
    for part in ("train","valid"):
        if next(generator(a.data/(part+".jsonl"),w),None) is None:raise ValueError("No eligible training positions: "+part)
    model=build_model(w,a.dim,a.heads,a.ff,a.depth)
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-3),loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True),weighted_metrics=[tf.keras.metrics.SparseCategoricalAccuracy(name="variant_accuracy")])
    path=a.out/"long-transformer.keras"
    hist=model.fit(dataset("train"),validation_data=dataset("valid"),epochs=a.epochs,callbacks=[tf.keras.callbacks.ModelCheckpoint(path,monitor="val_variant_accuracy",mode="max",save_best_only=True)])
    if not path.exists():raise RuntimeError("No checkpoint")
    config={k:v for k,v in vars(a).items() if k not in ("data","out")}
    manifest={"format":"LONG-NEURAL-1","sha256":sha256(path),"bytes":path.stat().st_size,"parameters":model.count_params(),"config":config,"tensorflow":tf.__version__,"python":platform.python_version(),"train_sha256":sha256(a.data/"train.jsonl"),"valid_sha256":sha256(a.data/"valid.jsonl"),"history":hist.history,"status":"experimental; validation metric is masked character classification, not sentence accuracy"}
    (a.out/"model.json").write_text(json.dumps(manifest,indent=2,allow_nan=False),encoding="utf-8")
if __name__=="__main__":main()
