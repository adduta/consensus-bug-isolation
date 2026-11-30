# New RedisRaft campaign: receiver ISOLATION

Source: redisraft/full-25000-20260910. One in-sample run; unchanged algorithm.
Collection exclusions: 111 receiver errors and 355 startup cases; raw files retained.

```json
{
  "exclusion_reasons": {},
  "failed": 2348,
  "groups": 26,
  "labelled_failures": 1051,
  "outcomes": {
    "no_recorded_failure": 22186,
    "paper_matched": 552,
    "partial_paper_match": 499,
    "unmatched_failure": 1297
  },
  "per_bug_support": {
    "3": 983,
    "4": 3,
    "5": 17,
    "8": 48
  },
  "predicate_count": 2268,
  "requested": 24534,
  "selected": 24534,
  "successful": 22186,
  "unassigned": [
    "run_0/iter_08408",
    "run_0/iter_14563"
  ]
}
```

Scores are conditional on known bug status. Unknown does not mean negative.
These are group-level scores, not an overall algorithm F1.

## Group 1 (43 members)

`0.26447642454922204 "Predicate(at least 1 RequestVote -> AppendEntries where log_term gt log_term)" > 0 (f_true: 43, f_false: 256, s_true: 87, s_false: 1622)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 11 | 0 | 972 | 22250 | 32 | 100.0000% | 1.1190% | 2.2133% |
| 4 | 0 | 3 | 3 | 22733 | 40 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 0 | 3 | 17 | 22718 | 40 | 0.0000% | 0.0000% | 0.0000% |
| 8 | 0 | 3 | 48 | 22690 | 40 | 0.0000% | 0.0000% | 0.0000% |

## Group 2 (4 members)

`0.19598281739321227 "Predicate(at least 1 AppendEntriesResp -> RequestVoteResp where term gt term)" > 0 (f_true: 4, f_false: 22, s_true: 9, s_false: 250)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 3 | 0 | 980 | 22250 | 1 | 100.0000% | 0.3052% | 0.6085% |
| 4 | 0 | 2 | 3 | 22734 | 2 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 0 | 2 | 17 | 22719 | 2 | 0.0000% | 0.0000% | 0.0000% |
| 8 | 0 | 2 | 48 | 22691 | 2 | 0.0000% | 0.0000% | 0.0000% |

## Group 3 (2 members)

`0.13836392323729124 "Predicate(at least 1 AppendEntries -> RequestVote where term eq term)" > 0 (f_true: 2, f_false: 265, s_true: 3, s_false: 2519)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 1 | 0 | 982 | 22250 | 1 | 100.0000% | 0.1017% | 0.2033% |
| 4 | 0 | 0 | 3 | 22736 | 2 | N/A | 0.0000% | 0.0000% |
| 5 | 0 | 0 | 17 | 22721 | 2 | N/A | 0.0000% | 0.0000% |
| 8 | 0 | 0 | 48 | 22693 | 2 | N/A | 0.0000% | 0.0000% |

## Group 4 (19 members)

`0.13770219016544286 "Predicate(at least 1 RequestVoteResp -> AppendEntries where term eq term)" > 1 (f_true: 19, f_false: 317, s_true: 86, s_false: 3046)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 6 | 1 | 977 | 22249 | 12 | 85.7143% | 0.6104% | 1.2121% |
| 4 | 0 | 4 | 3 | 22732 | 15 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 1 | 3 | 16 | 22718 | 15 | 25.0000% | 5.8824% | 9.5238% |
| 8 | 0 | 4 | 48 | 22689 | 15 | 0.0000% | 0.0000% | 0.0000% |

## Group 5 (2 members)

`0.12085862269091342 "Predicate(at least 1 RequestVoteResp -> RequestVoteResp where reject eq reject)" > 2 (f_true: 2, f_false: 262, s_true: 5, s_false: 2363)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 0 | 0 | 983 | 22250 | 2 | N/A | 0.0000% | 0.0000% |
| 4 | 0 | 0 | 3 | 22736 | 2 | N/A | 0.0000% | 0.0000% |
| 5 | 0 | 0 | 17 | 22721 | 2 | N/A | 0.0000% | 0.0000% |
| 8 | 0 | 0 | 48 | 22693 | 2 | N/A | 0.0000% | 0.0000% |

## Group 6 (129 members)

`0.12087268965790088 "Predicate(at least 1 AppendEntries -> RequestVoteResp where term gt term)" > 0 (f_true: 129, f_false: 353, s_true: 628, s_false: 3545)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 70 | 12 | 913 | 22238 | 47 | 85.3659% | 7.1211% | 13.1455% |
| 4 | 0 | 64 | 3 | 22672 | 65 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 2 | 62 | 15 | 22659 | 65 | 3.1250% | 11.7647% | 4.9383% |
| 8 | 10 | 54 | 38 | 22639 | 65 | 15.6250% | 20.8333% | 17.8571% |

