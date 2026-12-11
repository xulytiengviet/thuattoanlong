import json
from longfold import fold,fold_many,same_base,__version__
from longfold.reversible import pack,unpack
from longfold.restore import restore
assert __version__=="1.2.0"
assert fold("Đất nước")=="Dat nuoc"
assert fold_many(["má","mã"])==["ma","ma"]
assert same_base("má","mã")
assert unpack(json.loads(json.dumps(pack("Tôi yêu tiếng Việt. 😊"))))=="Tôi yêu tiếng Việt. 😊"
for x,y in [("Toi yeu tieng Viet.","Tôi yêu tiếng Việt."),("Hom nay troi dep qua","Hôm nay trời đẹp quá"),("Toi mua doi dep moi.","Tôi mua đôi dép mới."),("search for the test","search for the test"),("https://a.vn/abc A123 test@gmail.com","https://a.vn/abc A123 test@gmail.com"),("xyzzy","xyzzy"),("","")]:
    result=restore(x)["restored"]
    assert result==y,(x,result,y)
    assert fold(result)==fold(x)
print("Installed Python SDK PASS")
