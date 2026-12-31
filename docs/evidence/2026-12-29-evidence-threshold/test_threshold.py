"""Run: python3 docs/evidence/2026-12-29-evidence-threshold/test_threshold.py"""
import unittest

import threshold as t


class PValue(unittest.TestCase):
    def test_known_values(self):
        for a, n, b, m, p in ((5, 5, 0, 5, .008), (5, 5, 1, 5, .048), (4, 5, 0, 5, .048), (5, 5, 2, 5, .17),
                              (5, 5, 0, 1, .17), (5, 5, 0, 2, .048)):
            self.assertAlmostEqual(t.p_value(a, n, b, m), p, delta=.005 if p > .1 else .0005, msg=(a, n, b, m))

    def test_fisher_tea_tasting(self):
        # Fisher's own example: 3 of 4 cups against 1 of 4, two-sided p = 0.486 (34/70).
        self.assertAlmostEqual(t.p_value(3, 4, 1, 4), 34 / 70)

    def test_same_counts_and_symmetry(self):
        self.assertAlmostEqual(t.p_value(3, 5, 3, 5), 1)
        self.assertAlmostEqual(t.p_value(9, 10, 2, 7), t.p_value(2, 7, 9, 10))


class Judged(unittest.TestCase):
    def test_reported_rate(self):
        self.assertEqual(t.judged(.7, (0, 0)), .7)
        self.assertAlmostEqual(t.judged(1, (.1, .3)), .9)
        self.assertAlmostEqual(t.judged(0, (.1, .3)), .3)
        self.assertAlmostEqual(t.judged(.5, (.1, .3)), .6)

    def test_mistakes_hide_a_drop(self):
        see = lambda e: t.looks(t.judged(1, e), t.judged(.5, e), t.chosen())[0]
        self.assertAlmostEqual(see((0, 0)), .94, delta=.006)
        self.assertLess(see(t.JUDGES["Haiku"]), see(t.JUDGES["Sonnet"]))


class Laws(unittest.TestCase):
    def test_law_sums_to_one_and_keeps_the_rate(self):
        for rho in (0, .1, .3):
            law = t.passes_law(20, .7, rho, 4)
            self.assertAlmostEqual(sum(law), 1)
            self.assertAlmostEqual(sum(k * q for k, q in enumerate(law)), 14)

    def test_batches_of_one_run_are_independent(self):
        for x, y in zip(t.passes_law(10, .7, .3, 10), t.passes_law(10, .7)):
            self.assertAlmostEqual(x, y)

    def test_correlation_widens_the_spread(self):
        # Variance of a batch of n runs: n p (1 - p) (1 + (n - 1) rho).
        law = t.passes_law(20, .5, .1, 1)
        self.assertAlmostEqual(sum((k - 10) ** 2 * q for k, q in enumerate(law)), 5 * (1 + 19 * .1))


class Seen(unittest.TestCase):
    def test_first_calculation_of_the_task(self):
        for n, five, one in ((5, .19, .03), (10, .62, .17), (15, .94, .70), (20, .99, .94)):
            self.assertAlmostEqual(t.seen(n, n, 1, .5, .05), five, delta=.006, msg=n)
            self.assertAlmostEqual(t.seen(n, n, 1, .5, .01), one, delta=.006, msg=n)
        self.assertAlmostEqual(t.seen(60, 60, .9, .7, .05), .73, delta=.006)

    def test_false_alarms_stay_under_the_threshold(self):
        for n in (5, 20, 60):
            self.assertLessEqual(t.worst_false_alarm(n, n, .05), .05)

    def test_simulation_of_correlated_batches(self):
        self.assertAlmostEqual(t.seen(20, 20, .5, .5, .05, .1, 1), .20, delta=.015)
        self.assertAlmostEqual(t.seen(20, 20, .5, .5, .05, .1, 4), .05, delta=.015)


class Stages(unittest.TestCase):
    def test_one_stage_is_a_plain_series(self):
        found, runs = t.staged(1, .5, .05, stages=1)
        self.assertAlmostEqual(found, t.seen(5, 5, 1, .5, .05))
        self.assertEqual(runs, 5)

    def test_stops_at_the_first_clear_gap(self):
        self.assertEqual(t.staged(1, 0, .01, stages=3), (1, 5))

    def test_harm_is_seen_as_often_as_help(self):
        for alpha, stages in ((.05, 3), (.01, 4)):
            for x, y in zip(t.staged(.7, 1, alpha, stages), t.staged(1, .7, alpha, stages)):
                self.assertAlmostEqual(x, y)

    def test_later_stages_add_to_the_first(self):
        # Two stages: found at 5, else at 10; runs = 5 + 5 x the chance of going on.
        first = t.seen(5, 5, 1, .5, .05)
        found, runs = t.staged(1, .5, .05, stages=2)
        self.assertGreater(found, first)
        self.assertAlmostEqual(runs, 5 + 5 * (1 - first))


class ChosenProcedure(unittest.TestCase):
    def test_false_alarms(self):
        worst = max(t.looks(p, p, t.chosen())[0] for p in t.RATES)
        self.assertAlmostEqual(worst, .018, delta=.0005)
        # Never more than the two looks added up, whatever their link.
        self.assertLess(worst, t.worst_false_alarm(5, 5, .01) + t.worst_false_alarm(15, 15, .05))

    def test_correlated_runs(self):
        self.assertAlmostEqual(t.looks(.5, .5, t.chosen(), .1)[0], .051, delta=.0005)
        self.assertAlmostEqual(t.looks(.5, .5, t.chosen(), .1, None)[0], .079, delta=.0005)

    def test_one_look_is_a_plain_series(self):
        self.assertAlmostEqual(t.looks(.9, .5, ((15, .05),))[0], t.seen(15, 15, .9, .5, .05))

    def test_only_five_against_none_stops_the_first_look(self):
        stops = {(a, b) for a in range(6) for b in range(a) if t.p_value(a, 5, b, 5) < .01}
        self.assertEqual(stops, {(5, 0)})
        self.assertGreater(t.p_value(5, 5, 0, 5), .01 / 2)  # with two deciding checks, nothing stops it


class Holm(unittest.TestCase):
    def test_corrected_values(self):
        # Smallest times 3, next times 2, last times 1, never below the one before.
        for got, want in zip(t.holm([.01, .04, .03]), (.03, .06, .06)):
            self.assertAlmostEqual(got, want)

    def test_never_above_one(self):
        self.assertEqual(t.holm([.6, .9]), [1, 1])


if __name__ == "__main__":
    unittest.main()
