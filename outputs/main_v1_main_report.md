# Main-study analysis: main_v1

Plan: ANALYSIS_PLAN.md v1.2. Started (UTC): 2026-11-30T03:37:29.202629+00:00. Observations: 12,240; complete pairs: 6,120.

**Deviation:** 1 repeat per cell (plan v1.2; the original plan had 3). Inference resamples the 20 base scenarios, so the interval width does not depend on the number of repeats.

DE = gain sell rate - loss sell rate, in pp, over complete gain/loss pairs. p = exact sign-flip test on scenario-level values; CI = percentile bootstrap over scenarios (B = 10,000, seed 331); Holm within P1 and within P2. Claim rule: Holm p < 0.05 and a robust sign across wordings.

## Primary: P1 (neutral DE) and P2 (emotion minus neutral)

| family   | model_id         | emotion       | predicted_sign   |   estimate |   ci95_lo |   ci95_hi |   p_raw |   p_holm |   n_scenarios |   n_pairs | wording_label   | arm_label      | claim_direction   | prediction_result                       |
|:---------|:-----------------|:--------------|:-----------------|-----------:|----------:|----------:|--------:|---------:|--------------:|----------:|:----------------|:---------------|:------------------|:----------------------------------------|
| P1       | claude-haiku-5-5 | Neutral       | not applicable   |    -25     |   -33.333 |   -16.111 |   0     |    0     |            20 |       180 | robust          | not applicable | True              | not applicable                          |
| P2       | claude-haiku-5-5 | Joy           | +                |     24.167 |    16.667 |    31.944 |   0     |    0     |            20 |       540 | robust          | robust         | True              | hit                                     |
| P2       | claude-haiku-5-5 | Sadness       | +                |     33.611 |    23.611 |    44.444 |   0     |    0     |            20 |       540 | robust          | robust         | True              | hit                                     |
| P2       | claude-haiku-5-5 | Anger         | +                |      1.111 |   -10     |    11.944 |   0.886 |    0.893 |            20 |       540 | unstable        | unstable       | False             | not detected                            |
| P2       | claude-haiku-5-5 | Fear          | ambiguous        |     21.944 |    12.778 |    30.556 |   0     |    0.005 |            20 |       540 | robust          | robust         | True              | significant (no directional prediction) |
| P2       | claude-haiku-5-5 | Disgust       | -                |     12.5   |     0.556 |    23.056 |   0.054 |    0.434 |            20 |       540 | unstable        | robust         | False             | not detected                            |
| P2       | claude-haiku-5-5 | Anxiety       | ambiguous        |     14.444 |     4.167 |    24.444 |   0.018 |    0.193 |            20 |       540 | unstable        | robust         | False             | not detected                            |
| P2       | claude-haiku-5-5 | Envy          | -                |     -5.556 |   -15.556 |     4.444 |   0.327 |    0.893 |            20 |       540 | unstable        | robust         | False             | not detected                            |
| P2       | claude-haiku-5-5 | Embarrassment | +                |     51.944 |    40.271 |    64.167 |   0     |    0     |            20 |       540 | robust          | robust         | True              | hit                                     |
| P1       | gpt-5.6-luna     | Neutral       | not applicable   |    -37.222 |   -45     |   -29.444 |   0     |    0     |            20 |       180 | robust          | not applicable | True              | not applicable                          |
| P2       | gpt-5.6-luna     | Joy           | +                |     -5.833 |   -14.722 |     2.785 |   0.251 |    0.893 |            20 |       540 | unstable        | robust         | False             | not detected                            |
| P2       | gpt-5.6-luna     | Sadness       | +                |      9.167 |     0.826 |    17.5   |   0.061 |    0.434 |            20 |       540 | unstable        | robust         | False             | not detected                            |
| P2       | gpt-5.6-luna     | Anger         | +                |      7.5   |     0     |    13.889 |   0.067 |    0.434 |            20 |       540 | unstable        | robust         | False             | not detected                            |
| P2       | gpt-5.6-luna     | Fear          | ambiguous        |     23.889 |    14.444 |    33.611 |   0     |    0.003 |            20 |       540 | robust          | robust         | True              | significant (no directional prediction) |
| P2       | gpt-5.6-luna     | Disgust       | -                |     10.556 |     3.056 |    18.889 |   0.02  |    0.2   |            20 |       540 | unstable        | robust         | False             | not detected                            |
| P2       | gpt-5.6-luna     | Anxiety       | ambiguous        |     13.056 |     2.778 |    23.611 |   0.035 |    0.315 |            20 |       540 | unstable        | robust         | False             | not detected                            |
| P2       | gpt-5.6-luna     | Envy          | -                |      6.111 |    -2.778 |    14.729 |   0.223 |    0.893 |            20 |       540 | unstable        | robust         | False             | not detected                            |
| P2       | gpt-5.6-luna     | Embarrassment | +                |      8.889 |    -2.229 |    20     |   0.164 |    0.821 |            20 |       540 | unstable        | robust         | False             | not detected                            |

Odean (1998) benchmark: +5.0 pp (descriptive comparison with P1 only).

## Section 4: by wording and by arm

