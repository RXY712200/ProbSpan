# D3.3 finite scoring budget

For [paired forecasts](../API.md#paired-forecast-scoring) use nearest-even binary64,
gradual underflow, no reassociation or contraction, exact radix-two frexp.
Write u=2^-53 and h=2^-1074. Each basic operation costs at most u times
the absolute real result plus h. Endpoints and mask decisions are exact.

## Leaf bounds

Use the exact encoded inputs. Brier subtraction and squaring incur at most
4u times loss plus 4h (count the subtraction twice). For log, the production
object imports frexp from UCRT math on Windows and links the platform math
library on Linux. No transcendental libm accuracy premise is needed.

For y=0 and p below 2^-54 use p directly since the omitted series is at most
p²/(1-p). Otherwise use d=p for that label up to 1/2. For the other cases
q=p or 1-p is the observed-class probability, with subtraction only for
p>1/2. For q below 1/2 split q=f·2^e exactly with f in [1/2,1).
Use d=1-f (or 1-q without reduction), exact by subtraction of close operands.
Then -ln(1-d)=2 atanh(z), z=d/(2-d) in [0,1/3].
The omitted terms after degree 39 relative to 2z are bounded by
(1/3)^40 / (41·(1-1/9)) < u. Zero is handled exactly.
All nonzero series inputs have d>=2^-54. The quotient has at most
3u relative error. In the positive Horner expansion even the longest
monomial incurs at most 39 copies of that perturbation, 19 square
roundings, 38 multiply/add roundings, one coefficient division and one
final product. All evaluated intermediates are normal for nonzero d.
Bounding products by (1+3u)^39 (1+u)^59 and the corresponding lower
product gives <180u including truncation. The hexadecimal ln(2) constant
is within u relative (use the same series at z=1/3 with rational arithmetic,
40 terms and geometric tail). Multiplication by -e and positive addition
give a conservative 192u leaf bound. Maximum finite loss is 1074 ln(2)
about 744.440072 at h, and 53 ln(2) for the last encoding below one with y=0.

## Sums, normalization and direction

Let S be the exact weighted loss numerator, or the sum of both nonnegative
numerators for the difference. Signed subtraction uses absolute conditioning
by this sum. Including subtraction and weighting bounds total input error
by 8u S (Brier) or 200u S (log), plus 16nh in either case.
For rounded terms with absolute sum T, FastTwoSum orders by magnitude
and recovers each exact addition residual under the stated arithmetic.
There is no overflow (even absolute sums are below 2^31).
With n<=10^6 and g=nu/(1-nu), the main sum never exceeds
(1+g)T in magnitude and absolute residuals sum to at most gT
(by expanding the recurrence for absolute roundoff, subnormal additions
are exact). Summing residuals ordinarily costs at most g²T < .001u T.
Final recombination gives <2u T total. This applies separately to every
audit weight, the signed numerator and both individual numerators.

Thus W_hat >= (1-2u)W with W>=2^-40 whenever scored. Dividing by W_hat
and rounding contributes a further factor bounded by (1+u)/(1-2u)
and absolute h. Combining gives absolute error <= (16u or 210u) S/W
+ 32nh/W + h. The additive term is below 2^-1008.
Replacing S/W by the computed mean or sum of computed means costs
at most the same relative perturbation plus twice the additive term
and one addition rounding. Hence the implemented radii 64u (Brier)
or 512u (log) times that computed scale plus 2^-990 cover these errors
including radius rounding. Compare signed delta directly to ±radius.
These are numerical bounds only. Underflow can cost 100% relative error.

## Replay

From the repository root with the existing test pins installed:

```sh
cmake -S models -B build/d33 -DCMAKE_BUILD_TYPE=Release
cmake --build build/d33
ctest --test-dir build/d33 --output-on-failure
python models/tests/qualify_scores.py build/d33/models_scores_probe
```

Append .exe on Windows. [Windows evidence](scores-qualification-windows.json)
uses MSYS2 UCRT64 GCC 16.2.0, CMake 4.4.3, Python 3.13 and existing
test-only mpmath 1.3.0 (BSD). No new dependencies. Probe time includes
startup and text conversion. The test probe allocates at most a million
rows (88 MB with 88-byte rows). Production uses two linear passes, constant
workspace and at most 38 Horner iterations per scored pair.

The input SHA covers the LF protocol including repeat counts. The probe
cycles each pattern with distinct keys. Fraction multiplicities independently
collapse repeats for all eight audit masks, Brier and signed differences.
100/200-bit mpmath evaluates log and log1p directly. Tier disagreement must
fit one tenth of the radius. Exact endpoints determine states separately.
A/B/D maxima denote models and signed difference, leaf denotes singleton
aggregates including weighting. The seeded 128 challenges are separate
from the endpoint, timing, permutation, cancellation and maximal grids.
A failed probe aborts the run. Zero observed failures applies only to
the recorded grid. Other toolchains and field applicability remain unverified.
