use unicode_normalization::UnicodeNormalization;
fn map(c: char) -> char {
    match c {
        'à' | 'á' | 'ạ' | 'ả' | 'ã' | 'â' | 'ầ' | 'ấ' | 'ậ' | 'ẩ' | 'ẫ' | 'ă' | 'ằ' | 'ắ' | 'ặ' | 'ẳ' | 'ẵ' => 'a',
        'è' | 'é' | 'ẹ' | 'ẻ' | 'ẽ' | 'ê' | 'ề' | 'ế' | 'ệ' | 'ể' | 'ễ' => 'e',
        'ì' | 'í' | 'ị' | 'ỉ' | 'ĩ' => 'i',
        'ò' | 'ó' | 'ọ' | 'ỏ' | 'õ' | 'ô' | 'ồ' | 'ố' | 'ộ' | 'ổ' | 'ỗ' | 'ơ' | 'ờ' | 'ớ' | 'ợ' | 'ở' | 'ỡ' => 'o',
        'ù' | 'ú' | 'ụ' | 'ủ' | 'ũ' | 'ư' | 'ừ' | 'ứ' | 'ự' | 'ử' | 'ữ' => 'u',
        'ỳ' | 'ý' | 'ỵ' | 'ỷ' | 'ỹ' => 'y',
        'đ' => 'd',
        'À' | 'Á' | 'Ạ' | 'Ả' | 'Ã' | 'Â' | 'Ầ' | 'Ấ' | 'Ậ' | 'Ẩ' | 'Ẫ' | 'Ă' | 'Ằ' | 'Ắ' | 'Ặ' | 'Ẳ' | 'Ẵ' => 'A',
        'È' | 'É' | 'Ẹ' | 'Ẻ' | 'Ẽ' | 'Ê' | 'Ề' | 'Ế' | 'Ệ' | 'Ể' | 'Ễ' => 'E',
        'Ì' | 'Í' | 'Ị' | 'Ỉ' | 'Ĩ' => 'I',
        'Ò' | 'Ó' | 'Ọ' | 'Ỏ' | 'Õ' | 'Ô' | 'Ồ' | 'Ố' | 'Ộ' | 'Ổ' | 'Ỗ' | 'Ơ' | 'Ờ' | 'Ớ' | 'Ợ' | 'Ở' | 'Ỡ' => 'O',
        'Ù' | 'Ú' | 'Ụ' | 'Ủ' | 'Ũ' | 'Ư' | 'Ừ' | 'Ứ' | 'Ự' | 'Ử' | 'Ữ' => 'U',
        'Ỳ' | 'Ý' | 'Ỵ' | 'Ỷ' | 'Ỹ' => 'Y',
        'Đ' => 'D',
        _ => c
    }
}
pub fn fold(text: &str) -> String { text.nfc().map(map).collect() }
/// UTF-8, two-call size/query protocol. SIZE_MAX on invalid input.
/// # Safety
/// Non-null pointers must point to valid buffers of the indicated lengths.
#[no_mangle]
pub unsafe extern "C" fn long_fold_utf8(src: *const u8, len: usize, dst: *mut u8, cap: usize) -> usize {
    if len > isize::MAX as usize || (src.is_null() && len != 0) { return usize::MAX; }
    let bytes = if len == 0 { &[][..] } else { std::slice::from_raw_parts(src, len) };
    let Ok(s) = std::str::from_utf8(bytes) else { return usize::MAX; };
    let result = fold(s);
    let n = result.len();
    if !dst.is_null() && cap >= n && n != 0 {
        std::ptr::copy_nonoverlapping(result.as_ptr(), dst, n);
    }
    n
}
#[cfg(test)]
mod tests {
 use super::*;
 #[test] fn gold() {
  let v: serde_json::Value = serde_json::from_str(include_str!("../../../spec/gold.json")).unwrap();
  for row in v["vectors"].as_array().unwrap() {
    assert_eq!(fold(row["input"].as_str().unwrap()), row["expected"].as_str().unwrap());
  }
 }
 #[test] fn abi() { unsafe {
   let s = "Đất".as_bytes(); let n = long_fold_utf8(s.as_ptr(),s.len(),std::ptr::null_mut(),0);
   let mut out = vec![0u8;n]; assert_eq!(long_fold_utf8(s.as_ptr(),s.len(),out.as_mut_ptr(),n),3);
   assert_eq!(&out,b"Dat");
   assert_eq!(long_fold_utf8([255u8].as_ptr(),1,std::ptr::null_mut(),0),usize::MAX);
 } }
}
