#include <probspan_models/forecast_scores.h>
#include <string.h>
#include <probspan_models/incidence.h>
#include <probspan_models/standardize.h>
#include <probspan_models/beta_predict.h>
#include <probspan_models/version.h>
#include <probspan_models/binomial_interval.h>

int main(void)
{
    ps2_forecast_row row = {1, 1, 0, 1, 2, 2, 1, 1, 1, 1, .5, 1, 1};
    ps2_score_result result;
    if (ps2_score_paired(&row, 1, 2, &result) != PS2_SCORE_OK ||
        result.brier.difference.state != PS2_SCORE_FINITE ||
        result.brier.difference.mean != .25)
        return 5;
    ps2_binomial_result interval;
    if (ps2_binomial_interval(PS2_BINOMIAL_CLOPPER_PEARSON, 0, 10, .05,
            PS2_BINOMIAL_UPPER_ONE_SIDED, &interval) != PS2_BINOMIAL_OK
        || interval.lower != 0.0 || interval.upper < .25886 || interval.upper > .25887) {
        return 1;
    }
    ps2_beta_posterior posterior;
    ps2_beta_prediction prediction;
    if (ps2_beta_update((ps2_beta_shapes){1, 1}, 1, 2, &posterior) != PS2_BETA_OK
        || ps2_beta_predict(&posterior, 1, 1, &prediction) != PS2_BETA_OK
        || posterior.event_probability != .4 || prediction.pmf < .399999
        || prediction.pmf > .400001) {
        return 2;
    }
    const ps2_fixed_stratum strata[] = {{.75, PS2_RISK_KNOWN, .5}, {.25, PS2_RISK_UNKNOWN, 0}};
    ps2_standardized_risk risk;
    if (ps2_standardize_fixed(strata, 2, &risk) != PS2_STANDARDIZE_OK
        || risk.kind != PS2_STANDARDIZE_PARTIAL
        || risk.result.partial.lower.lower != .375 || risk.result.partial.upper.upper != .625) {
        return 3;
    }
    const ps2_incidence_row exits[] = {{1, 2, 3, 0}, {2, 1, 0, 0}};
    const ps2_incidence_request cohort = {10, 2, exits, 2, 2};
    ps2_incidence_result incidence;
    if (ps2_cumulative_incidence(&cohort, &incidence) != PS2_INCIDENCE_OK
        || incidence.target.lower > .3 || incidence.target.upper < .3
        || incidence.target.upper > .300001 || incidence.at_risk_after_horizon != 4) {
        return 4;
    }
    return strcmp(PROBSPAN_MODELS_VERSION_STRING, "2.0.0") != 0
        || ps2_abi_version() != 1u;
}
