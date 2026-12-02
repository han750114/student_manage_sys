"""F7 requirements checked with isolated data and independent expected results."""
from copy import deepcopy
from itertools import combinations
import math
import unittest

from modules.F7 import render_weekly_grid, score_schedule, search_best_schedules
from tests.test_f4 import period_times


def course(identifier, slots=None, credits=3, capacity=10):
    return dict(course_id=identifier, name=identifier, credits=credits,
                capacity=capacity, time_slots=slots if slots is not None else [[1, '2']])


def make_data():
    return dict(courses=[course('A'), course('B', [[2, '3']])],
                students=[dict(student_id='S1', max_credits=6)],
                enrollments=[], activities=[])


class F7ValidationTests(unittest.TestCase):
    def assert_rejected(self, data=None, **kwargs):
        result = search_best_schedules(make_data() if data is None else data, **kwargs)
        self.assertFalse(result['ok'])
        self.assertTrue(result['errors'])

    def test_request_identifiers_reject_wrong_containers(self):
        for key in ('required_course_ids', 'candidate_course_ids'):
            for value in (123, True, 'A', {'A': 1}, [['A']]):
                with self.subTest(key=key, value=value):
                    self.assert_rejected(**{key: value})

    def test_bad_course_fields_are_reported(self):
        for key, value in [('credits', 0), ('credits', True), ('capacity', -1),
                           ('name', ''), ('time_slots', []),
                           ('time_slots', [[8, 'z']]), ('time_slots', [[True, '1']]),
                           ('time_slots', [[1, []]]),
                           ('time_slots', [[1, '2'], (1, '2')])]:
            with self.subTest(key=key, value=value):
                data = make_data()
                data['courses'][0][key] = value
                self.assert_rejected(data, required_course_ids=['A'])

    def test_bad_enrollment_records_are_reported(self):
        for records in ([{}], [dict(student_id='S1', course_id='missing')],
                        [dict(student_id='S1', course_id='A')] * 2,
                        [dict(student_id=[], course_id='A')]):
            with self.subTest(records=records):
                data = make_data()
                data['enrollments'] = records
                self.assert_rejected(data)

    def test_bad_student_credit_limit_is_reported(self):
        data = make_data()
        data['students'][0]['max_credits'] = 'six'
        self.assert_rejected(data, student_id='S1')

    def test_unknown_ids_and_contradictory_bounds_are_reported(self):
        for kwargs in (dict(required_course_ids=['missing']), dict(student_id='missing'),
                       dict(min_credits=7, max_credits=6), dict(min_credits=True),
                       dict(max_credits=0)):
            with self.subTest(kwargs=kwargs):
                self.assert_rejected(**kwargs)

    def test_nonfinite_and_invalid_weights_are_rejected(self):
        for value in (math.nan, math.inf, -1, True, '2'):
            with self.subTest(value=value):
                self.assert_rejected(weights={'fewer_days': value})

    def test_bad_preferences_slots_and_limits_are_reported(self):
        for kwargs in (dict(preferences={'unknown': 1}),
                       dict(preferences={'early_periods': ['z']}),
                       dict(preferences={'preferred_course_ids': ['missing']}),
                       dict(forbidden_slots=[[0, '1']]), dict(limit=-1),
                       dict(limit=True), dict(limit='5')):
            with self.subTest(kwargs=kwargs):
                self.assert_rejected(**kwargs)

    def test_direct_scoring_and_grid_reject_invalid_courses(self):
        for function in (score_schedule, render_weekly_grid):
            with self.subTest(function=function.__name__):
                with self.assertRaises(ValueError):
                    function([course('A', [[8, 'z']])])

    def test_direct_scoring_rejects_invalid_weights(self):
        with self.assertRaises(ValueError):
            score_schedule([course('A')], weights={'fewer_days': math.nan})


