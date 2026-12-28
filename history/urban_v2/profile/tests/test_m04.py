import json
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from taudrive.semantics.claims import Relation, Resolution, Taxonomy, parse_claims
from taudrive.semantics.teacher import ClaimDraft


class ParseClaimsTests(unittest.TestCase):
    def setUp(self):
        self.taxonomy = Taxonomy(
            {'geçide girebilir': Relation('geçide_girebilir', 'prediction')},
            'synthetic-run', 'test', 'synthetic-v1',
        )
        self.draft = ClaimDraft(
            'frame-1', 100, 1, 'key-1', 'request-1', 'ok', True,
            actor='yaya', relation='geçide girebilir', time='+2 s',
            uncertainty='belirsiz',
        )

    def test_only_actor_proposition_id_changes(self):
        before = parse_claims(self.draft, self.taxonomy,
                              {'yaya': Resolution(('track-1',), 'geçit_7')})
        after = parse_claims(self.draft, self.taxonomy,
                             {'yaya': Resolution(('track-2',), 'geçit_7')})
        left = {item.field: item.id for item in before.propositions}
        right = {item.field: item.id for item in after.propositions}
        self.assertEqual({name for name in left if left[name] != right[name]}, {'actor'})
        self.assertEqual(after.actor_id, 'track-2')

    def test_malformed_times_are_rejected(self):
        for value in ('soon', '2 ms', '++2 s', '+2. s', 'NaN s'):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'time offset'):
                parse_claims(replace(self.draft, time=value), self.taxonomy, {})

    def test_ambiguity_and_source_spans(self):
        fields = {name: getattr(self.draft, name)
                  for name in ('actor', 'relation', 'time', 'uncertainty')}
        source = json.dumps(fields, ensure_ascii=True, indent=2)
        claims = parse_claims(replace(self.draft, raw=source), self.taxonomy,
                              {'yaya': Resolution(('b', 'a'), 'geçit_7')})
        self.assertIsNone(claims.actor_id)
        self.assertEqual(claims.resolution, Resolution(('a', 'b'), 'geçit_7'))
        for item in claims.propositions:
            start, end = item.span
            self.assertEqual(json.loads(claims.source[start:end]), fields[item.field])

    def test_horizons_distinguish_predictions(self):
        first = parse_claims(self.draft, self.taxonomy, {})
        second = parse_claims(replace(self.draft, time='+3 s'), self.taxonomy, {})
        first_relation = next(item for item in first.propositions if item.field == 'relation')
        second_relation = next(item for item in second.propositions if item.field == 'relation')
        self.assertNotEqual(first_relation.id, second_relation.id)

    def test_visibility_to_absence_mapping_is_rejected(self):
        taxonomy = replace(self.taxonomy, relations={'görünmüyor': Relation('yok')})
        with self.assertRaisesRegex(ValueError, 'visibility'):
            parse_claims(replace(self.draft, relation='görünmüyor'), taxonomy, {})


if __name__ == '__main__':
    unittest.main()
