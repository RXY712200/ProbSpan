#include <float.h>
#include <fenv.h>
#include <stdio.h>

int main(void)
{
    volatile double tiny = DBL_MIN;
    volatile double half = .5;
    volatile double one = 1.;
    volatile double step = DBL_EPSILON / 2;
    volatile double sub = tiny * half;
    printf("mantissa=%d exponent=%d rounding=%d subnormal=%a\n",
           DBL_MANT_DIG, DBL_MAX_EXP, fegetround(), sub);
    return sizeof(double) != 8 || FLT_RADIX != 2 || DBL_MANT_DIG != 53 ||
           DBL_MAX_EXP != 1024 || fegetround() != FE_TONEAREST ||
           one + step != one || sub == 0 || sub + sub != tiny;
}
