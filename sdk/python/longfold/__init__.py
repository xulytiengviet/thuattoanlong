"""LONG-VN-FOLD 1.0.0 (MIT)."""
import unicodedata
__version__ = "1.1.0"
_GROUPS = ["aàáạảãâầấậẩẫăằắặẳẵ","eèéẹẻẽêềếệểễ","iìíịỉĩ","oòóọỏõôồốộổỗơờớợởỡ","uùúụủũưừứựửữ","yỳýỵỷỹ","dđ","AÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴ","EÈÉẸẺẼÊỀẾỆỂỄ","IÌÍỊỈĨ","OÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠ","UÙÚỤỦŨƯỪỨỰỬỮ","YỲÝỴỶỸ","DĐ"]
_MAP = str.maketrans({c: g[0] for g in _GROUPS for c in g[1:]})
def fold(text: str) -> str:
    if not isinstance(text, str):
        raise TypeError("Expected string")
    text.encode("utf-8", errors="strict")
    return unicodedata.normalize("NFC", text).translate(_MAP)
