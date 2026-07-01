#include <stdio.h>
#include <time.h>
#include <pthread.h>
#include <stdlib.h>
#include "/usr/local/bin/tigresspkg/4.0.10/tigress.h"

int main(int argc, char* argv[]){

    if (argc < 12) return 1;
    int a[10],i,m,c=0,l,u,mid;

    for(i=1;i<argc-1;i++){
        a[i-1] = argv[i][0];
    }
//    printf("Enter the size of an array: ");
//    scanf("%d",&n);

//    printf("Enter the elements in ascending order: ");
//    for(i=0;i<n;i++){
//         scanf("%d",&a[i]);
//    }

//    printf("Enter the number to be search: ");
//    scanf("%d",&m);
    m = (int) argv[argc-1][0];//64;

    l=0,u=argc-2;
    while(l<=u){
         mid=(l+u)/2;
         if(m==a[mid]){
             c=1;
             break;
         }
         else if(m<a[mid]){
             u=mid-1;
         }
         else
             l=mid+1;
    }
    if(c==0)
         printf("Case 1\n");
    else
         printf("Case 2\n");

    return 0;
}

