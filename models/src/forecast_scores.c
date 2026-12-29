#include <probspan_models/forecast_scores.h>
#include <math.h>

typedef struct { double main, residual; } sum;
typedef struct { sum a, b, difference; } totals;

/* FastTwoSum recovers the signed rounding error, including after cancellation. */
static void add(sum *s, double x)
{
    double y = s->main;
    double next = y + x;
    s->residual += fabs(y) >= fabs(x) ? (y - next) + x : (x - next) + y;
    s->main = next;
}

static double value(sum s)
{
    return s.main + s.residual;
}

static int probability(double p)
{
    return isfinite(p) && p >= 0 && p <= 1;
}

static ps2_score_status validate(const ps2_forecast_row *rows, uint64_t n)
{
    int unsupported = 0;
    for (uint64_t i = 0; i < n; ++i) {
        const ps2_forecast_row *r = rows + i;
        if (!r->key || !r->revision || r->has_a > 1 || r->has_b > 1 ||
            r->has_truth > 1 || r->release > r->deadline ||
            r->deadline >= r->realization ||
            (r->has_truth && (r->truth > 1 || r->available < r->realization)) ||
            (r->has_a && !probability(r->a)) || (r->has_b && !probability(r->b)) ||
            !isfinite(r->weight) || r->weight < 0)
            return PS2_SCORE_INVALID_ARGUMENT;
        if (r->weight > 1 || (r->weight > 0 && r->weight < 0x1p-40))
            unsupported = 1;
    }
    return unsupported ? PS2_SCORE_UNSUPPORTED : PS2_SCORE_OK;
}

/* Evaluate -ln(1-d) on [0,1/2] without rounding 1-d to one.
 * The odd series has ratio <= 1/9. See SCORE_QUALIFICATION.md. */
static double small_loss(double d)
{
    double z = d / (2 - d);
    double square = z * z;
    double poly = 1.0 / 39;
    for (int k = 37; k >= 1; k -= 2)
        poly = 1.0 / k + square * poly;
    return 2 * z * poly;
}

static double finite_log_loss(double p, unsigned truth)
{
    if (!truth && p <= 0.5)
        return p < 0x1p-54 ? p : small_loss(p);
    /* Here the complement, when needed, is exact by Sterbenz. */
    double q = truth ? p : 1 - p;
    int exponent;
    double fraction = frexp(q, &exponent);
    if (q >= 0.5)
        return small_loss(1 - q);
    return small_loss(1 - fraction) - exponent * 0x1.62e42fefa39efp-1;
}

static void accumulate(totals *t, double a, double b, double weight)
{
    add(&t->a, weight * a);
    add(&t->b, weight * b);
    add(&t->difference, weight * (a - b));
}

static void score(const ps2_forecast_row *r, ps2_score_result *out,
                  totals *brier, totals *logs)
{
    double a = r->a - r->truth;
    double b = r->b - r->truth;
    out->imperfect_a += a != 0;
    out->imperfect_b += b != 0;
    accumulate(brier, a * a, b * b, r->weight);

    /* Only encoded endpoints decide infinity. 1-eta rounds to one. */
    int inf_a = r->a == 1u - r->truth;
    int inf_b = r->b == 1u - r->truth;
    out->infinite_a += inf_a;
    out->infinite_b += inf_b;
    accumulate(logs, inf_a ? 0 : finite_log_loss(r->a, r->truth),
               inf_b ? 0 : finite_log_loss(r->b, r->truth), r->weight);
}

static int finish(totals t, double weight, double factor, ps2_score_pair *pair)
{
    double a = value(t.a) / weight;
    double b = value(t.b) / weight;
    double delta = value(t.difference) / weight;
    if (!isfinite(a) || !isfinite(b) || !isfinite(delta))
        return 0;
    /* Absolute floor covers gradual underflow before division by small W. */
    double floor_error = 0x1p-990;
    pair->a = (ps2_score_value){PS2_SCORE_FINITE, a, factor * a + floor_error};
    pair->b = (ps2_score_value){PS2_SCORE_FINITE, b, factor * b + floor_error};
    double radius = factor * (a + b) + floor_error;
    pair->difference = (ps2_score_value){PS2_SCORE_FINITE, delta, radius};
    pair->direction = PS2_DIRECTION_UNCERTAIN;
    if (delta > radius)
        pair->direction = PS2_DIRECTION_POSITIVE;
    if (delta < -radius)
        pair->direction = PS2_DIRECTION_NEGATIVE;
    return 1;
}

static void apply_infinities(ps2_score_result *out)
{
    ps2_score_pair *pair = &out->log_loss;
    if (out->infinite_a)
        pair->a = (ps2_score_value){.state = PS2_SCORE_POS_INF};
    if (out->infinite_b)
        pair->b = (ps2_score_value){.state = PS2_SCORE_POS_INF};
    if (out->infinite_a && out->infinite_b) {
        pair->difference = (ps2_score_value){.state = PS2_SCORE_UNDEFINED};
        pair->direction = PS2_DIRECTION_UNAVAILABLE;
    } else if (out->infinite_a || out->infinite_b) {
        pair->difference = (ps2_score_value){
            .state = out->infinite_a ? PS2_SCORE_POS_INF : PS2_SCORE_NEG_INF};
        pair->direction = out->infinite_a ? PS2_DIRECTION_POSITIVE : PS2_DIRECTION_NEGATIVE;
    }
}

ps2_score_status ps2_score_paired(const ps2_forecast_row *rows, uint64_t length,
    uint64_t cutoff, ps2_score_result *out)
{
    if (!out || (length && !rows))
        return PS2_SCORE_INVALID_ARGUMENT;
    if (length > 1000000)
        return PS2_SCORE_UNSUPPORTED;
    ps2_score_status status = validate(rows, length);
    if (status != PS2_SCORE_OK)
        return status;

    ps2_score_result result = {0};
    ps2_score_pool *pools[] = {&result.requests, &result.labels, &result.observable,
        &result.answered_a, &result.answered_b, &result.both, &result.eligible, &result.scored};
    enum { POOLS = sizeof pools / sizeof pools[0] };
    sum weights[POOLS] = {0};
    totals brier = {0}, logs = {0};
    for (uint64_t i = 0; i < length; ++i) {
        const ps2_forecast_row *r = rows + i;
        unsigned visible = r->has_truth && r->available <= cutoff;
        unsigned both = r->has_a && r->has_b;
        unsigned eligible = visible && both;
        unsigned scored = eligible && r->weight > 0;
        unsigned mask[POOLS] = {1, r->has_truth, visible, r->has_a, r->has_b,
                                both, eligible, scored};
        for (int j = 0; j < POOLS; ++j) {
            if (mask[j]) {
                ++pools[j]->count;
                add(&weights[j], r->weight);
            }
        }
        if (scored)
            score(r, &result, &brier, &logs);
    }
    for (int j = 0; j < POOLS; ++j)
        pools[j]->weight = value(weights[j]);
    if (result.scored.count) {
        double w = result.scored.weight;
        if (!(w > 0) || !finish(brier, w, 0x1p-47, &result.brier) ||
            !finish(logs, w, 0x1p-44, &result.log_loss))
            return PS2_SCORE_NUMERICAL_FAILURE;
        apply_infinities(&result);
    }
    *out = result;
    return PS2_SCORE_OK;
}
