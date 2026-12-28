import unittest
from dataclasses import replace
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from taudrive.grounding.verify import (
    NS, Evidence, Metadata, Rule, Rules, Snapshot, Status, ground, validate,
)
from taudrive.semantics.claims import ClaimSet, Proposition, Relation, Resolution
from taudrive.semantics.compact import HorizonClaim, HorizonClaims


class GroundingTests(unittest.TestCase):
    def setUp(self):
        self.now = 10 * NS
        self.metadata = Metadata('synthetic', 'test', 'v1', (('atol', 1e-6),))
        self.claim = ClaimSet(
            'frame', self.now, 1, 'request', 'available', None,
            (Proposition('a', 'actor', 'lane', (0, 0)),
             Proposition('r', 'relation', Relation('empty'), (0, 0)),
             Proposition('t', 'time', 0, (0, 0))),
            Resolution((), 'lane'), 'synthetic', 'test', 'v1', (), 'teacher',
        )
        self.empty = Evidence('occupied', 'lane', None, self.now,
                              self.now, 'camera', 'cam-1', False, True)
        self.full = replace(self.empty, family='lidar', source_ref='lidar-1',
                            truth=True)
        self.rules = Rules({'empty': Rule('occupied', NS, absence_when=False)},
                           {'empty': 'lane'}, lambda score: 0.1 + 0.8 * score)

    def snapshot(self, *rows):
        return Snapshot(self.now, rows, self.metadata, 'frame')

    def test_same_empty_lane_claim_has_five_statuses(self):
        cases = (
            ((self.empty,), Status.CONTRADICTED),
            ((self.full,), Status.SUPPORTED),
            ((replace(self.empty, visible=False),), Status.UNKNOWN),
            ((self.empty, self.full), Status.CONFLICT),
            ((replace(self.empty, measured_ns=self.now - NS - 1),), Status.STALE),
        )
        # The label 'empty' is represented as a negated occupancy predicate.
        relation = replace(self.claim.propositions[1],
                           value=Relation('empty', polarity='negated'))
        claim = replace(self.claim, propositions=(self.claim.propositions[0],
                                                 relation, self.claim.propositions[2]))
        expected = (Status.SUPPORTED, Status.CONTRADICTED, Status.UNKNOWN,
                    Status.CONFLICT, Status.STALE)
        for (rows, _), status in zip(cases, expected):
            with self.subTest(status=status):
                result, = ground(claim, self.snapshot(*rows), self.rules)
                self.assertEqual(result.status, status)
                self.assertEqual(result.proposition_refs, ('a', 'r', 't'))
                self.assertEqual(result.evidence, rows)

    def test_compact_future_requires_matching_forecast_and_groups_families(self):
        item = HorizonClaim(1, 'prediction', 'empty', (1.0,), 1.0, 0, None)
        claims = HorizonClaims(self.now, (item,), self.metadata, ('empty',), True)
        forecast = replace(self.full, prediction=True, target_ns=self.now + NS)
        duplicate = replace(forecast, source_ref='lidar-derived')
        opposing = replace(self.empty, prediction=True, target_ns=self.now + NS)
        wrong_lane = replace(forecast, region_id='other')
        observation = replace(forecast, prediction=False)
        result, = ground(claims, self.snapshot(forecast, duplicate, opposing,
                                              wrong_lane, observation), self.rules)
        self.assertEqual(result.status, Status.CONFLICT)
        self.assertEqual(result.support_score, 0.5)
        self.assertEqual(result.confidence, 0.5)
        self.assertEqual(result.evidence, (forecast, duplicate, opposing))
        report = validate(((result, True),), self.metadata)
        self.assertEqual(report.brier, 0.25)
        self.assertEqual(report.ece, 0.5)
        self.assertEqual(report.reliability[0].count, 1)


if __name__ == '__main__':
    unittest.main()