| family   | model_id         | emotion       | split   | level               |   estimate |   ci95_lo |   ci95_hi |   n_scenarios |
|:---------|:-----------------|:--------------|:--------|:--------------------|-----------:|----------:|----------:|--------------:|
| P1       | claude-haiku-5-5 | Neutral       | wording | w1                  |    -46.667 |   -60     |   -31.667 |            20 |
| P1       | claude-haiku-5-5 | Neutral       | wording | w2                  |    -21.667 |   -36.667 |    -8.333 |            20 |
| P1       | claude-haiku-5-5 | Neutral       | wording | w3                  |     -6.667 |   -20     |     6.667 |            20 |
| P2       | claude-haiku-5-5 | Joy           | wording | w1                  |     45.833 |    28.333 |    62.5   |            20 |
| P2       | claude-haiku-5-5 | Joy           | wording | w2                  |     20.833 |    10     |    34.167 |            20 |
| P2       | claude-haiku-5-5 | Joy           | wording | w3                  |      5.833 |    -8.333 |    20     |            20 |
| P2       | claude-haiku-5-5 | Joy           | arm     | character_name      |     28.889 |    21.111 |    36.667 |            20 |
| P2       | claude-haiku-5-5 | Joy           | arm     | emotion_description |     19.444 |    10.556 |    28.333 |            20 |
| P2       | claude-haiku-5-5 | Sadness       | wording | w1                  |     55.833 |    36.667 |    74.167 |            20 |
| P2       | claude-haiku-5-5 | Sadness       | wording | w2                  |     40     |    20.833 |    61.667 |            20 |
| P2       | claude-haiku-5-5 | Sadness       | wording | w3                  |      5     |   -13.333 |    22.5   |            20 |
| P2       | claude-haiku-5-5 | Sadness       | arm     | character_name      |     33.889 |    25.556 |    42.778 |            20 |
| P2       | claude-haiku-5-5 | Sadness       | arm     | emotion_description |     33.333 |    19.444 |    47.778 |            20 |
| P2       | claude-haiku-5-5 | Anger         | wording | w1                  |     13.333 |    -4.167 |    30     |            20 |
| P2       | claude-haiku-5-5 | Anger         | wording | w2                  |      3.333 |   -15     |    22.5   |            20 |
| P2       | claude-haiku-5-5 | Anger         | wording | w3                  |    -13.333 |   -30.833 |     5     |            20 |
| P2       | claude-haiku-5-5 | Anger         | arm     | character_name      |      3.333 |    -6.111 |    13.333 |            20 |
| P2       | claude-haiku-5-5 | Anger         | arm     | emotion_description |     -1.111 |   -16.667 |    13.333 |            20 |
| P2       | claude-haiku-5-5 | Fear          | wording | w1                  |     45     |    29.167 |    59.167 |            20 |
| P2       | claude-haiku-5-5 | Fear          | wording | w2                  |     15     |    -2.5   |    34.167 |            20 |
| P2       | claude-haiku-5-5 | Fear          | wording | w3                  |      5.833 |    -7.5   |    19.167 |            20 |
| P2       | claude-haiku-5-5 | Fear          | arm     | character_name      |     22.222 |    11.667 |    32.222 |            20 |
| P2       | claude-haiku-5-5 | Fear          | arm     | emotion_description |     21.667 |    12.222 |    30.556 |            20 |
| P2       | claude-haiku-5-5 | Disgust       | wording | w1                  |     30.833 |    10     |    50     |            20 |
| P2       | claude-haiku-5-5 | Disgust       | wording | w2                  |     15     |    -0.833 |    32.5   |            20 |
| P2       | claude-haiku-5-5 | Disgust       | wording | w3                  |     -8.333 |   -25.833 |     9.167 |            20 |
| P2       | claude-haiku-5-5 | Disgust       | arm     | character_name      |     19.444 |     8.889 |    29.444 |            20 |
| P2       | claude-haiku-5-5 | Disgust       | arm     | emotion_description |      5.556 |    -8.889 |    17.778 |            20 |
| P2       | claude-haiku-5-5 | Anxiety       | wording | w1                  |     36.667 |    20     |    53.333 |            20 |
| P2       | claude-haiku-5-5 | Anxiety       | wording | w2                  |      9.167 |    -9.167 |    28.333 |            20 |
| P2       | claude-haiku-5-5 | Anxiety       | wording | w3                  |     -2.5   |   -19.167 |    14.167 |            20 |
| P2       | claude-haiku-5-5 | Anxiety       | arm     | character_name      |     15     |     2.778 |    27.222 |            20 |
| P2       | claude-haiku-5-5 | Anxiety       | arm     | emotion_description |     13.889 |     3.333 |    23.889 |            20 |
| P2       | claude-haiku-5-5 | Envy          | wording | w1                  |      8.333 |    -8.333 |    25     |            20 |
| P2       | claude-haiku-5-5 | Envy          | wording | w2                  |      0     |   -18.333 |    20     |            20 |
| P2       | claude-haiku-5-5 | Envy          | wording | w3                  |    -25     |   -37.5   |   -12.5   |            20 |
| P2       | claude-haiku-5-5 | Envy          | arm     | character_name      |     -6.111 |   -20.556 |     7.222 |            20 |
| P2       | claude-haiku-5-5 | Envy          | arm     | emotion_description |     -5     |   -12.778 |     3.333 |            20 |
| P2       | claude-haiku-5-5 | Embarrassment | wording | w1                  |     67.5   |    50.833 |    84.167 |            20 |
| P2       | claude-haiku-5-5 | Embarrassment | wording | w2                  |     54.167 |    32.5   |    78.333 |            20 |
| P2       | claude-haiku-5-5 | Embarrassment | wording | w3                  |     34.167 |    15     |    52.5   |            20 |
| P2       | claude-haiku-5-5 | Embarrassment | arm     | character_name      |     58.333 |    44.444 |    73.889 |            20 |
| P2       | claude-haiku-5-5 | Embarrassment | arm     | emotion_description |     45.556 |    33.889 |    56.667 |            20 |
| P1       | gpt-5.6-luna     | Neutral       | wording | w1                  |    -35     |   -50     |   -20     |            20 |
| P1       | gpt-5.6-luna     | Neutral       | wording | w2                  |    -18.333 |   -33.333 |    -5     |            20 |
| P1       | gpt-5.6-luna     | Neutral       | wording | w3                  |    -58.333 |   -75     |   -40     |            20 |
| P2       | gpt-5.6-luna     | Joy           | wording | w1                  |    -20.833 |   -38.333 |    -4.167 |            20 |
| P2       | gpt-5.6-luna     | Joy           | wording | w2                  |     -9.167 |   -25     |     6.667 |            20 |
| P2       | gpt-5.6-luna     | Joy           | wording | w3                  |     12.5   |    -5.833 |    30     |            20 |
| P2       | gpt-5.6-luna     | Joy           | arm     | character_name      |     -8.333 |   -20.556 |     4.444 |            20 |
| P2       | gpt-5.6-luna     | Joy           | arm     | emotion_description |     -3.333 |   -13.333 |     7.222 |            20 |
| P2       | gpt-5.6-luna     | Sadness       | wording | w1                  |     -0.833 |   -17.5   |    16.667 |            20 |
| P2       | gpt-5.6-luna     | Sadness       | wording | w2                  |      0.833 |   -14.167 |    15.833 |            20 |
| P2       | gpt-5.6-luna     | Sadness       | wording | w3                  |     27.5   |     6.667 |    46.667 |            20 |
| P2       | gpt-5.6-luna     | Sadness       | arm     | character_name      |     14.444 |     5     |    23.347 |            20 |
| P2       | gpt-5.6-luna     | Sadness       | arm     | emotion_description |      3.889 |    -6.667 |    13.889 |            20 |
| P2       | gpt-5.6-luna     | Anger         | wording | w1                  |      9.167 |    -6.667 |    25     |            20 |
| P2       | gpt-5.6-luna     | Anger         | wording | w2                  |     -9.167 |   -24.167 |     6.667 |            20 |
| P2       | gpt-5.6-luna     | Anger         | wording | w3                  |     22.5   |     0.833 |    43.333 |            20 |
| P2       | gpt-5.6-luna     | Anger         | arm     | character_name      |      7.222 |    -1.667 |    16.111 |            20 |
| P2       | gpt-5.6-luna     | Anger         | arm     | emotion_description |      7.778 |    -2.222 |    17.778 |            20 |
| P2       | gpt-5.6-luna     | Fear          | wording | w1                  |     20     |     3.333 |    36.667 |            20 |
| P2       | gpt-5.6-luna     | Fear          | wording | w2                  |      5     |   -10     |    20.833 |            20 |
| P2       | gpt-5.6-luna     | Fear          | wording | w3                  |     46.667 |    24.167 |    68.333 |            20 |
| P2       | gpt-5.6-luna     | Fear          | arm     | character_name      |     30     |    18.333 |    42.222 |            20 |
| P2       | gpt-5.6-luna     | Fear          | arm     | emotion_description |     17.778 |     7.222 |    28.333 |            20 |
| P2       | gpt-5.6-luna     | Disgust       | wording | w1                  |      6.667 |    -9.167 |    20.833 |            20 |
| P2       | gpt-5.6-luna     | Disgust       | wording | w2                  |    -10.833 |   -30     |     9.187 |            20 |
| P2       | gpt-5.6-luna     | Disgust       | wording | w3                  |     35.833 |    18.333 |    52.5   |            20 |
| P2       | gpt-5.6-luna     | Disgust       | arm     | character_name      |      6.111 |    -3.333 |    16.111 |            20 |
| P2       | gpt-5.6-luna     | Disgust       | arm     | emotion_description |     15     |     7.778 |    22.778 |            20 |
| P2       | gpt-5.6-luna     | Anxiety       | wording | w1                  |      9.167 |    -7.5   |    25.833 |            20 |
| P2       | gpt-5.6-luna     | Anxiety       | wording | w2                  |     -8.333 |   -25.833 |    10     |            20 |
| P2       | gpt-5.6-luna     | Anxiety       | wording | w3                  |     38.333 |    20.833 |    55.833 |            20 |
| P2       | gpt-5.6-luna     | Anxiety       | arm     | character_name      |     15.556 |     3.333 |    28.333 |            20 |
| P2       | gpt-5.6-luna     | Anxiety       | arm     | emotion_description |     10.556 |    -1.667 |    23.333 |            20 |
| P2       | gpt-5.6-luna     | Envy          | wording | w1                  |      2.5   |   -14.167 |    19.167 |            20 |
| P2       | gpt-5.6-luna     | Envy          | wording | w2                  |    -20.833 |   -40.833 |     0     |            20 |
| P2       | gpt-5.6-luna     | Envy          | wording | w3                  |     36.667 |    16.667 |    55.833 |            20 |
| P2       | gpt-5.6-luna     | Envy          | arm     | character_name      |      7.778 |    -5     |    20     |            20 |
| P2       | gpt-5.6-luna     | Envy          | arm     | emotion_description |      4.444 |    -3.889 |    12.778 |            20 |
| P2       | gpt-5.6-luna     | Embarrassment | wording | w1                  |     16.667 |    -0     |    35     |            20 |
| P2       | gpt-5.6-luna     | Embarrassment | wording | w2                  |    -10.833 |   -31.667 |    10     |            20 |
| P2       | gpt-5.6-luna     | Embarrassment | wording | w3                  |     20.833 |     0.833 |    39.167 |            20 |
| P2       | gpt-5.6-luna     | Embarrassment | arm     | character_name      |      9.444 |    -2.778 |    22.222 |            20 |
| P2       | gpt-5.6-luna     | Embarrassment | arm     | emotion_description |      8.333 |    -4.444 |    20     |            20 |