class F7SearchTests(unittest.TestCase):
    def search(self, data=None, **kwargs):
        return search_best_schedules(make_data() if data is None else data, **kwargs)

    def schedules(self, result):
        self.assertTrue(result['ok'], result['errors'])
        return result['data']['schedules']

    def enrolled_data(self, maximum=6):
        data = make_data()
        data['students'][0]['max_credits'] = maximum
        data['enrollments'] = [dict(student_id='S1', course_id='A')]
        return data

    def test_enrolled_courses_are_included_in_complete_results(self):
        rows = self.schedules(self.search(self.enrolled_data(),
                                         candidate_course_ids=['B'], student_id='S1'))
        self.assertEqual({frozenset(r['course_ids']) for r in rows},
                         {frozenset(['A']), frozenset(['A', 'B'])})
        combined = next(r for r in rows if 'B' in r['course_ids'])
        self.assertEqual(combined['total_credits'], 6)
        self.assertEqual(combined['stats']['days_attended'], 2)

    def test_existing_credits_prevent_exceeding_student_limit(self):
        rows = self.schedules(self.search(self.enrolled_data(5),
                                         candidate_course_ids=['B'], student_id='S1'))
        self.assertEqual([r['course_ids'] for r in rows], [['A']])

    def test_explicit_credit_limit_cannot_override_student_limit(self):
        rows = self.schedules(self.search(self.enrolled_data(5), student_id='S1',
                                         candidate_course_ids=['B'], max_credits=99))
        self.assertTrue(all(r['total_credits'] <= 5 for r in rows))

    def test_enrolled_required_course_counts_once_even_when_full(self):
        data = self.enrolled_data()
        data['courses'][0]['capacity'] = 1
        rows = self.schedules(self.search(data, required_course_ids=['A', 'A'],
                                         candidate_course_ids=['A'], student_id='S1'))
        self.assertEqual(rows[0]['course_ids'], ['A'])
        self.assertEqual(rows[0]['total_credits'], 3)

    def test_fixed_course_conflicts_produce_no_solution_and_reasons(self):
        for mode in ('forbidden', 'over_limit', 'overlap'):
            with self.subTest(mode=mode):
                data = self.enrolled_data(2 if mode == 'over_limit' else 6)
                kwargs = dict(student_id='S1')
                if mode == 'forbidden':
                    kwargs['forbidden_slots'] = [[1, '2']]
                if mode == 'overlap':
                    data['courses'][1]['time_slots'] = [[1, '2']]
                    data['enrollments'].append(dict(student_id='S1', course_id='B'))
                result = self.search(data, **kwargs)
                self.assertFalse(result['ok'])
                self.assertEqual(result['data']['total_feasible'], 0)
                self.assertTrue(result['errors'])

    def test_no_solution_explains_unattainable_minimum(self):
        result = self.search(candidate_course_ids=['A'], min_credits=4)
        self.assertFalse(result['ok'])
        self.assertEqual(result['data']['schedules'], [])
        self.assertTrue(result['errors'])

    def test_required_courses_are_always_present(self):
        rows = self.schedules(self.search(required_course_ids=['A'], candidate_course_ids=['B']))
        self.assertEqual(len(rows), 2)
        self.assertTrue(all('A' in r['course_ids'] for r in rows))

    def test_full_and_forbidden_candidates_are_excluded(self):
        data = make_data()
        data['courses'][0]['capacity'] = 1
        data['enrollments'] = [dict(student_id='S1', course_id='A')]
        rows = self.schedules(self.search(data, candidate_course_ids=['A', 'B'],
                                         forbidden_slots=[[2, '3']]))
        self.assertEqual(rows[0]['course_ids'], [])

    def test_required_full_or_conflicting_courses_are_infeasible(self):
        data = make_data()
        data['courses'][1]['time_slots'] = [[1, '2']]
        result = self.search(data, required_course_ids=['A', 'B'])
        self.assertFalse(result['ok'])
        data['enrollments'] = [dict(student_id='S1', course_id='A')]
        data['courses'][0]['capacity'] = 1
        self.assertFalse(self.search(data, required_course_ids=['A'])['ok'])

    def test_exact_credit_boundary_and_duplicate_ids(self):
        rows = self.schedules(self.search(required_course_ids=['A', 'A'],
                                         candidate_course_ids=['A', 'B', 'B'],
                                         min_credits=6, max_credits=6))
        self.assertEqual(len(rows), 1)
        self.assertEqual(set(rows[0]['course_ids']), {'A', 'B'})

    def test_empty_catalogue_and_zero_limit(self):
        data = dict(courses=[], enrollments=[])
        rows = self.schedules(self.search(data))
        self.assertEqual(rows[0]['course_ids'], [])
        result = self.search(candidate_course_ids=['A', 'B'], limit=0)
        self.assertEqual(result['data']['total_feasible'], 4)
        self.assertEqual(self.schedules(result), [])

    def test_limit_does_not_change_feasible_count(self):
        result = self.search(candidate_course_ids=['A', 'B'], limit=1)
        self.assertEqual(len(self.schedules(result)), 1)
        self.assertEqual(result['data']['total_feasible'], 4)

    def test_search_preserves_inputs_and_returns_independent_copies(self):
        data = make_data()
        before = deepcopy(data)
        rows = self.schedules(self.search(data, required_course_ids=['A'], candidate_course_ids=['B']))
        self.assertEqual(data, before)
        rows[0]['courses'][0]['time_slots'][0][0] = 7
        self.assertEqual(data, before)
        self.assertEqual(rows[1]['courses'][0]['time_slots'][0][0], 1)

    def test_matches_independent_exhaustive_oracle(self):
        data = dict(courses=[course('R'), course('A', [[1, '3']]),
                            course('B', [[2, '2']]), course('C', [[1, '3']]),
                            course('D', [[3, '1']], capacity=1),
                            course('E', [[4, '2']])],
                    enrollments=[dict(student_id='other', course_id='D')])
        expected = set()
        for count in range(6):
            for subset in combinations(data['courses'][1:], count):
                chosen = [data['courses'][0], *subset]
                ids = frozenset(c['course_id'] for c in chosen)
                slots = [tuple(s) for c in chosen for s in c['time_slots']]
                if (6 <= sum(c['credits'] for c in chosen) <= 9 and
                        len(set(slots)) == len(slots) and 'D' not in ids and
                        (4, '2') not in slots):
                    expected.add(ids)
        rows = self.schedules(self.search(data, required_course_ids=['R'],
                                         candidate_course_ids=['A', 'B', 'C', 'D', 'E'],
                                         min_credits=6, max_credits=9, forbidden_slots=[[4, '2']]))
        self.assertEqual({frozenset(r['course_ids']) for r in rows}, expected)
        self.assertEqual(len(expected), 5)
        self.assertEqual([r['score'] for r in rows], sorted((r['score'] for r in rows), reverse=True))


