import unittest
from concurrent.futures import ThreadPoolExecutor
from taudrive.runtime.guardian import Guardian, ControlResult, Cycle, Evidence, authorize


class GuardianTests(unittest.TestCase):
    def setUp(self):
        self.guardian = Guardian('run-test', 'episode-test')
        self.primary = ControlResult(7, 'main', (0.3, 0.1, 0.0), 140, True)
        self.backup = ControlResult(7, 'backup', (0.0, 0.0, 0.5), 145, True)

    def decide(self, **changes):
        args = dict(cycle=1, generation=7, opened_ns=100, now_ns=150, deadline_ns=160, expires_ns=200, reference='main', evidence_valid=True, primary=self.primary, alternative=self.backup, alternative_reference='backup')
        args.update(changes)
        return self.guardian.decide(**args)

    def test_primary_and_expiration(self):
        decision = self.decide()
        self.assertEqual(decision.source, 'primary')
        self.assertEqual(decision.command, self.primary.command)
        self.assertFalse(decision.valid_at(149))
        self.assertTrue(decision.valid_at(150))
        self.assertTrue(decision.valid_at(199))
        self.assertFalse(decision.valid_at(200))

    def test_stalled_solver_and_late_success(self):
        initial = self.decide(primary=None, now_ns=160)
        self.assertEqual(initial.source, 'alternative')
        self.assertEqual(initial.reason, 'missing')
        late = ControlResult(7, 'main', self.primary.command, 170, True)
        repeated = self.decide(primary=late, now_ns=175)
        self.assertIs(initial, repeated)
        self.assertEqual(repeated.command, self.backup.command)
        self.assertEqual(self.guardian.events[-1]['reason'], 'already_finalized')

    def test_wrong_generation(self):
        wrong = ControlResult(6, 'main', self.primary.command, 140, True)
        decision = self.decide(primary=wrong)
        self.assertEqual(decision.source, 'alternative')
        self.assertEqual(decision.reason, 'wrong_generation')

    def test_late_primary(self):
        late = ControlResult(7, 'main', self.primary.command, 161, True)
        decision = self.decide(primary=late, now_ns=165)
        self.assertEqual(decision.source, 'alternative')
        self.assertEqual(decision.reason, 'late')

    def test_fail_closed(self):
        for index, changes in enumerate((dict(evidence_valid=False), dict(now_ns=200), dict(primary=None, alternative=None)), 1):
            with self.subTest(changes=changes):
                self.guardian = Guardian('run-test', str(index))
                decision = self.decide(**changes)
                self.assertIsNone(decision.token)
                self.assertIsNone(decision.command)
                self.assertFalse(decision.valid_at(150))

    def test_invalid_commands(self):
        for index, command in enumerate(((0.2, 0, 0.2), (0, float('nan'), 0), (0, 1.1, 0), (-0.1, 0, 0), (True, 0, 0), (0, 0)), 1):
            with self.subTest(command=command):
                bad = ControlResult(7, 'main', command, 140, True)
                decision = self.decide(cycle=index, primary=bad, alternative=None)
                self.assertIsNone(decision.token)
                self.assertEqual(decision.reason, 'invalid_command')

    def assert_single_authorization(self, decisions):
        self.assertEqual(len(decisions), 32)
        self.assertTrue(all(d is decisions[0] for d in decisions))
        self.assertIsNotNone(decisions[0].token)
        self.assertEqual(sum(event.get('token') is not None for event in self.guardian.events), 1)

    def test_repeated_finalization(self):
        decisions = [self.decide(primary=self.primary if i % 2 else None) for i in range(32)]
        self.assert_single_authorization(decisions)
        self.assertEqual(decisions[0].source, 'alternative')

    def test_concurrent_finalization(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            try:
                futures = [pool.submit(self.decide, primary=self.primary if i % 2 else None) for i in range(32)]
            except RuntimeError as exc:
                if str(exc) == "can't start new thread":
                    self.skipTest('Yalıtılmış ortamda iş parçacığı başlatılamadı. Eşzamanlılık doğrulanmadı.')
                raise
            decisions = [future.result() for future in futures]
        self.assert_single_authorization(decisions)

    def test_clock_regression_and_stale_cycle(self):
        self.decide(cycle=2)
        with self.assertRaises(ValueError):
            self.decide(cycle=1)
        with self.assertRaises(ValueError):
            self.decide(cycle=3, now_ns=149)



    def test_authorize_alternative_is_final(self):
        cycle = Cycle(self.guardian, 1, 7, 100, 160, 200, 'main', 'backup')
        output = authorize(cycle, None, 161, Evidence(True, self.backup))
        self.assertEqual(output.source, 'alternative')
        self.assertIs(authorize(cycle, self.primary, 162, Evidence(True)), output)
        self.assertFalse(output.valid_at(200))

    def test_authorize_rejects_wrong_generation(self):
        cycle = Cycle(self.guardian, 1, 8, 100, 160, 200, 'main')
        rejected = authorize(cycle, self.primary, 150, Evidence(True))
        self.assertIsNone(rejected.token)
        self.assertEqual(rejected.reason, 'wrong_generation')

    def test_authorize_missing_evidence(self):
        cycle = Cycle(self.guardian, 1, 7, 100, 160, 200, 'main')
        self.assertIsNone(authorize(cycle, self.primary, 150, None).token)


if __name__ == '__main__':
    unittest.main()
