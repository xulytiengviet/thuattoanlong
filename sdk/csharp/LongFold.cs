using System;
using System.Text;
public static class LongFold {
 private static readonly char[] Map=Build();
 private static char[] Build() {
  var m=new char[65536]; for(int i=0;i<m.Length;i++)m[i]=(char)i;
  foreach(var g in new string[]{"aàáạảãâầấậẩẫăằắặẳẵ","eèéẹẻẽêềếệểễ","iìíịỉĩ","oòóọỏõôồốộổỗơờớợởỡ","uùúụủũưừứựửữ","yỳýỵỷỹ","dđ","AÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴ","EÈÉẸẺẼÊỀẾỆỂỄ","IÌÍỊỈĨ","OÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠ","UÙÚỤỦŨƯỪỨỰỬỮ","YỲÝỴỶỸ","DĐ"}) foreach(char c in g)m[c]=g[0];
  return m;
 }
 public static string Fold(string text) {
  ArgumentNullException.ThrowIfNull(text);
  var s=text.Normalize(NormalizationForm.FormC);
  return string.Create(s.Length,s,static (dst,src)=>{for(int i=0;i<src.Length;i++)dst[i]=Map[src[i]];});
 }
}