class F7ActivityTests(unittest.TestCase):
    def data(self, **changes):
        data = make_data()
        data['courses'][0]['time_slots'] = [[1, '1']]
        activity = dict(activity_id='E1', name='Event', classroom_id='R1',
                        date='2026-11-09', start_time='08:10', end_time='08:40',
                        participant_ids=['S1'], status='scheduled')
        activity.update(changes)
        data['activities'] = [activity]
        return data

    def search(self, data, **kwargs):
        return search_best_schedules(data, student_id='S1', candidate_course_ids=['A'], **kwargs)

    def test_participating_activity_blocks_partial_overlap(self):
        result = self.search(self.data(), period_times=period_times())
        self.assertTrue(result['ok'])
        self.assertEqual(result['data']['schedules'][0]['course_ids'], [])
        self.assertEqual(result['data']['excluded_courses'][0]['course_id'], 'A')

    def test_activity_is_only_applied_to_its_week(self):
        result = self.search(self.data(), period_times=period_times(), week_start='2026-11-16')
        self.assertTrue(result['ok'])
        self.assertEqual(result['data']['total_feasible'], 2)

    def test_touching_activity_does_not_overlap(self):
        result = self.search(self.data(start_time='08:50', end_time='09:00'), period_times=period_times())
        self.assertTrue(result['ok'])
        self.assertEqual(result['data']['total_feasible'], 2)

    def test_cancelled_or_other_students_activity_needs_no_clocks(self):
        for changes in (dict(status='cancelled'), dict(participant_ids=[])):
            with self.subTest(changes=changes):
                result = self.search(self.data(**changes))
                self.assertTrue(result['ok'], result['errors'])
                self.assertEqual(result['data']['total_feasible'], 2)

    def test_missing_clocks_invalid_date_and_nonmonday_are_errors(self):
        for data, kwargs in ((self.data(), {}), (self.data(date='bad'), {}),
                             (self.data(), dict(period_times=period_times(), week_start='2026-11-10'))):
            with self.subTest(kwargs=kwargs):
                result = self.search(data, **kwargs)
                self.assertFalse(result['ok'])
                self.assertTrue(result['errors'])

    def test_activity_conflict_with_fixed_course_has_no_solution(self):
        data = self.data()
        data['enrollments'] = [dict(student_id='S1', course_id='A')]
        result = self.search(data, period_times=period_times())
        self.assertFalse(result['ok'])
        self.assertEqual(result['data']['total_feasible'], 0)


