"""The results document shows what is there, says what is missing, and never prints a test on half the drives."""
from ready_report import document, effects, endings


def row(**k):
    return dict(dict(rc=100., contacts={}, red=0, wrong=0., beside=0., ds=100., success=True, why='finished', mean_kmh=20., too_fast=.1, ax_p95=3., jerk_p95=9., km=.5, town='Town06',
                     tight=dict(rc=50., contacts={}, red=0)), **k)


def data(n):
    return dict(rows={a: {f'r{i}': row() for i in range(n)} for a in ('N0', 'N1')}, questions={}, sentences={})


def test_half_a_campaign_is_called_interim_and_shows_no_p_value():
    text = document(data(20))
    assert 'ARA DURUM' in text and '20 / 30' in text and 'p =' not in text
    assert 'K0' not in text.split('## ')[1]


def test_a_finished_question_prints_difference_interval_and_corrected_p():
    q = dict(n=30, mean=-.1, median=0., low=-.2, high=.05, p=.3, p_holm=.9)
    d = dict(data(30), questions=dict(main=dict(Q1=q, Q2=dict(q, mean=-4., low=-9., high=1.)), by_map={}))
    text = document(d)
    assert '-10,0 puan' in text and '[-20,0; +5,0]' in text and '0,90' in text and 'fark gösterilemedi' in text
    assert 'fark var' in document(dict(d, questions=dict(main=dict(Q1=dict(q, p_holm=.01), Q2=q))))


def test_every_drive_has_one_ending():
    rows = {'a': row(), 'b': row(why='collision'), 'c': row(why='stuck'), 'd': row(why='time')}
    assert endings(rows) == dict(finished=1, collision=1, stuck=1, time=1)


def test_success_is_shown_in_points_like_the_score():
    assert effects({'N0-RB success': dict(n=30, mean=.2, low=.1, high=.3, p=.01)}) == [('N0-RB success', 20., 10., 30.)]


def test_the_exploratory_table_says_so_and_uses_only_shared_routes():
    rows = dict(N0={'a': row(idle=40.), 'b': row(idle=2.), 'c': row(idle=50.)}, N1={'a': row(idle=1.), 'b': row(idle=2.)})
    text = document(dict(rows=rows, questions={}, sentences={}))
    part = text.split('## 9. ')[1]
    assert 'Keşif' in part and 'ön kayıtta yok' in part and '2 ortak rota' in part
    assert '| N0 · Sayı, sessiz | 21,0 s | 1 |' in part and '| N1 · Sayı, açıklamalı | 1,5 s | 0 |' in part


def test_the_exploratory_difference_is_paired_and_marked_as_uncorrected():
    rows = {a: {f'r{i}': row(idle=v+i % 3) for i in range(30)} for a, v in (('N0', 12.), ('N1', 5.))}
    part = document(dict(rows=rows, questions={}, sentences={})).split('## 9. ')[1]
    assert '| N1-N0 | 30 | -7,0 s | [-7,0; -7,0] |' in part and 'düzeltmesiz' in part
