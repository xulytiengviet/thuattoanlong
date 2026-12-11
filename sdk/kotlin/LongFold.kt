import java.text.Normalizer
private val mapping = listOf("aàáạảãâầấậẩẫăằắặẳẵ","eèéẹẻẽêềếệểễ","iìíịỉĩ","oòóọỏõôồốộổỗơờớợởỡ","uùúụủũưừứựửữ","yỳýỵỷỹ","dđ","AÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴ","EÈÉẸẺẼÊỀẾỆỂỄ","IÌÍỊỈĨ","OÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠ","UÙÚỤỦŨƯỪỨỰỬỮ","YỲÝỴỶỸ","DĐ").flatMap { g -> g.drop(1).map { it to g[0] } }.toMap()
fun fold(text: String): String {
 require(text.codePoints().noneMatch { it in 0xD800..0xDFFF }) { "Invalid Unicode" }
 return Normalizer.normalize(text, Normalizer.Form.NFC).map { mapping[it] ?: it }.joinToString("")
}