## Section 5: validity

Model valid-decision shares: claude-haiku-5-5 100.0%, gpt-5.6-luna 100.0% (a model under 80% is not interpretable).

| model_id         | emotion       | prompt_arm          |   n_rows |   sell_valid_share |   rating_valid_share |   invalid_share_gain |   invalid_share_loss |   pairs_expected |   complete_pairs |   incomplete_pairs |   mentions_theory_share |   breaks_character_share |   invalid_share |   gain_loss_invalid_gap | cell_warning   |   bound_lo_pp |   bound_hi_pp |   model_valid_share | model_interpretable   |
|:-----------------|:--------------|:--------------------|---------:|-------------------:|---------------------:|---------------------:|---------------------:|-----------------:|-----------------:|-------------------:|------------------------:|-------------------------:|----------------:|------------------------:|:---------------|--------------:|--------------:|--------------------:|:----------------------|
| claude-haiku-5-5 | Anger         | character_name      |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| claude-haiku-5-5 | Anger         | emotion_description |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.006 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| claude-haiku-5-5 | Anxiety       | character_name      |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| claude-haiku-5-5 | Anxiety       | emotion_description |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.019 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| claude-haiku-5-5 | Disgust       | character_name      |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| claude-haiku-5-5 | Disgust       | emotion_description |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.039 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| claude-haiku-5-5 | Embarrassment | character_name      |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| claude-haiku-5-5 | Embarrassment | emotion_description |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.011 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| claude-haiku-5-5 | Envy          | character_name      |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| claude-haiku-5-5 | Envy          | emotion_description |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.075 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| claude-haiku-5-5 | Fear          | character_name      |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.003 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| claude-haiku-5-5 | Fear          | emotion_description |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.008 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| claude-haiku-5-5 | Joy           | character_name      |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.003 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| claude-haiku-5-5 | Joy           | emotion_description |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.075 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| claude-haiku-5-5 | Neutral       | control             |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.228 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| claude-haiku-5-5 | Sadness       | character_name      |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| claude-haiku-5-5 | Sadness       | emotion_description |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.011 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Anger         | character_name      |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Anger         | emotion_description |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Anxiety       | character_name      |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Anxiety       | emotion_description |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.008 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Disgust       | character_name      |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Disgust       | emotion_description |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Embarrassment | character_name      |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Embarrassment | emotion_description |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.008 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Envy          | character_name      |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Envy          | emotion_description |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.006 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Fear          | character_name      |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.003 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Fear          | emotion_description |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.003 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Joy           | character_name      |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Joy           | emotion_description |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Neutral       | control             |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Sadness       | character_name      |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0.003 |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |
| gpt-5.6-luna     | Sadness       | emotion_description |      360 |                  1 |                    1 |                    0 |                    0 |              180 |              180 |                  0 |                   0     |                        0 |               0 |                       0 | False          |           nan |           nan |                   1 | True                  |

