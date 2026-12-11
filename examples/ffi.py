"""Python ctypes client for the universal C ABI. Pass path to built dynamic library."""
import ctypes as c
import sys
def fold_native(lib, text):
    f=lib.long_fold_utf8
    f.argtypes=[c.c_void_p,c.c_size_t,c.c_void_p,c.c_size_t]
    f.restype=c.c_size_t
    raw=text.encode("utf-8")
    src=c.create_string_buffer(raw)
    n=f(src,len(raw),None,0)
    if n==c.c_size_t(-1).value: raise ValueError("Invalid UTF-8")
    out=c.create_string_buffer(max(n,1))
    if f(src,len(raw),out,n)!=n: raise RuntimeError("Unexpected length")
    return out.raw[:n].decode("utf-8")
if __name__=="__main__":
    lib=c.CDLL(sys.argv[1])
    print(fold_native(lib,"Đất nước Việt Nam"))
