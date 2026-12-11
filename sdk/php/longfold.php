<?php
declare(strict_types=1);
function long_fold(string $text): string {
 static $map = null;
 if ($map === null) { $map = [];
  foreach (['aàáạảãâầấậẩẫăằắặẳẵ','eèéẹẻẽêềếệểễ','iìíịỉĩ','oòóọỏõôồốộổỗơờớợởỡ','uùúụủũưừứựửữ','yỳýỵỷỹ','dđ','AÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴ','EÈÉẸẺẼÊỀẾỆỂỄ','IÌÍỊỈĨ','OÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠ','UÙÚỤỦŨƯỪỨỰỬỮ','YỲÝỴỶỸ','DĐ'] as $g) {
   $chars = preg_split('//u', $g, -1, PREG_SPLIT_NO_EMPTY);
   foreach ($chars as $c) $map[$c] = $chars[0];
  }
 }
 $n = Normalizer::normalize($text, Normalizer::FORM_C);
 if ($n === false) throw new InvalidArgumentException("Invalid Unicode");
 return strtr($n, $map);
}
