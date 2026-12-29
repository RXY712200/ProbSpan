#include <probspan/probspan.h>
#include <probspan_models/version.h>
#include <probspan_models/forecast_scores.h>

int main(void)
{
    ps2_forecast_row row = {1, 1, 0, 1, 2, 2, 1, 1, 1, 1, .5, 1, 1};
    ps2_score_result scores;
    if (ps2_score_paired(&row, 1, 2, &scores) != PS2_SCORE_OK ||
        scores.brier.difference.mean != .25)
        return 1;
    return probspan_abi_version() != 1u || ps2_abi_version() != 1u;
}
