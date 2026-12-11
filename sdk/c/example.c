#include "longfold.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(void) {
 const char *s="Tiếng Việt"; size_t n=long_fold_utf8((const uint8_t*)s,strlen(s),NULL,0);
 if(n==SIZE_MAX) return 1;
 uint8_t *out=malloc(n?n:1); if(!out) return 1;
 if(long_fold_utf8((const uint8_t*)s,strlen(s),out,n)!=n) {free(out);return 1;}
 fwrite(out,1,n,stdout); putchar('\n'); free(out); return 0;
}
