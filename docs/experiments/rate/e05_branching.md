# Experiment 05: branching (`e05_branching.py`)

Paths A B D and A C D are trained for 40 trials in a given order, then A is cued 10 times in each
of 20 systems with learning off.

- **Cause of the earlier failure.** A branch point used to split its learned drive between its
  successors, so a cue on A gave only `A`. That control still gives `A` in every cue. With relative
  drive (the most frequent successor gets the unit's whole learned drive, the others a share) the
  chain continues in every cue. Doubling the gain with split drive also continues it, which
  supports the same cause.
- **The choice is fixed by training.** At 1:1 the path trained last wins in every cue. At 3:1 and
  9:1 the more frequent path wins in every cue, even though the other path came last.
- **No distribution over paths.** No system ever took both paths in 10 cues. Noise of 0.15 doesn't
  change this. So a 3:1 training history gives 100% of one path, not 75%.
- **Steering works through inhibitory weights, with limits.** At 1:1, suppressing C (weight 1.5)
  or protecting B (weight 0) gives `A B D`, and suppressing both (weight 3) stops at `A`. At 3:1,
  protecting C gives `A C D`. At 9:1 protecting C isn't enough (`A B D`), and also suppressing B
  stops at `A`. So a strong habit can be blocked but not redirected. Here the weights are set by
  hand. Experiment 07 has goal units set them.
- **The working range of gain is narrow.** With 3:1 training and C protected, gain 1.5 gives
  `A B D` in 66% of cues and `A` in 34%, gain 2.0 and 2.5 give `A C D` in all, and gain 3.0 merges
  the steps (`AB D` in all).