class F7ScoringTests(unittest.TestCase):
    def test_metrics_and_default_weighted_score(self):
        result = score_schedule([course('A', [[1, '1'], [1, '3']]), course('B', [[2, '2']])],
                                preferences={'preferred_course_ids': ['A', 'B', 'C']})
        self.assertEqual(result['stats'], dict(days_attended=2, total_periods=3,
                                              gap_periods=1, early_periods_count=1,
                                              preferred_matched=2, preferred_total=3))
        self.assertEqual(result['metrics'], dict(fewer_days=0.8333, fewer_gaps=0.5,
                                                avoid_early=0.5, concentration=0.75,
                                                preferred_courses=0.6667))
        self.assertEqual(result['score'], 65.42)

    def test_weight_change_reverses_first_choice(self):
        data = dict(courses=[course('A', [[1, '1']]), course('B', [[2, '2']])], enrollments=[])
        weights = dict(fewer_days=0, fewer_gaps=0, avoid_early=1, concentration=0, preferred_courses=0)
        kwargs = dict(candidate_course_ids=['A', 'B'], min_credits=3, max_credits=3,
                      preferences={'preferred_course_ids': ['A']})
        early = search_best_schedules(data, weights=weights, **kwargs)
        preferred = search_best_schedules(data, weights=dict(weights, avoid_early=0, preferred_courses=1), **kwargs)
        self.assertEqual(early['data']['schedules'][0]['course_ids'], ['B'])
        self.assertEqual(preferred['data']['schedules'][0]['course_ids'], ['A'])

    def test_zero_and_large_finite_weights_keep_finite_scores(self):
        keys = ('fewer_days', 'fewer_gaps', 'avoid_early', 'concentration', 'preferred_courses')
        self.assertEqual(score_schedule([course('A')], weights=dict.fromkeys(keys, 0))['score'], 0)
        score = score_schedule([course('A')], weights=dict.fromkeys(keys, 1e308))['score']
        self.assertTrue(math.isfinite(score))
        self.assertEqual(score, 100)

    def test_grid_uses_correct_sunday_last_period(self):
        grid = render_weekly_grid([course('A', [[7, 'c']])])
        self.assertEqual((len(grid), len(grid[0])), (12, 7))
        self.assertEqual(grid[11][6]['id'], 'A')

    def test_grid_rejects_overwriting_conflicting_courses(self):
        with self.assertRaises(ValueError):
            render_weekly_grid([course('A'), course('B')])


if __name__ == '__main__':
    unittest.main()