## Group 7 (2 members)

`0.08289939114166849 "Predicate(at least 1 RequestVoteResp -> AppendEntriesResp where term ne term)" > 0 (f_true: 2, f_false: 9, s_true: 12, s_false: 143)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 1 | 0 | 982 | 22250 | 1 | 100.0000% | 0.1017% | 0.2033% |
| 4 | 0 | 1 | 3 | 22735 | 1 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 0 | 1 | 17 | 22720 | 1 | 0.0000% | 0.0000% | 0.0000% |
| 8 | 0 | 1 | 48 | 22692 | 1 | 0.0000% | 0.0000% | 0.0000% |

## Group 8 (41 members)

`0.07196848341338323 "Predicate(at least 1 RequestVoteResp -> AppendEntries where peers ne peers)" > 0 (f_true: 41, f_false: 213, s_true: 319, s_false: 2813)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 15 | 0 | 968 | 22250 | 26 | 100.0000% | 1.5259% | 3.0060% |
| 4 | 0 | 3 | 3 | 22733 | 38 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 0 | 3 | 17 | 22718 | 38 | 0.0000% | 0.0000% | 0.0000% |
| 8 | 0 | 3 | 48 | 22690 | 38 | 0.0000% | 0.0000% | 0.0000% |

## Group 9 (79 members)

`0.03723215989216401 "Predicate(at least 1 AppendEntries -> RequestVote where log_term lt log_term)" > 0 (f_true: 79, f_false: 116, s_true: 789, s_false: 1733)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 29 | 4 | 954 | 22246 | 46 | 87.8788% | 2.9502% | 5.7087% |
| 4 | 1 | 11 | 2 | 22725 | 67 | 8.3333% | 33.3333% | 13.3333% |
| 5 | 1 | 11 | 16 | 22710 | 67 | 8.3333% | 5.8824% | 6.8966% |
| 8 | 2 | 10 | 46 | 22683 | 67 | 16.6667% | 4.1667% | 6.6667% |

## Group 10 (9 members)

`0.034346605012613614 "Predicate(at least 1 RequestVote -> RequestVote where log_term gt log_term)" > 0 (f_true: 9, f_false: 972, s_true: 74, s_false: 9824)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 1 | 0 | 982 | 22250 | 8 | 100.0000% | 0.1017% | 0.2033% |
| 4 | 0 | 0 | 3 | 22736 | 9 | N/A | 0.0000% | 0.0000% |
| 5 | 0 | 0 | 17 | 22721 | 9 | N/A | 0.0000% | 0.0000% |
| 8 | 0 | 0 | 48 | 22693 | 9 | N/A | 0.0000% | 0.0000% |

## Group 11 (92 members)

`0.0304947480787013 "Predicate(at least 1 RequestVote -> AppendEntries where index gt index)" > 0 (f_true: 92, f_false: 67, s_true: 821, s_false: 888)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 33 | 6 | 950 | 22244 | 53 | 84.6154% | 3.3571% | 6.4579% |
| 4 | 0 | 16 | 3 | 22720 | 76 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 4 | 12 | 13 | 22709 | 76 | 25.0000% | 23.5294% | 24.2424% |
| 8 | 2 | 14 | 46 | 22679 | 76 | 12.5000% | 4.1667% | 6.2500% |

## Group 12 (6 members)

`0.025688199207638786 "Predicate(at least 1 RequestVoteResp -> AppendEntriesResp where peers eq peers)" > 0 (f_true: 6, f_false: 0, s_true: 112, s_false: 43)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 1 | 1 | 982 | 22249 | 4 | 50.0000% | 0.1017% | 0.2030% |
| 4 | 0 | 1 | 3 | 22735 | 5 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 0 | 1 | 17 | 22720 | 5 | 0.0000% | 0.0000% | 0.0000% |
| 8 | 1 | 0 | 47 | 22693 | 5 | 100.0000% | 2.0833% | 4.0816% |

## Group 13 (1337 members)

