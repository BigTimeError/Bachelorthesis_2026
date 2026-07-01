#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <pthread.h>
#include "/usr/local/bin/tigresspkg/4.0.10/tigress.h"

int main(int argc, char* argv[]){
    if (argc < 12) return 1;
    int a[10],i,m,c=0;

//    printf("Enter the size of an array: ");
//    scanf("%d",&n);

//    printf("Enter the elements of the array: ");
//    for(i=0;i<=n-1;i++){
//         scanf("%d",&a[i]);
//    }

//    printf("Enter the number to be search: ");
//    scanf("%d",&m);
    for(i=1;i<argc-1;i++)
        a[i-1] = argv[i][0];
    m = argv[argc-1][0];

    for(i=0;i<=argc-2;i++){
         if(a[i]==m){
             c=1;
             break;
         }
    }
    if(c==0)
         printf("Case 1\n");
    else
         printf("Case 2\n");

    return 0;
}
