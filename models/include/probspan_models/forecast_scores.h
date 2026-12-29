#ifndef PROBSPAN_MODELS_FORECAST_SCORES_H
#define PROBSPAN_MODELS_FORECAST_SCORES_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef enum {
    PS2_SCORE_OK, PS2_SCORE_INVALID_ARGUMENT, PS2_SCORE_UNSUPPORTED,
    PS2_SCORE_NUMERICAL_FAILURE
} ps2_score_status;

typedef enum {
    PS2_SCORE_ABSENT, PS2_SCORE_FINITE, PS2_SCORE_POS_INF,
    PS2_SCORE_NEG_INF, PS2_SCORE_UNDEFINED
} ps2_score_state;

typedef enum {
    PS2_DIRECTION_UNAVAILABLE, PS2_DIRECTION_UNCERTAIN,
    PS2_DIRECTION_NEGATIVE, PS2_DIRECTION_POSITIVE
} ps2_score_direction;

typedef struct {
    uint64_t key, revision;
    uint64_t release, deadline, realization, available;
    unsigned has_a, has_b, has_truth, truth;
    double a, b, weight;
} ps2_forecast_row;

typedef struct {
    uint64_t count;
    double weight;
} ps2_score_pool;

typedef struct {
    ps2_score_state state;
    double mean, radius; /* Read only for FINITE. Absolute numerical radius. */
} ps2_score_value;

typedef struct {
    ps2_score_value a, b, difference;
    ps2_score_direction direction; /* A minus B */
} ps2_score_pair;

typedef struct {
    ps2_score_pool requests, labels, observable, answered_a, answered_b;
    ps2_score_pool both, eligible, scored;
    uint64_t infinite_a, infinite_b;
    uint64_t imperfect_a, imperfect_b; /* Positive losses even if rounded to zero. */
    ps2_score_pair brier, log_loss;
} ps2_score_result;

/* Caller freezes unique nonzero keys and nonzero truth revision IDs.
 * Borrowed rows must be disjoint from out. Errors preserve all output bytes.
 * Empty input permits NULL rows and returns an audit with absent scores. */
ps2_score_status ps2_score_paired(const ps2_forecast_row *rows, uint64_t length,
    uint64_t cutoff, ps2_score_result *out);

#ifdef __cplusplus
}
#endif
#endif