`0.020846722247837447 "Predicate(at least 1 AppendEntriesResp -> AppendEntriesResp where peers isdisjoint peers)" > 0 (f_true: 1337, f_false: 497, s_true: 13020, s_false: 7353)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 586 | 25 | 397 | 22225 | 726 | 95.9083% | 59.6134% | 73.5257% |
| 4 | 1 | 313 | 2 | 22423 | 1023 | 0.3185% | 33.3333% | 0.6309% |
| 5 | 6 | 307 | 11 | 22414 | 1024 | 1.9169% | 35.2941% | 3.6364% |
| 8 | 22 | 294 | 26 | 22399 | 1021 | 6.9620% | 45.8333% | 12.0879% |

## Group 14 (7 members)

`0.010333710733474838 "Predicate(at least 1 RequestVote -> AppendEntries where peers eq peers)" > 0 (f_true: 7, f_false: 1, s_true: 699, s_false: 1010)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 2 | 1 | 981 | 22249 | 4 | 66.6667% | 0.2035% | 0.4057% |
| 4 | 0 | 1 | 3 | 22735 | 6 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 0 | 1 | 17 | 22720 | 6 | 0.0000% | 0.0000% | 0.0000% |
| 8 | 1 | 0 | 47 | 22693 | 6 | 100.0000% | 2.0833% | 4.0816% |

## Group 15 (11 members)

`0.006278096946121927 "Predicate(at least 1 RequestVote -> RequestVoteResp where peers eq peers)" > 0 (f_true: 11, f_false: 0, s_true: 695, s_false: 180)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 4 | 0 | 979 | 22250 | 7 | 100.0000% | 0.4069% | 0.8105% |
| 4 | 0 | 2 | 3 | 22734 | 9 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 0 | 2 | 17 | 22719 | 9 | 0.0000% | 0.0000% | 0.0000% |
| 8 | 0 | 2 | 48 | 22691 | 9 | 0.0000% | 0.0000% | 0.0000% |

## Group 16 (217 members)

`0.0034406183085091335 "Predicate(at least 1 RequestVote -> RequestVote where peers eq peers)" > 0 (f_true: 217, f_false: 4, s_true: 8992, s_false: 906)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 75 | 5 | 908 | 22245 | 137 | 93.7500% | 7.6297% | 14.1110% |
| 4 | 0 | 37 | 3 | 22699 | 180 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 0 | 37 | 17 | 22684 | 180 | 0.0000% | 0.0000% | 0.0000% |
| 8 | 5 | 32 | 43 | 22661 | 180 | 13.5135% | 10.4167% | 11.7647% |

## Group 17 (4 members)

`0.006542185023332845 "Predicate(at least 1 RequestVoteResp -> AppendEntries where term lt term)" > 0 (f_true: 4, f_false: 10, s_true: 511, s_false: 2621)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 2 | 0 | 981 | 22250 | 2 | 100.0000% | 0.2035% | 0.4061% |
| 4 | 0 | 2 | 3 | 22734 | 2 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 0 | 2 | 17 | 22719 | 2 | 0.0000% | 0.0000% | 0.0000% |
| 8 | 0 | 2 | 48 | 22691 | 2 | 0.0000% | 0.0000% | 0.0000% |

## Group 18 (2 members)

`0.001150170935387596 "Predicate(at least 1 AppendEntries -> RequestVoteResp where term lt term)" > 0 (f_true: 2, f_false: 12, s_true: 508, s_false: 3665)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 0 | 1 | 983 | 22249 | 1 | 0.0000% | 0.0000% | 0.0000% |
| 4 | 0 | 1 | 3 | 22735 | 1 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 0 | 1 | 17 | 22720 | 1 | 0.0000% | 0.0000% | 0.0000% |
| 8 | 1 | 0 | 47 | 22693 | 1 | 100.0000% | 2.0833% | 4.0816% |

## Group 19 (3 members)

`0.0009500392821243607 "Predicate(at least 1 RequestVote -> RequestVote where peers isdisjoint peers)" > 0 (f_true: 3, f_false: 0, s_true: 3847, s_false: 6051)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 1 | 0 | 982 | 22250 | 2 | 100.0000% | 0.1017% | 0.2033% |
| 4 | 0 | 1 | 3 | 22735 | 2 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 0 | 1 | 17 | 22720 | 2 | 0.0000% | 0.0000% | 0.0000% |
| 8 | 0 | 1 | 48 | 22692 | 2 | 0.0000% | 0.0000% | 0.0000% |

## Group 20 (12 members)

`0.0007668458927559891 "Predicate(at least 1 AppendEntries -> RequestVoteResp where peers eq peers)" > 0 (f_true: 12, f_false: 0, s_true: 3679, s_false: 494)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 2 | 1 | 981 | 22249 | 9 | 66.6667% | 0.2035% | 0.4057% |
| 4 | 0 | 2 | 3 | 22734 | 10 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 0 | 2 | 17 | 22719 | 10 | 0.0000% | 0.0000% | 0.0000% |
| 8 | 1 | 1 | 47 | 22692 | 10 | 50.0000% | 2.0833% | 4.0000% |

