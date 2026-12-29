#include <probspan_models/forecast_scores.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>

static void print_pair(ps2_score_pair pair)
{
    ps2_score_value items[] = {pair.a, pair.b, pair.difference};
    for (int i = 0; i < 3; ++i)
        printf(" %d %.17g %.17g", items[i].state, items[i].mean, items[i].radius);
    printf(" %d", pair.direction);
}

int main(void)
{
    unsigned n, period;
    while (scanf("%u%u", &n, &period) == 2) {
        if (n > 1000000 || period > n || (n && !period))
            return 2;
        ps2_forecast_row *rows = calloc(n ? n : 1, sizeof *rows);
        if (!rows)
            return 3;
        for (unsigned i = 0; i < n; ++i) {
            ps2_forecast_row *r = rows + i;
            if (i < period) {
                unsigned delay;
                if (scanf("%lf%lf%lf%u%u%u%u%u", &r->a, &r->b, &r->weight,
                          &r->truth, &r->has_a, &r->has_b, &r->has_truth, &delay) != 8)
                    return 4;
                r->revision = 1;
                r->realization = 1;
                r->available = 1 + delay;
            } else {
                *r = rows[i % period];
            }
            r->key = i + 1;
        }
        ps2_score_result s;
        ps2_score_status status = ps2_score_paired(rows, n, 1, &s);
        free(rows);
        if (status != PS2_SCORE_OK)
            return 5;
        ps2_score_pool pools[] = {s.requests, s.labels, s.observable, s.answered_a,
                                  s.answered_b, s.both, s.eligible, s.scored};
        for (int i = 0; i < 8; ++i)
            printf("%" PRIu64 " %.17g ", pools[i].count, pools[i].weight);
        printf("%" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64,
               s.infinite_a, s.infinite_b, s.imperfect_a, s.imperfect_b);
        print_pair(s.brier);
        print_pair(s.log_loss);
        puts("");
    }
    return 0;
}
