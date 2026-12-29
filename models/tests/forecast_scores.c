#include <probspan_models/forecast_scores.h>
#include <math.h>
#include <string.h>
#include <stdio.h>

#define CHECK(x) do { if (!(x)) { fprintf(stderr, "line %d: %s\n", __LINE__, #x); return 1; } } while (0)

int main(void)
{
    ps2_forecast_row rows[4];
    ps2_score_result s;
    for (unsigned i = 0; i < 4; ++i)
        rows[i] = (ps2_forecast_row){i+1, 1, 5, 5, 6, 6, 1, 1, 1, i >= 2,
            i < 2 ? .8 : .2, i < 2 ? .4 : .6, 1};
    CHECK(ps2_score_paired(NULL, 0, 0, &s) == PS2_SCORE_OK);
    CHECK(s.brier.a.state == PS2_SCORE_ABSENT && !s.requests.count);
    CHECK(ps2_score_paired(rows, 4, 5, &s) == PS2_SCORE_OK);
    CHECK(s.labels.count == 4 && !s.observable.count && !s.scored.count);
    CHECK(ps2_score_paired(rows, 4, 6, &s) == PS2_SCORE_OK);
    CHECK(fabs(s.brier.difference.mean - .48) < 1e-15);
    for (int i = 0; i < 4; ++i) {
        rows[i].revision++;
        rows[i].truth ^= 1;
    }
    CHECK(ps2_score_paired(rows, 4, 6, &s) == PS2_SCORE_OK);
    CHECK(fabs(s.brier.difference.mean + .32) < 1e-15);
    CHECK(fabs(s.log_loss.a.mean + log(.8)) < 1e-15);
    rows[0].a = 0;
    rows[0].b = 1;
    rows[1].weight = 0;
    rows[1].b = 0;
    rows[2].has_a = 0;
    rows[2].a = NAN;
    rows[3].has_truth = 0;
    CHECK(ps2_score_paired(rows, 4, 6, &s) == PS2_SCORE_OK);
    CHECK(s.requests.count == 4 && s.both.count == 3 && s.eligible.count == 2);
    CHECK(s.scored.count == 1 && s.scored.weight == 1 && !s.infinite_b);
    CHECK(s.log_loss.difference.state == PS2_SCORE_POS_INF && s.log_loss.b.mean == 0);
    rows[0].b = 0;
    CHECK(ps2_score_paired(rows, 1, 6, &s) == PS2_SCORE_OK);
    CHECK(s.log_loss.difference.state == PS2_SCORE_UNDEFINED && s.brier.a.mean == 1);
    rows[0].a = 0x1p-1074;
    CHECK(ps2_score_paired(rows, 1, 6, &s) == PS2_SCORE_OK);
    CHECK(s.log_loss.a.mean > 744 && s.log_loss.difference.state == PS2_SCORE_NEG_INF);
    rows[0].truth = 0;
    CHECK(ps2_score_paired(rows, 1, 6, &s) == PS2_SCORE_OK);
    CHECK(s.brier.a.mean == 0 && s.imperfect_a == 1 && s.brier.direction == PS2_DIRECTION_UNCERTAIN);
    CHECK(s.log_loss.a.mean == 0x1p-1074);
    rows[0].a = nextafter(1., 0.);
    CHECK(ps2_score_paired(rows, 1, 6, &s) == PS2_SCORE_OK);
    CHECK(s.log_loss.a.mean > 36 && s.log_loss.a.mean < 37);
    rows[0].has_a = rows[0].has_b = 0;
    CHECK(ps2_score_paired(rows, 1, 6, &s) == PS2_SCORE_OK);
    CHECK(!s.both.count && s.requests.count == 1 && s.log_loss.a.state == PS2_SCORE_ABSENT);
    rows[0].has_a = rows[0].has_b = 1;
    unsigned char saved[sizeof s];
    memcpy(saved, &s, sizeof s);
    CHECK(ps2_score_paired(NULL, 1, 0, &s) == PS2_SCORE_INVALID_ARGUMENT);
    CHECK(ps2_score_paired(rows, 1000001, 0, &s) == PS2_SCORE_UNSUPPORTED);
    CHECK(ps2_score_paired(rows, 1, 6, NULL) == PS2_SCORE_INVALID_ARGUMENT);
    ps2_forecast_row base = rows[0];
#define INVALID(field, x) do { rows[0] = base; rows[0].field = (x); \
    CHECK(ps2_score_paired(rows, 1, 6, &s) == PS2_SCORE_INVALID_ARGUMENT); \
    CHECK(!memcmp(saved, &s, sizeof s)); } while (0)
    INVALID(release, 6);
    INVALID(available, 5);
    INVALID(key, 0);
    INVALID(revision, 0);
    INVALID(truth, 2);
    INVALID(has_truth, 2);
    INVALID(a, INFINITY);
    INVALID(b, -1);
    INVALID(weight, -1);
    INVALID(weight, NAN);
    INVALID(weight, INFINITY);
#undef INVALID
    rows[0] = base;
    rows[0].weight = nextafter(1., 2.);
    CHECK(ps2_score_paired(rows, 1, 6, &s) == PS2_SCORE_UNSUPPORTED);
    rows[0].weight = nextafter(0x1p-40, 0);
    CHECK(ps2_score_paired(rows, 1, 6, &s) == PS2_SCORE_UNSUPPORTED);
    rows[1].has_b = 2;
    CHECK(ps2_score_paired(rows, 2, 6, &s) == PS2_SCORE_INVALID_ARGUMENT);
    rows[1].has_b = 1;
    rows[1].a = NAN;
    CHECK(ps2_score_paired(rows, 2, 6, &s) == PS2_SCORE_INVALID_ARGUMENT);
    rows[0].deadline = 6;
    CHECK(ps2_score_paired(rows, 1, 6, &s) == PS2_SCORE_INVALID_ARGUMENT);
    CHECK(!memcmp(saved, &s, sizeof s));
    return 0;
}
