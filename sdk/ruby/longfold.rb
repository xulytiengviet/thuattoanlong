module LongFold
 GROUPS = ["aàáạảãâầấậẩẫăằắặẳẵ","eèéẹẻẽêềếệểễ","iìíịỉĩ","oòóọỏõôồốộổỗơờớợởỡ","uùúụủũưừứựửữ","yỳýỵỷỹ","dđ","AÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴ","EÈÉẸẺẼÊỀẾỆỂỄ","IÌÍỊỈĨ","OÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠ","UÙÚỤỦŨƯỪỨỰỬỮ","YỲÝỴỶỸ","DĐ"].freeze
 MAP = GROUPS.flat_map { |g| g.chars.map { |c| [c,g[0]] } }.to_h.freeze
 def self.fold(text)
  raise ArgumentError, "Invalid Unicode" unless text.valid_encoding?
  text.encode("UTF-8").unicode_normalize(:nfc).each_char.map { |c| MAP.fetch(c,c) }.join
 end
end