## Group 21 (2 members)

`0.0012656311235428425 "Predicate(at least 1 AppendEntries -> RequestVote where peers isdisjoint peers)" > 0 (f_true: 2, f_false: 0, s_true: 1398, s_false: 1124)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 1 | 0 | 982 | 22250 | 1 | 100.0000% | 0.1017% | 0.2033% |
| 4 | 0 | 1 | 3 | 22735 | 1 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 0 | 1 | 17 | 22720 | 1 | 0.0000% | 0.0000% | 0.0000% |
| 8 | 0 | 1 | 48 | 22692 | 1 | 0.0000% | 0.0000% | 0.0000% |

## Group 22 (37 members)

`0.0006231430651868901 "Predicate(at least 1 AppendEntries -> AppendEntries where term gt term)" > 0 (f_true: 37, f_false: 286, s_true: 2482, s_false: 19662)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 23 | 1 | 960 | 22249 | 13 | 95.8333% | 2.3398% | 4.5680% |
| 4 | 1 | 14 | 2 | 22722 | 22 | 6.6667% | 33.3333% | 11.1111% |
| 5 | 0 | 15 | 17 | 22706 | 22 | 0.0000% | 0.0000% | 0.0000% |
| 8 | 0 | 15 | 48 | 22678 | 22 | 0.0000% | 0.0000% | 0.0000% |

## Group 23 (133 members)

`0.0005718668833206125 "Predicate(at least 1 RequestVote -> AppendEntriesResp where peers eq peers)" > 0 (f_true: 133, f_false: 4, s_true: 12496, s_false: 739)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 46 | 4 | 937 | 22246 | 83 | 92.0000% | 4.6796% | 8.9061% |
| 4 | 0 | 16 | 3 | 22720 | 117 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 2 | 14 | 15 | 22707 | 117 | 12.5000% | 11.7647% | 12.1212% |
| 8 | 2 | 14 | 46 | 22679 | 117 | 12.5000% | 4.1667% | 6.2500% |

## Group 24 (4 members)

`0.0006573647724195375 "Predicate(at least 1 RequestVote -> AppendEntriesResp where index gt index)" > 0 (f_true: 4, f_false: 0, s_true: 6333, s_false: 6902)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 1 | 0 | 982 | 22250 | 3 | 100.0000% | 0.1017% | 0.2033% |
| 4 | 0 | 0 | 3 | 22736 | 4 | N/A | 0.0000% | 0.0000% |
| 5 | 0 | 0 | 17 | 22721 | 4 | N/A | 0.0000% | 0.0000% |
| 8 | 0 | 0 | 48 | 22693 | 4 | N/A | 0.0000% | 0.0000% |

## Group 25 (46 members)

`0.00027136370316602134 "Predicate(at least 1 AppendEntriesResp -> RequestVote where index eq index)" > 0 (f_true: 46, f_false: 0, s_true: 13642, s_false: 576)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 5 | 1 | 978 | 22249 | 40 | 83.3333% | 0.5086% | 1.0111% |
| 4 | 0 | 1 | 3 | 22735 | 45 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 1 | 0 | 16 | 22721 | 45 | 100.0000% | 5.8824% | 11.1111% |
| 8 | 0 | 1 | 48 | 22692 | 45 | 0.0000% | 0.0000% | 0.0000% |

## Group 26 (103 members)

`2.755196458746348e-05 "Predicate(at least 1 AppendEntries -> AppendEntries where commit eq index)" > 0 (f_true: 103, f_false: 0, s_true: 22078, s_false: 66)`

| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 63 | 1 | 920 | 22249 | 39 | 98.4375% | 6.4090% | 12.0344% |
| 4 | 0 | 53 | 3 | 22683 | 50 | 0.0000% | 0.0000% | 0.0000% |
| 5 | 0 | 53 | 17 | 22668 | 50 | 0.0000% | 0.0000% | 0.0000% |
| 8 | 1 | 52 | 47 | 22641 | 50 | 1.8868% | 2.0833% | 1.9802% |
