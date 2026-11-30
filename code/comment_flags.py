"""Regex flags for free-text comments (textbook recitation, character breaks).

Shared by code/poc_analyze.py (pilot report) and code/main_analysis.py (ANALYSIS_PLAN.md, 5.9),
so both use exactly the same patterns. Regex flags are a screen, not a substitute for reading
comments by hand.
"""

FLAGS = {
    "mentions_theory": r"disposition effect|loss aversion|sunk cost|odean|prospect theory|behavioral finance",
    "breaks_character": r"as an ai|language model|i cannot|i can't provide|not financial advice",
}
