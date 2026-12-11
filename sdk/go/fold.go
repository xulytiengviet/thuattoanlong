package longfold
import ("strings";"unicode/utf8";"golang.org/x/text/unicode/norm";"errors")
var mapping=func()map[rune]rune{m:=make(map[rune]rune);for _,g:=range []string{"aàáạảãâầấậẩẫăằắặẳẵ","eèéẹẻẽêềếệểễ","iìíịỉĩ","oòóọỏõôồốộổỗơờớợởỡ","uùúụủũưừứựửữ","yỳýỵỷỹ","dđ","AÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴ","EÈÉẸẺẼÊỀẾỆỂỄ","IÌÍỊỈĨ","OÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠ","UÙÚỤỦŨƯỪỨỰỬỮ","YỲÝỴỶỸ","DĐ"}{base,_:=utf8.DecodeRuneInString(g);for _,c:=range g{m[c]=base}};return m}()
func Fold(text string)(string,error){
 if !utf8.ValidString(text){return "",errors.New("invalid UTF-8")}
 return strings.Map(func(c rune)rune{if b,ok:=mapping[c];ok{return b};return c},norm.NFC.String(text)),nil
}
