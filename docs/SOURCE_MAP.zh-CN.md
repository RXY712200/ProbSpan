# D4.2 双向源码与交付索引

<a id="surface"></a>
## 从声明追到断言

以 #28 的 7a97c4e6d1f37efe303daca576cdabae1d463a97 为锚。[字段语义和失败规则](IMPLEMENTATION_API_REFERENCE.zh-CN.md#field-rules)与[分支证据表](IMPLEMENTATION_VALIDATION.zh-CN.md#branch-proof)配合使用。表内符号按头文件分组，结构成员按声明顺序；嵌套值继续查其类型。每行右列是同组测试入口，具体判据见[验证地图](IMPLEMENTATION_VALIDATION.zh-CN.md#freeze-map)。同组只表示追踪关系，不表示逐字段都有独立断言。反向查找时先按测试文件在下表定位实现，再按类型回到头文件；私有函数的覆盖默认是经公开入口间接观察。

旧包见[类型、失败顺序与可读性](IMPLEMENTATION_API_REFERENCE.zh-CN.md#precedence-matrix)和[内部实现](IMPLEMENTATION_INTERNALS.zh-CN.md)，新包见[契约表](IMPLEMENTATION_API_REFERENCE.zh-CN.md#models-contract)和[算法分支](IMPLEMENTATION_INTERNALS.zh-CN.md#model-kernels)。两个 ABI 查询均返回 1，互不替代。

### [include/probspan/probspan.h](../include/probspan/probspan.h)

|声明|成员类型与路径、枚举值或版本|验证入口|
|---|---|---|
|PROBSPAN_VERSION_MAJOR|1|[tests/api_contract.c](../tests/api_contract.c)|
|PROBSPAN_VERSION_MINOR|1|[tests/api_contract.c](../tests/api_contract.c)|
|PROBSPAN_VERSION_PATCH|0|[tests/api_contract.c](../tests/api_contract.c)|
|PROBSPAN_VERSION_STRING|"1.1.0"|[tests/api_contract.c](../tests/api_contract.c)|
|enum probspan_status|`PROBSPAN_OK`、`PROBSPAN_INVALID_ARGUMENT`、`PROBSPAN_RAW_PROBABILITY`、`PROBSPAN_SUBJECTIVE_DOMAIN`、`PROBSPAN_HISTORY_COUNTS`、`PROBSPAN_ODDS_SYNTAX`、`PROBSPAN_ODDS_RANGE`、`PROBSPAN_NUMERICAL_FAILURE`|[tests/api_contract.c](../tests/api_contract.c)|
|enum probspan_history_state|`PROBSPAN_NO_HISTORY`、`PROBSPAN_INSUFFICIENT`、`PROBSPAN_VALID`|[tests/oracle_parity.c](../tests/oracle_parity.c)|
|struct probspan_subjective_result|`int32_t raw_percent`、`int32_t used_percent`、`double probability`、`double lower`、`double upper`、`double logit_half_width`、`uint32_t model_version`|[tests/oracle_parity.c](../tests/oracle_parity.c)|
|struct probspan_history_result|`int64_t event_count`、`int64_t complement_count`、`uint64_t sample_size`、`probspan_history_state state`、`bool statistically_ready`、`bool has_estimate`、`double probability`、`double lower`、`double upper`、`uint32_t model_version`、`uint32_t gate_version`|[tests/oracle_parity.c](../tests/oracle_parity.c)|
|enum probspan_ev_state|`PROBSPAN_ROBUST_POSITIVE`、`PROBSPAN_ROBUST_NEGATIVE`、`PROBSPAN_CROSSES_THRESHOLD`|[tests/analysis_parity.c](../tests/analysis_parity.c)|
|enum probspan_odds_combination|`PROBSPAN_NORMAL_OVERLAP`、`PROBSPAN_CRITICAL`、`PROBSPAN_DOUBLE_POSITIVE_WINDOW`|[tests/analysis_parity.c](../tests/analysis_parity.c)|
|enum probspan_model_relation|`PROBSPAN_AGREEMENT_POSITIVE`、`PROBSPAN_AGREEMENT_NEGATIVE`、`PROBSPAN_CONFLICT`、`PROBSPAN_UNCERTAIN`、`PROBSPAN_HISTORY_UNAVAILABLE`|[tests/analysis_parity.c](../tests/analysis_parity.c)|
|struct probspan_ev_interval|`double center`、`double minimum`、`double maximum`、`probspan_ev_state state`|[tests/analysis_parity.c](../tests/analysis_parity.c)|
|struct probspan_odds_geometry|`double event_break_even`、`double complement_event_break_even`、`double complement_break_even_as_event`、`probspan_odds_combination combination`|[tests/analysis_parity.c](../tests/analysis_parity.c)|
|struct probspan_subjective_side|`probspan_ev_interval ev`、`bool has_robust_margin`、`double robust_margin`|[tests/oracle_parity.c](../tests/oracle_parity.c)|
|struct probspan_subjective_analysis|`uint32_t analysis_version`、`probspan_odds_geometry geometry`、`probspan_subjective_side event`、`probspan_subjective_side complement_event`|[tests/analysis_parity.c](../tests/analysis_parity.c)|
|struct probspan_historical_side|`probspan_ev_interval ev`、`double positive_ev_probability`|[tests/analysis_parity.c](../tests/analysis_parity.c)|
|struct probspan_historical_analysis|`bool available`、`probspan_historical_side event`、`probspan_historical_side complement_event`|[tests/analysis_parity.c](../tests/analysis_parity.c)|
|struct probspan_provenance|`bool evidence_exposed`、`bool subjective_independence_compromised`|[tests/state_parity.c](../tests/state_parity.c)|
|struct probspan_analysis|`probspan_subjective_result subjective`、`double event_odds`、`double complement_event_odds`、`probspan_subjective_analysis subjective_analysis`、`probspan_history_result history`、`probspan_historical_analysis historical_analysis`、`probspan_model_relation event_relation`、`probspan_model_relation complement_event_relation`|[tests/state_parity.c](../tests/state_parity.c)|
|probspan_abi_version|见下表实现|[tests/api_contract.c](../tests/api_contract.c)|
|probspan_provenance_transition|见下表实现|[tests/state_parity.c](../tests/state_parity.c)|
|probspan_compose_analysis|见下表实现|[tests/state_parity.c](../tests/state_parity.c)|
|probspan_subjective_half_width|见下表实现|[tests/oracle_parity.c](../tests/oracle_parity.c)|
|probspan_subjective_estimate|见下表实现|[tests/oracle_parity.c](../tests/oracle_parity.c)|
|probspan_odds_validate|见下表实现|[tests/oracle_parity.c](../tests/oracle_parity.c)|
|probspan_odds_parse|见下表实现|[tests/decimal_parity.c](../tests/decimal_parity.c)|
|probspan_history_estimate|见下表实现|[tests/oracle_parity.c](../tests/oracle_parity.c)|
|probspan_classify_ev|见下表实现|[tests/api_contract.c](../tests/api_contract.c)|
|probspan_classify_odds_combination|见下表实现|[tests/analysis_parity.c](../tests/analysis_parity.c)|
|probspan_classify_model_relation|见下表实现|[tests/analysis_parity.c](../tests/analysis_parity.c)|
|probspan_analyze_subjective|见下表实现|[tests/analysis_parity.c](../tests/analysis_parity.c)|
|probspan_analyze_historical|见下表实现|[tests/analysis_parity.c](../tests/analysis_parity.c)|

### [models/include/probspan_models/beta_predict.h](../models/include/probspan_models/beta_predict.h)

|声明|成员类型与路径、枚举值或版本|验证入口|
|---|---|---|
|enum ps2_beta_status|`PS2_BETA_OK`、`PS2_BETA_INVALID_ARGUMENT`、`PS2_BETA_UNSUPPORTED`、`PS2_BETA_NUMERICAL_FAILURE`|[models/tests/beta_predict.c](../models/tests/beta_predict.c)|
|struct ps2_beta_shapes|`double a`、`double b`|[models/tests/beta_predict.c](../models/tests/beta_predict.c)|
|struct ps2_beta_posterior|`ps2_beta_shapes prior`、`uint64_t events`、`uint64_t nonevents`、`ps2_beta_shapes shapes`、`double event_probability`、`bool prior_only`|[models/tests/beta_predict.c](../models/tests/beta_predict.c)|
|enum ps2_beta_mass_state|`PS2_BETA_MASS_EXACT_ONE`、`PS2_BETA_MASS_ENCODED`、`PS2_BETA_MASS_SUBNORMAL`、`PS2_BETA_MASS_ROUNDED_ZERO`|[models/tests/beta_predict.c](../models/tests/beta_predict.c)|
|struct ps2_beta_prediction|`double pmf`、`double log_pmf`、`double mean`、`double variance`、`ps2_beta_mass_state mass_state`|[models/tests/beta_predict.c](../models/tests/beta_predict.c)|
|ps2_beta_update|见下表实现|[models/tests/beta_predict.c](../models/tests/beta_predict.c)|
|ps2_beta_predict|见下表实现|[models/tests/beta_predict.c](../models/tests/beta_predict.c)|

### [models/include/probspan_models/binomial_interval.h](../models/include/probspan_models/binomial_interval.h)

|声明|成员类型与路径、枚举值或版本|验证入口|
|---|---|---|
|enum ps2_binomial_method|`PS2_BINOMIAL_WILSON`、`PS2_BINOMIAL_CLOPPER_PEARSON`|[models/tests/binomial_interval.c](../models/tests/binomial_interval.c)|
|enum ps2_binomial_sidedness|`PS2_BINOMIAL_TWO_SIDED`、`PS2_BINOMIAL_LOWER_ONE_SIDED`、`PS2_BINOMIAL_UPPER_ONE_SIDED`|[models/tests/binomial_interval.c](../models/tests/binomial_interval.c)|
|enum ps2_binomial_status|`PS2_BINOMIAL_OK`、`PS2_BINOMIAL_INVALID_ARGUMENT`、`PS2_BINOMIAL_EMPTY`、`PS2_BINOMIAL_UNSUPPORTED`、`PS2_BINOMIAL_NUMERICAL_FAILURE`|[models/tests/binomial_interval.c](../models/tests/binomial_interval.c)|
|struct ps2_binomial_result|`double lower`、`double upper`、`double alpha`、`ps2_binomial_method method`、`ps2_binomial_sidedness sidedness`|[models/tests/binomial_interval.c](../models/tests/binomial_interval.c)|
|ps2_binomial_interval|见下表实现|[models/tests/binomial_interval.c](../models/tests/binomial_interval.c)|

### [models/include/probspan_models/forecast_scores.h](../models/include/probspan_models/forecast_scores.h)

|声明|成员类型与路径、枚举值或版本|验证入口|
|---|---|---|
|enum ps2_score_status|`PS2_SCORE_OK`、`PS2_SCORE_INVALID_ARGUMENT`、`PS2_SCORE_UNSUPPORTED`、`PS2_SCORE_NUMERICAL_FAILURE`|[models/tests/forecast_scores.c](../models/tests/forecast_scores.c)|
|enum ps2_score_state|`PS2_SCORE_ABSENT`、`PS2_SCORE_FINITE`、`PS2_SCORE_POS_INF`、`PS2_SCORE_NEG_INF`、`PS2_SCORE_UNDEFINED`|[models/tests/forecast_scores.c](../models/tests/forecast_scores.c)|
|enum ps2_score_direction|`PS2_DIRECTION_UNAVAILABLE`、`PS2_DIRECTION_UNCERTAIN`、`PS2_DIRECTION_NEGATIVE`、`PS2_DIRECTION_POSITIVE`|[models/tests/forecast_scores.c](../models/tests/forecast_scores.c)|
|struct ps2_forecast_row|`uint64_t key`、`uint64_t revision`、`uint64_t release`、`uint64_t deadline`、`uint64_t realization`、`uint64_t available`、`unsigned has_a`、`unsigned has_b`、`unsigned has_truth`、`unsigned truth`、`double a`、`double b`、`double weight`|[models/tests/forecast_scores.c](../models/tests/forecast_scores.c)|
|struct ps2_score_pool|`uint64_t count`、`double weight`|[models/tests/forecast_scores.c](../models/tests/forecast_scores.c)|
|struct ps2_score_value|`ps2_score_state state`、`double mean`、`double radius`|[models/tests/forecast_scores.c](../models/tests/forecast_scores.c)|
|struct ps2_score_pair|`ps2_score_value a`、`ps2_score_value b`、`ps2_score_value difference`、`ps2_score_direction direction`|[models/tests/forecast_scores.c](../models/tests/forecast_scores.c)|
|struct ps2_score_result|`ps2_score_pool requests`、`ps2_score_pool labels`、`ps2_score_pool observable`、`ps2_score_pool answered_a`、`ps2_score_pool answered_b`、`ps2_score_pool both`、`ps2_score_pool eligible`、`ps2_score_pool scored`、`uint64_t infinite_a`、`uint64_t infinite_b`、`uint64_t imperfect_a`、`uint64_t imperfect_b`、`ps2_score_pair brier`、`ps2_score_pair log_loss`|[models/tests/forecast_scores.c](../models/tests/forecast_scores.c)|
|ps2_score_paired|见下表实现|[models/tests/forecast_scores.c](../models/tests/forecast_scores.c)|

### [models/include/probspan_models/incidence.h](../models/include/probspan_models/incidence.h)

|声明|成员类型与路径、枚举值或版本|验证入口|
|---|---|---|
|struct ps2_incidence_row|`uint64_t tick`、`uint64_t target_events`、`uint64_t other_events`、`uint64_t lost`|[models/tests/incidence.c](../models/tests/incidence.c)|
|struct ps2_incidence_request|`uint64_t initial_count`、`uint64_t observed_through_tick`、`const ps2_incidence_row *rows`、`uint64_t length`、`uint64_t horizon`|[models/tests/incidence.c](../models/tests/incidence.c)|
|enum ps2_incidence_status|`PS2_INCIDENCE_OK`、`PS2_INCIDENCE_INVALID_ARGUMENT`、`PS2_INCIDENCE_EMPTY`、`PS2_INCIDENCE_UNSUPPORTED`、`PS2_INCIDENCE_UNSUPPORTED_HORIZON`、`PS2_INCIDENCE_NUMERICAL_FAILURE`|[models/tests/incidence.c](../models/tests/incidence.c)|
|enum ps2_incidence_support|`PS2_INCIDENCE_AT_RISK`、`PS2_INCIDENCE_TERMINAL_COMPLETE`、`PS2_INCIDENCE_SUPPORT_ENDS_AT_HORIZON`|[models/tests/incidence.c](../models/tests/incidence.c)|
|enum ps2_incidence_precision|`PS2_INCIDENCE_STRUCTURAL_ZERO`、`PS2_INCIDENCE_POSITIVE_ENCLOSED`、`PS2_INCIDENCE_POSITIVE_NEAR_ZERO`|[models/tests/incidence.c](../models/tests/incidence.c)|
|struct ps2_incidence_value|`double estimate`、`double lower`、`double upper`、`ps2_incidence_precision precision`|[models/tests/incidence.c](../models/tests/incidence.c)|
|struct ps2_incidence_result|`ps2_incidence_value survival`、`ps2_incidence_value target`、`uint64_t at_risk_after_horizon`、`ps2_incidence_support support`|[models/tests/incidence.c](../models/tests/incidence.c)|
|ps2_cumulative_incidence|见下表实现|[models/tests/incidence.c](../models/tests/incidence.c)|

### [models/include/probspan_models/standardize.h](../models/include/probspan_models/standardize.h)

|声明|成员类型与路径、枚举值或版本|验证入口|
|---|---|---|
|enum ps2_risk_support|`PS2_RISK_UNKNOWN`、`PS2_RISK_KNOWN`|[models/tests/standardize.c](../models/tests/standardize.c)|
|struct ps2_fixed_stratum|`double target_weight`、`ps2_risk_support support`、`double conditional_risk`|[models/tests/standardize.c](../models/tests/standardize.c)|
|enum ps2_standardize_status|`PS2_STANDARDIZE_OK`、`PS2_STANDARDIZE_INVALID_ARGUMENT`、`PS2_STANDARDIZE_EMPTY`、`PS2_STANDARDIZE_UNSUPPORTED`、`PS2_STANDARDIZE_NUMERICAL_FAILURE`|[models/tests/standardize.c](../models/tests/standardize.c)|
|enum ps2_standardize_kind|`PS2_STANDARDIZE_IDENTIFIED`、`PS2_STANDARDIZE_PARTIAL`|[models/tests/standardize.c](../models/tests/standardize.c)|
|enum ps2_point_encoding|`PS2_POINT_EXACT`、`PS2_POINT_ROUNDED`、`PS2_POINT_ROUNDED_ZERO`|[models/tests/standardize.c](../models/tests/standardize.c)|
|struct ps2_risk_enclosure|`double lower`、`double upper`|[models/tests/standardize.c](../models/tests/standardize.c)|
|struct ps2_standardized_point|`double value`、`ps2_point_encoding encoding`、`ps2_risk_enclosure enclosure`|[models/tests/standardize.c](../models/tests/standardize.c)|
|struct ps2_standardized_risk|`ps2_standardize_kind kind`、`ps2_standardized_point result.point`、`ps2_risk_enclosure result.partial.lower`、`ps2_risk_enclosure result.partial.upper`|[models/tests/standardize.c](../models/tests/standardize.c)|
|ps2_standardize_fixed|见下表实现|[models/tests/standardize.c](../models/tests/standardize.c)|

### [models/include/probspan_models/version.h](../models/include/probspan_models/version.h)

|声明|成员类型与路径、枚举值或版本|验证入口|
|---|---|---|
|PROBSPAN_MODELS_VERSION_STRING|"2.0.0"|[models/tests/version.c](../models/tests/version.c)|
|ps2_abi_version|见下表实现|[models/tests/version.c](../models/tests/version.c)|

## 从实现追到测试

旧包分支按[验证指南](IMPLEMENTATION_VALIDATION.zh-CN.md)第 3、10 节定位，模型按下表 F 编号定位。同名私有函数仅在所在翻译单元解释。头文件行表示声明或内联路径。

|文件|符号|断言方向或审查边界|入口|
|---|---|---|---|
|[src/analysis_composition.c](../src/analysis_composition.c)|`probspan_compose_analysis`|组合输出|[tests/state_parity.c](../tests/state_parity.c)|
|[src/beta.c](../src/beta.c)|`use_logit_integration`、`nonzero`、`beta_fraction`、`ps_beta_cdf`、`ps_beta_quantile`|大计数端点；不直接测内部面板|[tests/large_numerics.c](../tests/large_numerics.c)|
|[src/beta_logit.c](../src/beta_logit.c)|`sum_roundoff`、`log1p_minus_x`、`expm1_minus_x`、`make_density`、`density_at`、`gauss_panel`、`adaptive_panel`、`integrate`、`transformed_cdf`、`centered_difference`、`ps_beta_logit_cdf`、`probability_at`、`ps_beta_logit_quantile`|大计数端点；不直接测内部面板|[tests/large_numerics.c](../tests/large_numerics.c)|
|[src/beta_logit.h](../src/beta_logit.h)|`ps_beta_logit_cdf`、`ps_beta_logit_quantile`|大计数端点；不直接测内部面板|[tests/large_numerics.c](../tests/large_numerics.c)|
|[src/beta_private.h](../src/beta_private.h)|`ps_beta_cdf`、`ps_beta_quantile`|大计数端点；不直接测内部面板|[tests/large_numerics.c](../tests/large_numerics.c)|
|[src/decimal.c](../src/decimal.c)|`integer_from_uint64`、`multiply_small`、`decimal_digits`、`view_decimal`、`decode_finite`、`compare_midpoint`、`value_from_encoding`、`ps_decimal_to_binary64`|中点与舍入|[tests/decimal_parity.c](../tests/decimal_parity.c)|
|[src/decimal_private.h](../src/decimal_private.h)|`ps_decimal_to_binary64`|中点与舍入|[tests/decimal_parity.c](../tests/decimal_parity.c)|
|[src/decision_geometry.c](../src/decision_geometry.c)|`ps_valid_probability_interval`、`ps_complement_interval`、`expected_value`、`ps_ev_interval`、`ps_validate_odds_pair`、`ps_odds_geometry`、`probspan_classify_odds_combination`|互补几何和分类|[tests/analysis_parity.c](../tests/analysis_parity.c)|
|[src/decision_policy.c](../src/decision_policy.c)|`ps_ev_state`、`ps_odds_combination`、`probspan_classify_ev`、`valid_ev_state`、`probspan_classify_model_relation`|互补几何和分类|[tests/analysis_parity.c](../tests/analysis_parity.c)|
|[src/decision_private.h](../src/decision_private.h)|`ps_valid_probability_interval`、`ps_complement_interval`、`ps_ev_interval`、`ps_validate_odds_pair`、`ps_odds_geometry`、`ps_ev_state`、`ps_odds_combination`|互补几何和分类|[tests/analysis_parity.c](../tests/analysis_parity.c)|
|[src/gamma.c](../src/gamma.c)|`ps_log_gamma_positive`、`ps_stirling_remainder`|大计数端点；不直接测内部面板|[tests/large_numerics.c](../tests/large_numerics.c)|
|[src/gamma_private.h](../src/gamma_private.h)|`ps_stirling_remainder`、`ps_log_gamma_positive`|大计数端点；不直接测内部面板|[tests/large_numerics.c](../tests/large_numerics.c)|
|[src/historical.c](../src/historical.c)|`probspan_history_estimate`|历史状态与后验|[tests/oracle_parity.c](../tests/oracle_parity.c)|
|[src/historical_analysis.c](../src/historical_analysis.c)|`posterior_probability`、`probspan_analyze_historical`|区间、方向或组合结果|[tests/analysis_parity.c](../tests/analysis_parity.c)|
|[src/history_model_private.h](../src/history_model_private.h)|`ps_history_shapes`|常量及变换经估计输出比对|[tests/oracle_parity.c](../tests/oracle_parity.c)|
|[src/model_v1.h](../src/model_v1.h)|v1 常量|常量及变换经估计输出比对|[tests/oracle_parity.c](../tests/oracle_parity.c)|
|[src/odds.c](../src/odds.c)|`probspan_odds_validate`、`valid_decimal_syntax`、`probspan_odds_parse`|解析与位模式|[tests/decimal_parity.c](../tests/decimal_parity.c)|
|[src/probability_math.h](../src/probability_math.h)|`ps_logit`|常量及变换经估计输出比对|[tests/oracle_parity.c](../tests/oracle_parity.c)|
|[src/probspan.c](../src/probspan.c)|`probspan_abi_version`|公开参数与版本|[tests/api_contract.c](../tests/api_contract.c)|
|[src/provenance.c](../src/provenance.c)|`probspan_provenance_transition`|状态转移|[tests/state_parity.c](../tests/state_parity.c)|
|[src/subjective.c](../src/subjective.c)|`logistic`、`probspan_subjective_half_width`、`probspan_subjective_estimate`|估计值与区间|[tests/oracle_parity.c](../tests/oracle_parity.c)|
|[src/subjective_analysis.c](../src/subjective_analysis.c)|`analyze_side`、`probspan_analyze_subjective`|区间、方向或组合结果|[tests/analysis_parity.c](../tests/analysis_parity.c)|
|[src/subjective_input.h](../src/subjective_input.h)|`ps_valid_raw_percent`|估计值与区间|[tests/oracle_parity.c](../tests/oracle_parity.c)|
|[models/src/beta_predict.c](../models/src/beta_predict.c)|`supported_environment`、`ps2_beta_update`、`accumulate`、`log_mass`、`ps2_beta_predict`|F002 零预测期|[models/tests/beta_predict.c](../models/tests/beta_predict.c)|
|[models/src/binomial_interval.c](../models/src/binomial_interval.c)|`down`、`up`、`multiply`、`divide`、`add`、`in_tail`、`sum_direction`、`binomial_tail`、`classify`、`exact_tail_bound`、`normal_quantile`、`wilson`、`ps2_binomial_interval`|F001 空样本与超限|[models/tests/binomial_interval.c](../models/tests/binomial_interval.c)|
|[models/src/forecast_scores.c](../models/src/forecast_scores.c)|`add`、`value`、`probability`、`validate`、`small_loss`、`finite_log_loss`、`accumulate`、`score`、`finish`、`apply_infinities`、`ps2_score_paired`|F005 分母和截点|[models/tests/forecast_scores.c](../models/tests/forecast_scores.c)|
|[models/src/incidence.c](../models/src/incidence.c)|`outward`、`ratio`、`multiply`、`add`、`summarize`、`validate_rows`、`ps2_cumulative_incidence`|F004 结构零与终末|[models/tests/incidence.c](../models/tests/incidence.c)|
|[models/src/standardize.c](../models/src/standardize.c)|`decode`、`add_word`、`add_significand`、`add_product`、`compare`、`subtract`、`double_integer`、`within_policy`、`encode_ratio`、`ps2_standardize_fixed`|F003 已识别与未知|[models/tests/standardize.c](../models/tests/standardize.c)|
|[models/src/version.c](../models/src/version.c)|`ps2_abi_version`|版本与联合调用|[models/tests/version.c](../models/tests/version.c)|


<a id="assets"></a>
## 资产、来源与安装核对

以 git ls-tree -r HEAD 作为目录、模式和对象账本，用 git archive --format=tar HEAD 配合 tar -tf 检查实际源码清单。d19c765 的本地 Git 归档共 208 个普通文件。根目录含 LICENSE、README、CHANGELOG、维护文件、CMakeLists.txt、cmake、include、src、examples、tests、oracle、integrations、research、docs、models 和工作流。Models 子树另带自己的构建、测试、探针和说明。仓库中的参考结果及机器可读摘要是验证材料，不能直接拿来链接。没有把本机 build、CI 极值制品、解释器或平台安装包计为交付件。此处不是 GitHub 发布资产清单。

Windows UCRT64、Ninja Release 的 install_manifest.txt 与 [双前缀构建](BUILD_AND_INSTALL.md#dual-example) 对应：

* ProbSpan 1.1.0 六件：lib/libprobspan.a、上表唯一旧包头（相对路径不变）和 lib/cmake/ProbSpan 下四个文件。
* ProbSpanModels 2.0.0 十一件：lib/libprobspan_models.a、上表六个新头（去掉 models/ 前缀）和 lib/cmake/ProbSpanModels 下四个文件。
* 四件均以包名接 Config.cmake、ConfigVersion.cmake、Targets.cmake、Targets-release.cmake。其他配置和编译器可改变后缀与库名。用 nm -g --defined-only 分别数 T 符号：旧包 13 个 probspan_，另有上表 C 文件中的 14 个 ps_ 跨单元实现符号；新包 7 个 ps2_。内部符号能链接不构成支持承诺。比较时忽略对象顺序，不跨 CRT 混用。

|来源与版本|许可与分发边界|
|---|---|
|本仓库双包、示例、测试和文档；旧算法源自[作者项目](ORIGIN_AND_SCOPE.md) a581f84|[MIT，2026 RXY712200](../LICENSE)。两个安装清单均不自动复制许可证，分发副本须保留版权和许可声明；不改变原应用许可。|
|编译器、系统 C 运行库和数学库|平台提供，版本和许可随工具链；静态目标不随源码附送系统库。CMake ≥3.16（Kitware，BSD-3-Clause）、Ninja（Apache-2.0）是外部构建工具。|
|CPython 3.13.14（本次本机，PSF），[NumPy 2.4.4、SciPy 1.17.1](../models/tests/qualification-requirements.txt)（各自项目，BSD-3-Clause），[mpmath 1.3.0](../models/tests/beta-requirements.txt)（BSD-3-Clause）|外部验证环境；设备参考另需 NumPy/SciPy。未内嵌 wheel 或其第三方库；再分发环境时另查各 wheel 声明。|
|GitHub Actions checkout v7.0.1、setup-python v6、upload-artifact v4（actions 项目，MIT）|工作流引用，非安装依赖；主版本引用不固定底层提交。|
|[Phase B](../research/phase-b/README.md) 的 Stan example-models e5b7d9e 数据|外部研究输入，原 TSV 不入包；只留脚本及研究结果。校验散列不授予数据再分发权，不推定数据许可。|

## 为什么不能按早期计划解释现行程序

从已发布 46ff21847c5522eb983d3f58e396354461a64f34 到 #27 临时基线 0539524ecc2123fa800ee60420e3f2696a129af7，按 git log --reverse --stat 查 9a0da7a 双包、71af28e 区间、89d9f2e 批预测、e87fab6 标准化、01cc7e1 发生率、359b548 配对与 0539524 二进制缩放修正。被移除的任务文件仍能从历史读出；设计草案的众数递推、常规补偿和直接求对数不能覆盖最终实现的 log1p、整数权积、外向包络和级数。F006 没有交付入口。da8abe4 建立矩阵，a574e0b5f2a9e057919383ab1e44390d8e099ee8 是原 D4.1 测试适配，7a97c4e 增加极值重放。后两者的差别影响证据可复查性，不改变模型。

<a id="reverse"></a>
## 实现与断言双向查找

按源码或测试相对路径查下表。编号进入[分支证据表](IMPLEMENTATION_VALIDATION.zh-CN.md#branch-proof)，行内可回到生产文件、解释和固定版本断言。跨单元调用沿上方符号表和对应行的间接证据追溯，不把文件关联当作分支覆盖。

|实现|测试入口|判据|
|---|---|---|
|[models/src/beta_predict.c](../models/src/beta_predict.c)|[models/tests/beta_predict.c](../models/tests/beta_predict.c)|[B25](IMPLEMENTATION_VALIDATION.zh-CN.md#b25)、[B26](IMPLEMENTATION_VALIDATION.zh-CN.md#b26)、[B27](IMPLEMENTATION_VALIDATION.zh-CN.md#b27)|
|[models/src/beta_predict.c](../models/src/beta_predict.c)|[models/tests/qualify_beta.py](../models/tests/qualify_beta.py)|[B28](IMPLEMENTATION_VALIDATION.zh-CN.md#b28)|
|[models/src/binomial_interval.c](../models/src/binomial_interval.c)|[models/tests/binomial_interval.c](../models/tests/binomial_interval.c)|[B21](IMPLEMENTATION_VALIDATION.zh-CN.md#b21)、[B22](IMPLEMENTATION_VALIDATION.zh-CN.md#b22)、[B24](IMPLEMENTATION_VALIDATION.zh-CN.md#b24)|
|[models/src/binomial_interval.c](../models/src/binomial_interval.c)|[models/tests/qualify_interval.py](../models/tests/qualify_interval.py)|[B23](IMPLEMENTATION_VALIDATION.zh-CN.md#b23)、[B47](IMPLEMENTATION_VALIDATION.zh-CN.md#b47)|
|[models/src/forecast_scores.c](../models/src/forecast_scores.c)|[models/tests/forecast_scores.c](../models/tests/forecast_scores.c)|[B38](IMPLEMENTATION_VALIDATION.zh-CN.md#b38)、[B39](IMPLEMENTATION_VALIDATION.zh-CN.md#b39)、[B40](IMPLEMENTATION_VALIDATION.zh-CN.md#b40)|
|[models/src/forecast_scores.c](../models/src/forecast_scores.c)|[models/tests/qualify_scores.py](../models/tests/qualify_scores.py)|[B41](IMPLEMENTATION_VALIDATION.zh-CN.md#b41)、[B42](IMPLEMENTATION_VALIDATION.zh-CN.md#b42)|
|[models/src/incidence.c](../models/src/incidence.c)|[models/tests/incidence.c](../models/tests/incidence.c)|[B34](IMPLEMENTATION_VALIDATION.zh-CN.md#b34)、[B35](IMPLEMENTATION_VALIDATION.zh-CN.md#b35)、[B45](IMPLEMENTATION_VALIDATION.zh-CN.md#b45)|
|[models/src/incidence.c](../models/src/incidence.c)|[models/tests/qualify_incidence.py](../models/tests/qualify_incidence.py)|[B36](IMPLEMENTATION_VALIDATION.zh-CN.md#b36)、[B37](IMPLEMENTATION_VALIDATION.zh-CN.md#b37)、[B48](IMPLEMENTATION_VALIDATION.zh-CN.md#b48)|
|[models/src/standardize.c](../models/src/standardize.c)|[models/tests/qualify_standardize.py](../models/tests/qualify_standardize.py)|[B30](IMPLEMENTATION_VALIDATION.zh-CN.md#b30)、[B31](IMPLEMENTATION_VALIDATION.zh-CN.md#b31)、[B32](IMPLEMENTATION_VALIDATION.zh-CN.md#b32)、[B33](IMPLEMENTATION_VALIDATION.zh-CN.md#b33)|
|[models/src/standardize.c](../models/src/standardize.c)|[models/tests/standardize.c](../models/tests/standardize.c)|[B29](IMPLEMENTATION_VALIDATION.zh-CN.md#b29)、[B46](IMPLEMENTATION_VALIDATION.zh-CN.md#b46)|
|[models/src/version.c](../models/src/version.c)|[models/tests/version.c](../models/tests/version.c)|[B20](IMPLEMENTATION_VALIDATION.zh-CN.md#b20)|
|[src/analysis_composition.c](../src/analysis_composition.c)|[tests/api_contract.c](../tests/api_contract.c)|[B18](IMPLEMENTATION_VALIDATION.zh-CN.md#b18)|
|[src/analysis_composition.c](../src/analysis_composition.c)|[tests/state_parity.c](../tests/state_parity.c)|[B19](IMPLEMENTATION_VALIDATION.zh-CN.md#b19)|
|[src/beta.c](../src/beta.c)|[tests/large_numerics.c](../tests/large_numerics.c)|[B06](IMPLEMENTATION_VALIDATION.zh-CN.md#b06)|
|[src/beta.c](../src/beta.c)|[tests/oracle_parity.c](../tests/oracle_parity.c)|[B05](IMPLEMENTATION_VALIDATION.zh-CN.md#b05)|
|[src/beta_logit.c](../src/beta_logit.c)|[tests/large_numerics.c](../tests/large_numerics.c)|[B07](IMPLEMENTATION_VALIDATION.zh-CN.md#b07)、[B08](IMPLEMENTATION_VALIDATION.zh-CN.md#b08)|
|[src/decimal.c](../src/decimal.c)|[tests/decimal_parity.c](../tests/decimal_parity.c)|[B10](IMPLEMENTATION_VALIDATION.zh-CN.md#b10)|
|[src/decision_geometry.c](../src/decision_geometry.c)|[tests/analysis_parity.c](../tests/analysis_parity.c)|[B12](IMPLEMENTATION_VALIDATION.zh-CN.md#b12)、[B44](IMPLEMENTATION_VALIDATION.zh-CN.md#b44)|
|[src/decision_policy.c](../src/decision_policy.c)|[tests/analysis_parity.c](../tests/analysis_parity.c)|[B11](IMPLEMENTATION_VALIDATION.zh-CN.md#b11)|
|[src/decision_policy.c](../src/decision_policy.c)|[tests/api_contract.c](../tests/api_contract.c)|[B13](IMPLEMENTATION_VALIDATION.zh-CN.md#b13)|
|[src/gamma.c](../src/gamma.c)|[tests/oracle_parity.c](../tests/oracle_parity.c)|[B43](IMPLEMENTATION_VALIDATION.zh-CN.md#b43)|
|[src/historical.c](../src/historical.c)|[tests/oracle_parity.c](../tests/oracle_parity.c)|[B04](IMPLEMENTATION_VALIDATION.zh-CN.md#b04)|
|[src/historical_analysis.c](../src/historical_analysis.c)|[tests/analysis_parity.c](../tests/analysis_parity.c)|[B15](IMPLEMENTATION_VALIDATION.zh-CN.md#b15)、[B16](IMPLEMENTATION_VALIDATION.zh-CN.md#b16)|
|[src/odds.c](../src/odds.c)|[tests/api_contract.c](../tests/api_contract.c)|[B09](IMPLEMENTATION_VALIDATION.zh-CN.md#b09)|
|[src/probspan.c](../src/probspan.c)|[tests/api_contract.c](../tests/api_contract.c)|[B01](IMPLEMENTATION_VALIDATION.zh-CN.md#b01)|
|[src/provenance.c](../src/provenance.c)|[tests/api_contract.c](../tests/api_contract.c)|[B17](IMPLEMENTATION_VALIDATION.zh-CN.md#b17)|
|[src/subjective.c](../src/subjective.c)|[tests/oracle_parity.c](../tests/oracle_parity.c)|[B02](IMPLEMENTATION_VALIDATION.zh-CN.md#b02)、[B03](IMPLEMENTATION_VALIDATION.zh-CN.md#b03)|
|[src/subjective_analysis.c](../src/subjective_analysis.c)|[tests/analysis_parity.c](../tests/analysis_parity.c)|[B14](IMPLEMENTATION_VALIDATION.zh-CN.md#b14)|
