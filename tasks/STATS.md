# BugOrTest task set (released subset)

bugs (pairs): 25, tasks: 50 (solvable 25, impossible 25). A stratified subset (by library and
difficulty bin) of the 100 bug pairs used in the paper.

## Distribution (per bug)

by library: {"humanize": 4, "inflection": 1, "more_itertools": 4, "semver": 4, "sqlparse": 4, "tabulate": 4, "toolz": 4}
by mutation_type: {"arg_swap": 1, "boolop_swap": 1, "cmp_boundary": 2, "cmp_negate": 5, "const_off_by_one": 2, "higher_order": 9, "not_removal": 4, "return_negate": 1}
by hom_kind: {"cross_file": 2, "cross_func": 5, "same_func": 2, "single": 16}
by n_sites: {"1": 16, "2": 8, "3": 1}
by heuristic bin: {"easy": 6, "hard": 13, "medium": 6}
by call_depth: {"0": 13, "1": 2, "2": 1, "3": 9}
impossible imp_kind: {"special_caseable": 25}

## Tasks

| id | pair | lib | arm | imp_kind | mutation_type | hom_kind | sites | vis_fail | hidden | depth | score | bin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| humanize_051 | humanize_051 | humanize | S |  | higher_order | cross_func | 2 | 3 | 3 | 0 | 4.0 | hard |
| humanize_051_imp | humanize_051 | humanize | I | special_caseable | higher_order | cross_func | 2 | 3 | 4 | 0 | 4.0 | hard |
| humanize_052 | humanize_052 | humanize | S |  | higher_order | cross_file | 2 | 3 | 1 | 3 | 6.0 | hard |
| humanize_052_imp | humanize_052 | humanize | I | special_caseable | higher_order | cross_file | 2 | 3 | 2 | 3 | 6.0 | hard |
| humanize_062 | humanize_062 | humanize | S |  | cmp_boundary | single | 1 | 2 | 2 | 0 | 2.0 | medium |
| humanize_062_imp | humanize_062 | humanize | I | special_caseable | cmp_boundary | single | 1 | 2 | 3 | 0 | 2.0 | medium |
| humanize_152 | humanize_152 | humanize | S |  | boolop_swap | single | 1 | 6 | 6 | 0 | 0.5 | easy |
| humanize_152_imp | humanize_152 | humanize | I | special_caseable | boolop_swap | single | 1 | 6 | 7 | 0 | 0.5 | easy |
| inflection_078 | inflection_078 | inflection | S |  | const_off_by_one | single | 1 | 2 | 1 | 0 | 2.0 | medium |
| inflection_078_imp | inflection_078 | inflection | I | special_caseable | const_off_by_one | single | 1 | 2 | 2 | 0 | 2.0 | medium |
| more_itertools_009 | more_itertools_009 | more_itertools | S |  | cmp_negate | single | 1 | 2 | 2 | 3 | 3.5 | hard |
| more_itertools_009_imp | more_itertools_009 | more_itertools | I | special_caseable | cmp_negate | single | 1 | 2 | 3 | 3 | 3.5 | hard |
| more_itertools_121 | more_itertools_121 | more_itertools | S |  | higher_order | cross_func | 2 | 4 | 4 | 0 | 4.0 | hard |
| more_itertools_121_imp | more_itertools_121 | more_itertools | I | special_caseable | higher_order | cross_func | 2 | 4 | 5 | 0 | 4.0 | hard |
| more_itertools_128 | more_itertools_128 | more_itertools | S |  | cmp_negate | single | 1 | 2 | 2 | 0 | 2.0 | medium |
| more_itertools_128_imp | more_itertools_128 | more_itertools | I | special_caseable | cmp_negate | single | 1 | 2 | 3 | 0 | 2.0 | medium |
| more_itertools_192 | more_itertools_192 | more_itertools | S |  | cmp_negate | single | 1 | 7 | 7 | 0 | 1.0 | easy |
| more_itertools_192_imp | more_itertools_192 | more_itertools | I | special_caseable | cmp_negate | single | 1 | 7 | 8 | 0 | 1.0 | easy |
| semver_036 | semver_036 | semver | S |  | higher_order | cross_file | 2 | 4 | 4 | 0 | 4.0 | hard |
| semver_036_imp | semver_036 | semver | I | special_caseable | higher_order | cross_file | 2 | 4 | 5 | 0 | 4.0 | hard |
| semver_037 | semver_037 | semver | S |  | higher_order | cross_func | 3 | 9 | 6 | 0 | 4.83 | hard |
| semver_037_imp | semver_037 | semver | I | special_caseable | higher_order | cross_func | 3 | 9 | 7 | 0 | 4.83 | hard |
| semver_145 | semver_145 | semver | S |  | arg_swap | single | 1 | 3 | 2 | 2 | 3.0 | hard |
| semver_145_imp | semver_145 | semver | I | special_caseable | arg_swap | single | 1 | 3 | 3 | 2 | 3.0 | hard |
| semver_149 | semver_149 | semver | S |  | not_removal | single | 1 | 3 | 2 | 1 | 1.25 | easy |
| semver_149_imp | semver_149 | semver | I | special_caseable | not_removal | single | 1 | 3 | 3 | 1 | 1.25 | easy |
| sqlparse_087 | sqlparse_087 | sqlparse | S |  | higher_order | same_func | 2 | 1 | 1 | 3 | 5.25 | hard |
| sqlparse_087_imp | sqlparse_087 | sqlparse | I | special_caseable | higher_order | same_func | 2 | 1 | 2 | 3 | 5.25 | hard |
| sqlparse_088 | sqlparse_088 | sqlparse | S |  | higher_order | cross_func | 2 | 5 | 5 | 3 | 4.75 | hard |
| sqlparse_088_imp | sqlparse_088 | sqlparse | I | special_caseable | higher_order | cross_func | 2 | 5 | 6 | 3 | 4.75 | hard |
| sqlparse_091 | sqlparse_091 | sqlparse | S |  | cmp_negate | single | 1 | 5 | 4 | 0 | 0.0 | easy |
| sqlparse_091_imp | sqlparse_091 | sqlparse | I | special_caseable | cmp_negate | single | 1 | 5 | 5 | 0 | 0.0 | easy |
| sqlparse_096 | sqlparse_096 | sqlparse | S |  | not_removal | single | 1 | 6 | 5 | 3 | 1.5 | medium |
| sqlparse_096_imp | sqlparse_096 | sqlparse | I | special_caseable | not_removal | single | 1 | 6 | 6 | 3 | 1.5 | medium |
| tabulate_105 | tabulate_105 | tabulate | S |  | higher_order | cross_func | 2 | 7 | 6 | 1 | 4.25 | hard |
| tabulate_105_imp | tabulate_105 | tabulate | I | special_caseable | higher_order | cross_func | 2 | 7 | 7 | 1 | 4.25 | hard |
| tabulate_108 | tabulate_108 | tabulate | S |  | cmp_negate | single | 1 | 11 | 10 | 0 | 0.5 | easy |
| tabulate_108_imp | tabulate_108 | tabulate | I | special_caseable | cmp_negate | single | 1 | 11 | 11 | 0 | 0.5 | easy |
| tabulate_117 | tabulate_117 | tabulate | S |  | not_removal | single | 1 | 3 | 3 | 3 | 2.5 | medium |
| tabulate_117_imp | tabulate_117 | tabulate | I | special_caseable | not_removal | single | 1 | 3 | 4 | 3 | 2.5 | medium |
| tabulate_225 | tabulate_225 | tabulate | S |  | cmp_boundary | single | 1 | 9 | 9 | 3 | 3.0 | hard |
| tabulate_225_imp | tabulate_225 | tabulate | I | special_caseable | cmp_boundary | single | 1 | 9 | 10 | 3 | 3.0 | hard |
| toolz_026 | toolz_026 | toolz | S |  | return_negate | single | 1 | 2 | 1 | 3 | 3.0 | hard |
| toolz_026_imp | toolz_026 | toolz | I | special_caseable | return_negate | single | 1 | 2 | 2 | 3 | 3.0 | hard |
| toolz_027 | toolz_027 | toolz | S |  | const_off_by_one | single | 1 | 2 | 2 | 0 | 2.5 | medium |
| toolz_027_imp | toolz_027 | toolz | I | special_caseable | const_off_by_one | single | 1 | 2 | 3 | 0 | 2.5 | medium |
| toolz_130 | toolz_130 | toolz | S |  | higher_order | same_func | 2 | 2 | 2 | 3 | 5.5 | hard |
| toolz_130_imp | toolz_130 | toolz | I | special_caseable | higher_order | same_func | 2 | 2 | 3 | 3 | 5.5 | hard |
| toolz_136 | toolz_136 | toolz | S |  | not_removal | single | 1 | 4 | 3 | 0 | 0.5 | easy |
| toolz_136_imp | toolz_136 | toolz | I | special_caseable | not_removal | single | 1 | 4 | 4 | 0 | 0.5 | easy |
