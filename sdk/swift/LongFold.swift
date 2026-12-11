import Foundation
private let map: [Unicode.Scalar: Unicode.Scalar] = Dictionary(uniqueKeysWithValues: ["aàáạảãâầấậẩẫăằắặẳẵ","eèéẹẻẽêềếệểễ","iìíịỉĩ","oòóọỏõôồốộổỗơờớợởỡ","uùúụủũưừứựửữ","yỳýỵỷỹ","dđ","AÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴ","EÈÉẸẺẼÊỀẾỆỂỄ","IÌÍỊỈĨ","OÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠ","UÙÚỤỦŨƯỪỨỰỬỮ","YỲÝỴỶỸ","DĐ"].flatMap { g in
 let b = g.unicodeScalars.first!
 return g.unicodeScalars.map { ($0,b) }
})
public func longFold(_ text: String) -> String {
 var result = String.UnicodeScalarView()
 for c in text.precomposedStringWithCanonicalMapping.unicodeScalars { result.append(map[c] ?? c) }
 return String(result)
}
