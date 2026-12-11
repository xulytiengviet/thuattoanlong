import java.text.Normalizer;
import java.util.Objects;
public final class LongFold {
 private static final char[] MAP=new char[65536];
 static {
  for(int i=0;i<MAP.length;i++)MAP[i]=(char)i;
  for(String g:new String[]{"aàáạảãâầấậẩẫăằắặẳẵ","eèéẹẻẽêềếệểễ","iìíịỉĩ","oòóọỏõôồốộổỗơờớợởỡ","uùúụủũưừứựửữ","yỳýỵỷỹ","dđ","AÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴ","EÈÉẸẺẼÊỀẾỆỂỄ","IÌÍỊỈĨ","OÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠ","UÙÚỤỦŨƯỪỨỰỬỮ","YỲÝỴỶỸ","DĐ"}) for(char c:g.toCharArray())MAP[c]=g.charAt(0);
 }
 private LongFold(){}
 public static String fold(String text){
  Objects.requireNonNull(text);
  if(text.codePoints().anyMatch(c->c>=0xD800 && c<=0xDFFF)) throw new IllegalArgumentException("Invalid Unicode");
  char[] a=Normalizer.normalize(text,Normalizer.Form.NFC).toCharArray();
  for(int i=0;i<a.length;i++)a[i]=MAP[a[i]];
  return new String(a);
 }
}
