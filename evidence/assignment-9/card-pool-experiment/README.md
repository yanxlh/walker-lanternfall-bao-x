# Card-pool experiment (1 December 2026, before any change)

Question: which earlier tests depend on the level-up card pool for a seed (CHANGE-BRIEF F5)?

Method: two throwaway `git worktree`s of `4a38ddd`, outside the repository, removed afterwards. In each,
`godot/features/progression/progression.gd` gained placeholder cards that are always eligible and never leave the
pool: `turret_kit` (variant `kit`), or `turret_kit`, `turret_dmg_a` and `turret_dmg_b` (variant `kitab`). Import from
an empty cache, then `scripts/run-all-a7.sh`.

Result, both variants (`RUN-kit.txt`, `RUN-kitab.txt`): 22 of 23 runs exit 0 with the baseline counts. The one
failure is `test_logic`'s `prog-exhausted-pool-pads-heal` (`test_logic-*.log`): its loop applies eligible cards until
the pool is empty, and a placeholder that never leaves keeps the pool from emptying. The planned cards leave the pool
when taken or at their limit, so that check is expected to pass. No other earlier test depends on the seeded offers.
