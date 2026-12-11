.groups <- c("aàáạảãâầấậẩẫăằắặẳẵ","eèéẹẻẽêềếệểễ","iìíịỉĩ","oòóọỏõôồốộổỗơờớợởỡ","uùúụủũưừứựửữ","yỳýỵỷỹ","dđ","AÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴ","EÈÉẸẺẼÊỀẾỆỂỄ","IÌÍỊỈĨ","OÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠ","UÙÚỤỦŨƯỪỨỰỬỮ","YỲÝỴỶỸ","DĐ")
.from <- paste0(.groups, collapse="")
.to <- paste0(vapply(.groups,function(g) strrep(substr(g,1,1),nchar(g,type="chars")),""),collapse="")
long_fold <- function(text) {
 stopifnot(is.character(text), !anyNA(text), all(stringi::stri_enc_isutf8(enc2utf8(text))))
 chartr(.from,.to,stringi::stri_trans_nfc(text))
}
