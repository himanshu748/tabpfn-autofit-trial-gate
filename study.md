# How close was each trial to rejection?

Negative values fail the check. A 6 percentage point gain, at most 0.1 point AUC loss and an 8 second cap must all hold. The rejected 12-estimator run has no scores. A passing result still requires a new test set.

| Trial | Gain margin (pp) | AUC margin (pp) | Time left (s) | Gate |
|---|---|---|---|---|
| balance_probs | 0.1631 | 0.1 | 3.2 | Retest |
| numeric_interactions_balanced | -0.1257 | 0.1357 | 3.13 | Block |
| frequency_balanced | -0.2391 | 0.0102 | 3.11 | Block |
| drop_ids_balanced | -0.7803 | 0.0244 | -6.52 | Block |

[Try the interactive demo](https://himanshu748.github.io/tabpfn-workshop/gate/) · [Reproduce the comparison](https://github.com/himanshu748/tabpfn-workshop/blob/main/STUDIES.md)
