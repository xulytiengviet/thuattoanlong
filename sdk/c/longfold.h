#ifndef LONGFOLD_H
#define LONGFOLD_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
/* Returns required bytes (no NUL terminator), SIZE_MAX on invalid UTF-8.
 * NULL dst or insufficient capacity: no write. Caller owns buffers.
 * Input may contain NUL. src=NULL allowed only if len=0. */
size_t long_fold_utf8(const uint8_t *src, size_t len, uint8_t *dst, size_t cap);
#ifdef __cplusplus
}
#endif
#endif
