import json, pathlib, unicodedata
root=pathlib.Path(__file__).resolve().parents[1]
m=json.loads((root/"spec/mapping.json").read_text(encoding="utf-8"))["mapping"]
assert len(m)==134
for c,b in m.items():
 assert len(c)==len(b)==1 and b in "aeiouydAEIOUYD"
 if c not in "đĐ":
  assert unicodedata.normalize("NFD",c)[0]==b
print("134 mappings verified")