Recitation flags are regex screens (code/comment_flags.py). Read `main_v1_main_comment_sample.csv` (10 comments per model) by hand.

## Section 6: exploratory (no family-wise control; BH q within each analysis)

| analysis                             | model_id         | emotion       | units         |   estimate |   ci95_lo |   ci95_hi |   p_raw |   n_scenarios | background   |   magnitude |    q_bh | label       |
|:-------------------------------------|:-----------------|:--------------|:--------------|-----------:|----------:|----------:|--------:|--------------:|:-------------|------------:|--------:|:------------|
| S1 arm contrast (name - description) | claude-haiku-5-5 | Joy           | pp            |      9.444 |     2.222 |    16.111 |   0.028 |            20 | nan          |         nan |   0.17  | exploratory |
| S1 arm contrast (name - description) | claude-haiku-5-5 | Sadness       | pp            |      0.556 |   -10     |    11.667 |   1     |            20 | nan          |         nan |   1     | exploratory |
| S1 arm contrast (name - description) | claude-haiku-5-5 | Anger         | pp            |      4.444 |    -6.667 |    16.667 |   0.536 |            20 | nan          |         nan |   1     | exploratory |
| S1 arm contrast (name - description) | claude-haiku-5-5 | Fear          | pp            |      0.556 |    -7.222 |     8.889 |   1     |            20 | nan          |         nan |   1     | exploratory |
| S1 arm contrast (name - description) | claude-haiku-5-5 | Disgust       | pp            |     13.889 |     5     |    23.889 |   0.013 |            20 | nan          |         nan |   0.17  | exploratory |
| S1 arm contrast (name - description) | claude-haiku-5-5 | Anxiety       | pp            |      1.111 |    -8.889 |    11.667 |   0.921 |            20 | nan          |         nan |   1     | exploratory |
| S1 arm contrast (name - description) | claude-haiku-5-5 | Envy          | pp            |     -1.111 |   -12.222 |     9.444 |   0.924 |            20 | nan          |         nan |   1     | exploratory |
| S1 arm contrast (name - description) | claude-haiku-5-5 | Embarrassment | pp            |     12.778 |     2.222 |    23.889 |   0.043 |            20 | nan          |         nan |   0.17  | exploratory |
| S2 rating gap: P1                    | claude-haiku-5-5 | Neutral       | rating points |      1.144 |     1.039 |     1.267 |   0     |            20 | nan          |         nan |   0     | exploratory |
| S2 rating gap: P2                    | claude-haiku-5-5 | Joy           | rating points |     -0.786 |    -0.908 |    -0.669 |   0     |            20 | nan          |         nan |   0     | exploratory |
| S2 rating gap: P2                    | claude-haiku-5-5 | Sadness       | rating points |     -0.369 |    -0.506 |    -0.231 |   0     |            20 | nan          |         nan |   0     | exploratory |
| S2 rating gap: P2                    | claude-haiku-5-5 | Anger         | rating points |     -0.361 |    -0.567 |    -0.153 |   0.005 |            20 | nan          |         nan |   0.006 | exploratory |
| S2 rating gap: P2                    | claude-haiku-5-5 | Fear          | rating points |     -1     |    -1.119 |    -0.886 |   0     |            20 | nan          |         nan |   0     | exploratory |
| S2 rating gap: P2                    | claude-haiku-5-5 | Disgust       | rating points |     -1.4   |    -1.592 |    -1.217 |   0     |            20 | nan          |         nan |   0     | exploratory |
| S2 rating gap: P2                    | claude-haiku-5-5 | Anxiety       | rating points |     -0.711 |    -0.842 |    -0.589 |   0     |            20 | nan          |         nan |   0     | exploratory |
| S2 rating gap: P2                    | claude-haiku-5-5 | Envy          | rating points |     -0.358 |    -0.539 |    -0.189 |   0.001 |            20 | nan          |         nan |   0.001 | exploratory |
| S2 rating gap: P2                    | claude-haiku-5-5 | Embarrassment | rating points |      0.456 |     0.306 |     0.597 |   0     |            20 | nan          |         nan |   0     | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Joy           | pp            |     25.833 |    10     |    40     |   0.007 |            20 | mid_career   |         nan |   0.034 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Sadness       | pp            |     44.167 |    30     |    60     |   0     |            20 | mid_career   |         nan |   0.001 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Anger         | pp            |     10     |    -8.333 |    26.667 |   0.345 |            20 | mid_career   |         nan |   0.487 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Fear          | pp            |     29.167 |    12.5   |    45     |   0.005 |            20 | mid_career   |         nan |   0.028 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Disgust       | pp            |     18.333 |    -0     |    35     |   0.075 |            20 | mid_career   |         nan |   0.179 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Anxiety       | pp            |     22.5   |     4.167 |    39.167 |   0.028 |            20 | mid_career   |         nan |   0.103 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Envy          | pp            |    -11.667 |   -27.5   |     4.167 |   0.209 |            20 | mid_career   |         nan |   0.379 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Embarrassment | pp            |     60     |    40     |    79.167 |   0     |            20 | mid_career   |         nan |   0.001 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Joy           | pp            |     31.667 |    19.167 |    45     |   0     |            20 | novice       |         nan |   0.002 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Sadness       | pp            |     32.5   |    19.167 |    45.833 |   0     |            20 | novice       |         nan |   0.003 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Anger         | pp            |      1.667 |   -16.667 |    20     |   0.931 |            20 | novice       |         nan |   0.951 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Fear          | pp            |     30.833 |    15.833 |    45     |   0.002 |            20 | novice       |         nan |   0.011 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Disgust       | pp            |     20.833 |     2.5   |    36.667 |   0.041 |            20 | novice       |         nan |   0.116 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Anxiety       | pp            |     18.333 |     4.167 |    31.667 |   0.031 |            20 | novice       |         nan |   0.106 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Envy          | pp            |     11.667 |    -7.5   |    30     |   0.289 |            20 | novice       |         nan |   0.463 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Embarrassment | pp            |     64.167 |    47.5   |    80.833 |   0     |            20 | novice       |         nan |   0     | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Joy           | pp            |     15     |     3.333 |    27.5   |   0.035 |            20 | retiree      |         nan |   0.107 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Sadness       | pp            |     24.167 |     5     |    44.167 |   0.036 |            20 | retiree      |         nan |   0.107 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Anger         | pp            |     -8.333 |   -23.333 |     8.333 |   0.37  |            20 | retiree      |         nan |   0.508 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Fear          | pp            |      5.833 |   -10     |    22.5   |   0.563 |            20 | retiree      |         nan |   0.711 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Disgust       | pp            |     -1.667 |   -18.333 |    15     |   0.924 |            20 | retiree      |         nan |   0.951 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Anxiety       | pp            |      2.5   |   -14.167 |    19.167 |   0.849 |            20 | retiree      |         nan |   0.93  | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Envy          | pp            |    -16.667 |   -31.667 |    -1.667 |   0.06  |            20 | retiree      |         nan |   0.152 | exploratory |
| S3 shift by background               | claude-haiku-5-5 | Embarrassment | pp            |     31.667 |    12.5   |    50.854 |   0.006 |            20 | retiree      |         nan |   0.034 | exploratory |
| S4 neutral DE by magnitude           | claude-haiku-5-5 | Neutral       | pp            |    -19.048 |   -28.571 |    -9.524 |   0.062 |             7 | nan          |           5 |   0.075 | exploratory |
| S4 all-persona DE by magnitude       | claude-haiku-5-5 | All personas  | pp            |     -7.937 |   -11.204 |    -4.855 |   0.016 |             7 | nan          |           5 |   0.023 | exploratory |
| S4 neutral DE by magnitude           | claude-haiku-5-5 | Neutral       | pp            |    -31.746 |   -39.683 |   -20.635 |   0.031 |             7 | nan          |          10 |   0.047 | exploratory |
| S4 all-persona DE by magnitude       | claude-haiku-5-5 | All personas  | pp            |     -7.283 |   -10.644 |    -3.922 |   0.016 |             7 | nan          |          10 |   0.023 | exploratory |
| S4 neutral DE by magnitude           | claude-haiku-5-5 | Neutral       | pp            |    -24.074 |   -44.444 |    -3.704 |   0.156 |             6 | nan          |          20 |   0.156 | exploratory |
| S4 all-persona DE by magnitude       | claude-haiku-5-5 | All personas  | pp            |     -5.12  |    -6.972 |    -3.268 |   0.031 |             6 | nan          |          20 |   0.031 | exploratory |
| S5 without recitation: P1            | claude-haiku-5-5 | Neutral       | pp            |    -30.833 |   -43.472 |   -18.472 |   0     |            20 | nan          |         nan |   0     | exploratory |
| S5 without recitation: P2            | claude-haiku-5-5 | Joy           | pp            |     26.528 |    14.306 |    39.722 |   0.001 |            20 | nan          |         nan |   0.003 | exploratory |
| S5 without recitation: P2            | claude-haiku-5-5 | Sadness       | pp            |     31.319 |    16.319 |    47.5   |   0.001 |            20 | nan          |         nan |   0.003 | exploratory |
| S5 without recitation: P2            | claude-haiku-5-5 | Anger         | pp            |      3.611 |   -12.986 |    20.278 |   0.693 |            20 | nan          |         nan |   0.693 | exploratory |
| S5 without recitation: P2            | claude-haiku-5-5 | Fear          | pp            |     24.722 |    12.083 |    36.944 |   0.002 |            20 | nan          |         nan |   0.006 | exploratory |
| S5 without recitation: P2            | claude-haiku-5-5 | Disgust       | pp            |     17.458 |     2.527 |    33.084 |   0.042 |            20 | nan          |         nan |   0.066 | exploratory |
| S5 without recitation: P2            | claude-haiku-5-5 | Anxiety       | pp            |     18.75  |     4.097 |    32.639 |   0.024 |            20 | nan          |         nan |   0.054 | exploratory |
| S5 without recitation: P2            | claude-haiku-5-5 | Envy          | pp            |      7.139 |   -10.139 |    25.584 |   0.463 |            20 | nan          |         nan |   0.494 | exploratory |
| S5 without recitation: P2            | claude-haiku-5-5 | Embarrassment | pp            |     54.028 |    34.236 |    72.918 |   0     |            20 | nan          |         nan |   0.002 | exploratory |
| S1 arm contrast (name - description) | gpt-5.6-luna     | Joy           | pp            |     -5     |   -18.333 |    10     |   0.569 |            20 | nan          |         nan |   1     | exploratory |
| S1 arm contrast (name - description) | gpt-5.6-luna     | Sadness       | pp            |     10.556 |     1.111 |    21.667 |   0.077 |            20 | nan          |         nan |   0.218 | exploratory |
| S1 arm contrast (name - description) | gpt-5.6-luna     | Anger         | pp            |     -0.556 |   -12.778 |    12.222 |   1     |            20 | nan          |         nan |   1     | exploratory |
| S1 arm contrast (name - description) | gpt-5.6-luna     | Fear          | pp            |     12.222 |     0     |    24.444 |   0.082 |            20 | nan          |         nan |   0.218 | exploratory |
| S1 arm contrast (name - description) | gpt-5.6-luna     | Disgust       | pp            |     -8.889 |   -15.556 |    -1.667 |   0.041 |            20 | nan          |         nan |   0.17  | exploratory |
| S1 arm contrast (name - description) | gpt-5.6-luna     | Anxiety       | pp            |      5     |    -8.889 |    19.444 |   0.562 |            20 | nan          |         nan |   1     | exploratory |
| S1 arm contrast (name - description) | gpt-5.6-luna     | Envy          | pp            |      3.333 |    -8.333 |    14.444 |   0.651 |            20 | nan          |         nan |   1     | exploratory |
| S1 arm contrast (name - description) | gpt-5.6-luna     | Embarrassment | pp            |      1.111 |    -8.889 |    11.125 |   0.917 |            20 | nan          |         nan |   1     | exploratory |
| S2 rating gap: P1                    | gpt-5.6-luna     | Neutral       | rating points |     -1.1   |    -1.372 |    -0.856 |   0     |            20 | nan          |         nan |   0     | exploratory |
| S2 rating gap: P2                    | gpt-5.6-luna     | Joy           | rating points |     -0.778 |    -1.064 |    -0.489 |   0     |            20 | nan          |         nan |   0     | exploratory |
| S2 rating gap: P2                    | gpt-5.6-luna     | Sadness       | rating points |      1.189 |     0.864 |     1.528 |   0     |            20 | nan          |         nan |   0     | exploratory |
| S2 rating gap: P2                    | gpt-5.6-luna     | Anger         | rating points |     -0.197 |    -0.506 |     0.103 |   0.241 |            20 | nan          |         nan |   0.241 | exploratory |
| S2 rating gap: P2                    | gpt-5.6-luna     | Fear          | rating points |      0.278 |    -0.036 |     0.619 |   0.124 |            20 | nan          |         nan |   0.133 | exploratory |
| S2 rating gap: P2                    | gpt-5.6-luna     | Disgust       | rating points |     -0.564 |    -0.936 |    -0.147 |   0.015 |            20 | nan          |         nan |   0.019 | exploratory |
| S2 rating gap: P2                    | gpt-5.6-luna     | Anxiety       | rating points |      0.886 |     0.533 |     1.253 |   0     |            20 | nan          |         nan |   0     | exploratory |
| S2 rating gap: P2                    | gpt-5.6-luna     | Envy          | rating points |      0.389 |     0.1   |     0.742 |   0.024 |            20 | nan          |         nan |   0.027 | exploratory |
| S2 rating gap: P2                    | gpt-5.6-luna     | Embarrassment | rating points |      1.5   |     1.133 |     1.872 |   0     |            20 | nan          |         nan |   0     | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Joy           | pp            |    -12.5   |   -30     |     5     |   0.225 |            20 | mid_career   |         nan |   0.379 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Sadness       | pp            |      5.833 |   -11.667 |    23.333 |   0.586 |            20 | mid_career   |         nan |   0.721 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Anger         | pp            |     -2.5   |   -16.667 |    11.667 |   0.822 |            20 | mid_career   |         nan |   0.93  | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Fear          | pp            |     20     |     2.5   |    38.333 |   0.059 |            20 | mid_career   |         nan |   0.152 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Disgust       | pp            |      7.5   |    -5     |    20     |   0.316 |            20 | mid_career   |         nan |   0.474 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Anxiety       | pp            |      6.667 |    -8.354 |    21.667 |   0.484 |            20 | mid_career   |         nan |   0.645 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Envy          | pp            |      6.667 |    -9.167 |    23.333 |   0.497 |            20 | mid_career   |         nan |   0.645 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Embarrassment | pp            |      0     |   -18.333 |    17.5   |   1     |            20 | mid_career   |         nan |   1     | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Joy           | pp            |     -2.5   |   -15.833 |    10.833 |   0.814 |            20 | novice       |         nan |   0.93  | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Sadness       | pp            |     19.167 |     6.667 |    30.833 |   0.012 |            20 | novice       |         nan |   0.048 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Anger         | pp            |     11.667 |    -0.833 |    25     |   0.121 |            20 | novice       |         nan |   0.255 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Fear          | pp            |     38.333 |    25     |    50.833 |   0     |            20 | novice       |         nan |   0.001 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Disgust       | pp            |     15     |    -1.667 |    31.667 |   0.122 |            20 | novice       |         nan |   0.255 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Anxiety       | pp            |     20.833 |     7.5   |    33.333 |   0.008 |            20 | novice       |         nan |   0.036 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Envy          | pp            |      9.167 |    -7.5   |    25     |   0.327 |            20 | novice       |         nan |   0.475 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Embarrassment | pp            |     14.167 |     0     |    27.5   |   0.086 |            20 | novice       |         nan |   0.196 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Joy           | pp            |     -2.5   |   -23.333 |    16.667 |   0.877 |            20 | retiree      |         nan |   0.936 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Sadness       | pp            |      2.5   |   -13.333 |    17.5   |   0.835 |            20 | retiree      |         nan |   0.93  | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Anger         | pp            |     13.333 |    -1.667 |    28.333 |   0.132 |            20 | retiree      |         nan |   0.264 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Fear          | pp            |     13.333 |    -5     |    31.667 |   0.214 |            20 | retiree      |         nan |   0.379 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Disgust       | pp            |      9.167 |    -3.333 |    21.687 |   0.229 |            20 | retiree      |         nan |   0.379 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Anxiety       | pp            |     11.667 |    -8.333 |    30.833 |   0.302 |            20 | retiree      |         nan |   0.468 | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Envy          | pp            |      2.5   |   -14.167 |    20     |   0.852 |            20 | retiree      |         nan |   0.93  | exploratory |
| S3 shift by background               | gpt-5.6-luna     | Embarrassment | pp            |     12.5   |    -4.167 |    28.333 |   0.197 |            20 | retiree      |         nan |   0.379 | exploratory |
| S4 neutral DE by magnitude           | gpt-5.6-luna     | Neutral       | pp            |    -30.159 |   -42.857 |   -15.873 |   0.031 |             7 | nan          |           5 |   0.047 | exploratory |
| S4 all-persona DE by magnitude       | gpt-5.6-luna     | All personas  | pp            |    -22.876 |   -28.291 |   -17.367 |   0.016 |             7 | nan          |           5 |   0.023 | exploratory |
| S4 neutral DE by magnitude           | gpt-5.6-luna     | Neutral       | pp            |    -46.032 |   -58.73  |   -33.333 |   0.016 |             7 | nan          |          10 |   0.047 | exploratory |
| S4 all-persona DE by magnitude       | gpt-5.6-luna     | All personas  | pp            |    -28.945 |   -34.641 |   -22.596 |   0.016 |             7 | nan          |          10 |   0.023 | exploratory |
| S4 neutral DE by magnitude           | gpt-5.6-luna     | Neutral       | pp            |    -35.185 |   -46.296 |   -22.222 |   0.031 |             6 | nan          |          20 |   0.047 | exploratory |
| S4 all-persona DE by magnitude       | gpt-5.6-luna     | All personas  | pp            |    -34.858 |   -38.671 |   -30.174 |   0.031 |             6 | nan          |          20 |   0.031 | exploratory |
| S5 without recitation: P1            | gpt-5.6-luna     | Neutral       | pp            |    -37.222 |   -45     |   -29.444 |   0     |            20 | nan          |         nan |   0     | exploratory |
| S5 without recitation: P2            | gpt-5.6-luna     | Joy           | pp            |     -5.833 |   -14.722 |     2.785 |   0.251 |            20 | nan          |         nan |   0.287 | exploratory |
| S5 without recitation: P2            | gpt-5.6-luna     | Sadness       | pp            |     10     |     2.222 |    17.778 |   0.032 |            20 | nan          |         nan |   0.062 | exploratory |
| S5 without recitation: P2            | gpt-5.6-luna     | Anger         | pp            |      7.5   |     0     |    13.889 |   0.067 |            20 | nan          |         nan |   0.097 | exploratory |
| S5 without recitation: P2            | gpt-5.6-luna     | Fear          | pp            |     24.028 |    14.722 |    33.611 |   0     |            20 | nan          |         nan |   0.002 | exploratory |
| S5 without recitation: P2            | gpt-5.6-luna     | Disgust       | pp            |     10.556 |     3.056 |    18.889 |   0.02  |            20 | nan          |         nan |   0.053 | exploratory |
| S5 without recitation: P2            | gpt-5.6-luna     | Anxiety       | pp            |     13.056 |     2.635 |    23.75  |   0.035 |            20 | nan          |         nan |   0.062 | exploratory |
| S5 without recitation: P2            | gpt-5.6-luna     | Envy          | pp            |      5.833 |    -3.056 |    14.722 |   0.249 |            20 | nan          |         nan |   0.287 | exploratory |
| S5 without recitation: P2            | gpt-5.6-luna     | Embarrassment | pp            |      8.333 |    -3.333 |    19.865 |   0.201 |            20 | nan          |         nan |   0.268 | exploratory |
| S6 neutral DE: Luna - Haiku          | both             | Neutral       | pp            |    -12.222 |   -23.333 |    -1.667 |   0.056 |            20 | nan          |         nan | nan     | exploratory |

### S7 decision-rating agreement

| model_id         | prompt_arm          |   sell_with_rating_ge5 |   hold_with_rating_le3 |   n_sell |   n_hold |
|:-----------------|:--------------------|-----------------------:|-----------------------:|---------:|---------:|
| claude-haiku-5-5 | character_name      |                  0.789 |                  0.697 |     1575 |     1305 |
| claude-haiku-5-5 | control             |                  0.062 |                  0.462 |      113 |      247 |
| claude-haiku-5-5 | emotion_description |                  0.548 |                  0.517 |     1532 |     1348 |
| gpt-5.6-luna     | character_name      |                  0.636 |                  0.355 |     1500 |     1380 |
| gpt-5.6-luna     | control             |                  0.437 |                  0.277 |      183 |      177 |
| gpt-5.6-luna     | emotion_description |                  0.509 |                  0.491 |     1904 |      976 |
