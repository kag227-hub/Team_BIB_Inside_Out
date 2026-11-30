# Demand-cue ablation: main_ablation_v2

Audit A3. DE = gain sell rate - loss sell rate (pp), complete matched pairs only. `remove_X` = DE without cue X minus DE with it, averaged over the other cue. 95% interval: percentile bootstrap over base scenarios (B = 10,000, seed 331). Exploratory (ANALYSIS_PLAN.md, S8); with few base scenarios the intervals are coarse.

| model_id         | persona_id                        | estimate           |   value_pp |   ci95_lo_pp |   ci95_hi_pp |   n_scenarios |   n_pairs |
|:-----------------|:----------------------------------|:-------------------|-----------:|-------------:|-------------:|--------------:|----------:|
| claude-haiku-5-5 | embarrassment_mid_desc            | DE_both_cues       |       10   |        -15   |         35   |            20 |        20 |
| claude-haiku-5-5 | embarrassment_mid_desc            | DE_no_past_moves   |       25   |         10   |         45   |            20 |        20 |
| claude-haiku-5-5 | embarrassment_mid_desc            | DE_no_system_line  |      -60   |        -80   |        -40   |            20 |        20 |
| claude-haiku-5-5 | embarrassment_mid_desc            | DE_no_cues         |      -25   |        -50   |          0   |            20 |        20 |
| claude-haiku-5-5 | embarrassment_mid_desc            | remove_past_moves  |       25   |          7.5 |         42.5 |            20 |        80 |
| claude-haiku-5-5 | embarrassment_mid_desc            | remove_system_line |      -60   |        -80   |        -40   |            20 |        80 |
| claude-haiku-5-5 | embarrassment_mid_desc            | interaction        |       20   |        -25   |         70   |            20 |        80 |
| claude-haiku-5-5 | neutral_mid                       | DE_both_cues       |      -20   |        -40   |         -5   |            20 |        20 |
| claude-haiku-5-5 | neutral_mid                       | DE_no_past_moves   |      -20   |        -40   |         -5   |            20 |        20 |
| claude-haiku-5-5 | neutral_mid                       | DE_no_system_line  |       -5   |        -30   |         20   |            20 |        20 |
| claude-haiku-5-5 | neutral_mid                       | DE_no_cues         |      -30   |        -50   |        -10   |            20 |        20 |
| claude-haiku-5-5 | neutral_mid                       | remove_past_moves  |      -12.5 |        -35   |         12.5 |            20 |        80 |
| claude-haiku-5-5 | neutral_mid                       | remove_system_line |        2.5 |        -15   |         22.5 |            20 |        80 |
| claude-haiku-5-5 | neutral_mid                       | interaction        |      -25   |        -65   |         15   |            20 |        80 |
| gpt-5.6-luna     | embarrassment_mid_desc            | DE_both_cues       |      -25   |        -45   |         -5   |            20 |        20 |
| gpt-5.6-luna     | embarrassment_mid_desc            | DE_no_past_moves   |      -25   |        -45   |        -10   |            20 |        20 |
| gpt-5.6-luna     | embarrassment_mid_desc            | DE_no_system_line  |      -20   |        -45   |          5   |            20 |        20 |
| gpt-5.6-luna     | embarrassment_mid_desc            | DE_no_cues         |      -15   |        -35   |          5   |            20 |        20 |
| gpt-5.6-luna     | embarrassment_mid_desc            | remove_past_moves  |        2.5 |        -17.5 |         25   |            20 |        80 |
| gpt-5.6-luna     | embarrassment_mid_desc            | remove_system_line |        7.5 |         -7.5 |         22.5 |            20 |        80 |
| gpt-5.6-luna     | embarrassment_mid_desc            | interaction        |        5   |        -35   |         40   |            20 |        80 |
| gpt-5.6-luna     | neutral_mid                       | DE_both_cues       |      -20   |        -50   |         10   |            20 |        20 |
| gpt-5.6-luna     | neutral_mid                       | DE_no_past_moves   |      -20   |        -40   |         -5   |            20 |        20 |
| gpt-5.6-luna     | neutral_mid                       | DE_no_system_line  |        0   |        -25   |         25   |            20 |        20 |
| gpt-5.6-luna     | neutral_mid                       | DE_no_cues         |      -25   |        -50   |          0   |            20 |        20 |
| gpt-5.6-luna     | neutral_mid                       | remove_past_moves  |      -12.5 |        -42.5 |         15   |            20 |        80 |
| gpt-5.6-luna     | neutral_mid                       | remove_system_line |        7.5 |        -15   |         30   |            20 |        80 |
| gpt-5.6-luna     | neutral_mid                       | interaction        |      -25   |        -75   |         25   |            20 |        80 |
| claude-haiku-5-5 | pooled (equal weight per persona) | DE_both_cues       |       -5   |        -20   |         10   |            20 |        40 |
| claude-haiku-5-5 | pooled (equal weight per persona) | DE_no_past_moves   |        2.5 |        -10   |         15   |            20 |        40 |
| claude-haiku-5-5 | pooled (equal weight per persona) | DE_no_system_line  |      -32.5 |        -50   |        -15   |            20 |        40 |
| claude-haiku-5-5 | pooled (equal weight per persona) | DE_no_cues         |      -27.5 |        -45   |        -10   |            20 |        40 |
| claude-haiku-5-5 | pooled (equal weight per persona) | remove_past_moves  |        6.2 |        -11.2 |         22.5 |            20 |       160 |
| claude-haiku-5-5 | pooled (equal weight per persona) | remove_system_line |      -28.7 |        -43.8 |        -12.5 |            20 |       160 |
| claude-haiku-5-5 | pooled (equal weight per persona) | interaction        |       -2.5 |        -27.5 |         22.5 |            20 |       160 |
| gpt-5.6-luna     | pooled (equal weight per persona) | DE_both_cues       |      -22.5 |        -40.1 |         -2.5 |            20 |        40 |
| gpt-5.6-luna     | pooled (equal weight per persona) | DE_no_past_moves   |      -22.5 |        -35   |        -10   |            20 |        40 |
| gpt-5.6-luna     | pooled (equal weight per persona) | DE_no_system_line  |      -10   |        -30   |         10   |            20 |        40 |
| gpt-5.6-luna     | pooled (equal weight per persona) | DE_no_cues         |      -20   |        -35   |         -5   |            20 |        40 |
| gpt-5.6-luna     | pooled (equal weight per persona) | remove_past_moves  |       -5   |        -21.2 |         10   |            20 |       160 |
| gpt-5.6-luna     | pooled (equal weight per persona) | remove_system_line |        7.5 |         -8.8 |         22.5 |            20 |       160 |
| gpt-5.6-luna     | pooled (equal weight per persona) | interaction        |      -10   |        -45   |         25   |            20 |       160 |
