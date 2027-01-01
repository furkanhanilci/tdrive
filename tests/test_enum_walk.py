"""Every rival fills the same six fields, one allowed value each, whatever its tokenizer does."""
from intent_json import SCHEMA, parse
from offline_vlm import Walk


def chars(s):
    return [ord(c) for c in s]


def test_any_choice_gives_a_valid_answer():
    for pick in (min, max):
        walk, out = Walk(chars, 0), []
        while (allowed := walk.allowed(out)) != [0]:
            out.append(pick(allowed))
        assert set(parse(''.join(map(chr, out)))) == set(SCHEMA)


def test_the_model_chooses_only_where_values_differ():
    walk = Walk(chars, 0)
    start = chars('{"event":"')
    assert walk.allowed([]) == [ord('{')] and set(walk.allowed(start)) == {ord(v[0]) for v in SCHEMA['event']}
    assert set(walk.allowed(start+chars('c'))) == {ord('l'), ord('r')}        # clear, crossing
    assert walk.allowed(start+chars('cl')) == [ord('e')]
