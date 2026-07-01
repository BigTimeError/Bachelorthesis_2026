#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <pthread.h>
#include "/usr/local/bin/tigresspkg/4.0.10/tigress.h"
 
int main(int argc, char* argv[]) {
  if (argc < 2) return 1;
  int x = argv[1][0];
  int c, n;
   
   

  printf("Result:\n");
 
  for (c = 1; c <= x; c++) {
    n = rand() % 100 + 1;
    printf("%d\n", n);
  }
 
  return 0;
}
