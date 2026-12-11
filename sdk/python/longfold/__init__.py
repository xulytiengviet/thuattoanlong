"""LONG-VN-FOLD 1.0.0 (MIT)."""
import unicodedata
__version__ = "1.2.0"
_GROUPS = ["aàáạảãâầấậẩẫăằắặẳẵ","eèéẹẻẽêềếệểễ","iìíịỉĩ","oòóọỏõôồốộổỗơờớợởỡ","uùúụủũưừứựửữ","yỳýỵỷỹ","dđ","AÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴ","EÈÉẸẺẼÊỀẾỆỂỄ","IÌÍỊỈĨ","OÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠ","UÙÚỤỦŨƯỪỨỰỬỮ","YỲÝỴỶỸ","DĐ"]
_MAP = str.maketrans({c: g[0] for g in _GROUPS for c in g[1:]})
def fold(text: str) -> str:
    if not isinstance(text, str):
        raise TypeError("Expected string")
    text.encode("utf-8", errors="strict")
    return unicodedata.normalize("NFC", text).translate(_MAP)

FOLD_VERSION = "1.0.0"
def fold_many(texts):
    if not isinstance(texts, (list, tuple)):
        raise TypeError("Expected list or tuple")
    return [fold(t) for t in texts]
def same_base(a: str,b: str) -> bool:
    return fold(a)==fold(b)
