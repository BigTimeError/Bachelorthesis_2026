#include <stdio.h>
#include <time.h>
#include <pthread.h>
#include <stdlib.h>
#include "/usr/local/bin/tigresspkg/4.0.10/tigress.h"

int main(int argc, char* argv[]){

    if (argc < 2) return 1;
    long int decimalNumber,remainder,quotient;

    int binaryNumber[100],i=1,j;


//    printf("Enter any decimal number: ");

//    scanf("%ld",&decimalNumber);
    decimalNumber = (int) argv[1][0];

    quotient = decimalNumber;


    while(quotient!=0){

         binaryNumber[i++]= quotient % 2;

         quotient = quotient / 2;

    }


    printf("Result:\n");

    for(j = i -1 ;j> 0;j--)

         printf("%d",binaryNumber[j]);


    return 0;

}

