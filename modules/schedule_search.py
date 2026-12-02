"""F7 complete-course-schedule search without interactive input or persistence.

Search returns {ok, data, errors}; scoring/rendering raise ValueError on invalid
input. A supplied student keeps all enrolled courses in every recommendation.
"""
from copy import deepcopy
from math import isfinite

from .scheduling import PERIODS, project_activities, validate_activity
from .timetable import DAYS, create_empty_timetable, day_to_index, period_to_index
from .validation import positive_integer, validate_course

DEFAULT_WEIGHTS = dict(fewer_days=2.0, fewer_gaps=2.0, avoid_early=1.5,
                       concentration=1.5, preferred_courses=3.0)


def _result(data, errors=()):
    return dict(ok=not errors, data=data, errors=list(errors))


def _normalize_slot(slot):
    if not isinstance(slot, (list, tuple)) or len(slot) != 2:
        return None
    day, period = slot
    if day_to_index(day) is None or period_to_index(period) is None:
        return None
    return day, period


def _validate_courses(courses):
    """Reuse F1 rules; independent F7 fixtures may omit display-only fields."""
    if not isinstance(courses, list) or any(not isinstance(c, dict) for c in courses):
        return ['courses 必須為物件清單。']
    errors, seen = [], set()
    for index, course in enumerate(courses, 1):
        if any(not isinstance(key, str) for key in course):
            errors.append(f'課程第 {index} 筆：欄位名稱須為字串。')
            continue
        record = dict(course_type='選修', teacher='F7', classroom='F7')
        record.update(course)
        errors.extend(f'課程第 {index} 筆：{e}' for e in validate_course(record))
        identifier = course.get('course_id')
        if isinstance(identifier, str):
            if identifier in seen:
                errors.append(f'重複課程代號：{identifier}')
            seen.add(identifier)
        slots = course.get('time_slots')
        if isinstance(slots, list):
            valid = [norm for slot in slots if (norm := _normalize_slot(slot)) is not None]
            if len(valid) != len(set(valid)):
                errors.append(f'課程第 {index} 筆：上課時段不得重複。')
    return errors


def _validate_preferences(preferences, course_ids=None):
    if preferences is None:
        return []
    if not isinstance(preferences, dict):
        return ['preferences 須為字典。']
    errors = []
    if set(preferences) - {'preferred_course_ids', 'early_periods'}:
        errors.append('preferences 含有不支援的欄位。')
    identifiers = preferences.get('preferred_course_ids')
    if identifiers is not None and (
        not isinstance(identifiers, (list, tuple, set)) or any(
            not isinstance(cid, str) or not cid.strip() or
            (course_ids is not None and cid not in course_ids) for cid in identifiers
        )
    ):
        errors.append('preferences.preferred_course_ids 須為有效課程代號清單。')
    periods = preferences.get('early_periods')
    if periods is not None and (
        not isinstance(periods, (list, tuple, set)) or
        any(period_to_index(period) is None for period in periods)
    ):
        errors.append('preferences.early_periods 含有無效節次。')
    return errors


def _validate_weights(weights):
    if weights is None:
        return []
    if not isinstance(weights, dict):
        return ['weights 須為字典。']
    errors = []
    if set(weights) - set(DEFAULT_WEIGHTS):
        errors.append('weights 含有不支援的欄位。')
    for key, value in weights.items():
        try:
            valid = type(value) in (int, float) and value >= 0 and isfinite(value)
        except OverflowError:
            valid = False
        if not valid:
            errors.append(f'權重 {key} 須為有限的非負數值。')
    return errors


def validate_search_request(
    data, required_course_ids=None, candidate_course_ids=None,
    min_credits=0, max_credits=None, forbidden_slots=None,
    preferences=None, weights=None, student_id=None, limit=None,
):
    """Return input errors, including malformed records and broken references."""
    if not isinstance(data, dict):
        return ['系統資料須為字典。']
    errors = _validate_courses(data.get('courses'))
    enrollments = data.get('enrollments')
    if not isinstance(enrollments, list) or any(not isinstance(e, dict) for e in enrollments):
        errors.append('enrollments 必須為物件清單。')
    if errors:
        return errors
    course_ids = {c['course_id'] for c in data['courses']}
    students = data.get('students')
    student_ids = None
    if students is not None or student_id is not None:
        if not isinstance(students, list) or any(not isinstance(s, dict) for s in students):
            errors.append('students 必須為物件清單。')
        else:
            student_ids = set()
            for student in students:
                identifier = student.get('student_id')
                if not isinstance(identifier, str) or not identifier.strip():
                    errors.append('student_id 須為非空字串。')
                elif identifier in student_ids:
                    errors.append(f'重複學號：{identifier}')
                else:
                    student_ids.add(identifier)
                if not positive_integer(student.get('max_credits')):
                    errors.append('學生 max_credits 須為正整數。')
    if student_id is not None and (
        not isinstance(student_id, str) or student_ids is None or student_id not in student_ids
    ):
        errors.append('學生不存在或學號格式無效。')
    seen_pairs = set()
    for enrollment in enrollments:
        sid, cid = enrollment.get('student_id'), enrollment.get('course_id')
        if (set(enrollment) != {'student_id', 'course_id'} or
                not isinstance(sid, str) or not sid.strip() or
                not isinstance(cid, str) or cid not in course_ids or
                (student_ids is not None and sid not in student_ids)):
            errors.append('無效的選課關係。')
            continue
        pair = sid, cid
        if pair in seen_pairs:
            errors.append('選課關係不得重複。')
        seen_pairs.add(pair)
    for label, identifiers in (('required_course_ids', required_course_ids),
                               ('candidate_course_ids', candidate_course_ids)):
        if identifiers is None:
            continue
        if not isinstance(identifiers, (list, tuple)) or any(
            not isinstance(cid, str) or not cid.strip() for cid in identifiers
        ):
            errors.append(f'{label} 須為非空字串課程代號清單。')
        else:
            errors.extend(f'課程不存在：{cid}' for cid in identifiers if cid not in course_ids)
    if type(min_credits) is not int or min_credits < 0:
        errors.append('min_credits 須為非負整數。')
    if max_credits is not None and not positive_integer(max_credits):
        errors.append('max_credits 須為正整數。')
    elif type(min_credits) is int and max_credits is not None and min_credits > max_credits:
        errors.append('最低學分不可大於最高學分。')
    if forbidden_slots is not None and (
        not isinstance(forbidden_slots, (list, tuple, set)) or
        any(_normalize_slot(slot) is None for slot in forbidden_slots)
    ):
        errors.append('禁止上課時段格式或數值無效。')
    if limit is not None and (type(limit) is not int or limit < 0):
        errors.append('limit 須為非負整數或 None。')
    activities = data.get('activities', [])
    if not isinstance(activities, list):
        errors.append('activities 須為清單。')
    else:
        errors.extend(f'活動第 {i} 筆：{e}' for i, activity in enumerate(activities, 1)
                      for e in validate_activity(activity))
    errors.extend(_validate_preferences(preferences, course_ids))
    errors.extend(_validate_weights(weights))
    return errors


def score_schedule(selected_courses, preferences=None, weights=None):
    """Return rounded metrics, course statistics and a 0-100 weighted score.

    Early periods default to ('1',). Invalid input raises ValueError. All-zero
    weights yield zero; scaling finite weights avoids overflow in the mean.
    """
    errors = _validate_courses(selected_courses)
    errors.extend(_validate_preferences(preferences))
    errors.extend(_validate_weights(weights))
    if errors:
        raise ValueError('\n'.join(errors))
    prefs = preferences or {}
    active_weights = {**DEFAULT_WEIGHTS, **(weights or {})}
    early_set = set(prefs.get('early_periods') or ('1',))
    preferred = set(prefs.get('preferred_course_ids') or ())
    slots = {tuple(slot) for course in selected_courses for slot in course['time_slots']}
    days = {day for day, _ in slots}
    spans, gaps = 0, 0
    for day in days:
        rows = {period_to_index(period) for d, period in slots if d == day}
        span = max(rows) - min(rows) + 1
        spans += span
        gaps += span - len(rows)
    early_count = sum(period in early_set for _, period in slots)
    selected_ids = {course['course_id'] for course in selected_courses}
    matched = len(selected_ids & preferred)
    metrics = {
        'fewer_days': round(1.0 if not days else 1.0 - (len(days) - 1) / (DAYS - 1), 4),
        'fewer_gaps': round(1.0 / (1.0 + gaps), 4),
        'avoid_early': round(1.0 / (1.0 + early_count), 4),
        'concentration': round(len(slots) / spans if spans else 1.0, 4),
        'preferred_courses': round(matched / len(preferred) if preferred else 1.0, 4),
    }
    largest = max(active_weights.values())
    scaled = {key: value / largest for key, value in active_weights.items()} if largest else {}
    score = (sum(scaled[key] * metrics[key] for key in scaled) / sum(scaled.values())
             * 100.0) if scaled else 0.0
    return dict(score=round(score, 2), metrics=metrics,
                stats=dict(days_attended=len(days), total_periods=len(slots),
                           gap_periods=gaps, early_periods_count=early_count,
                           preferred_matched=matched, preferred_total=len(preferred)))


def _course_slots_set(course):
    return {tuple(slot) for slot in course['time_slots']}


def search_best_schedules(
    data, required_course_ids=None, candidate_course_ids=None,
    min_credits=0, max_credits=None, forbidden_slots=None,
    preferences=None, weights=None, student_id=None,
    period_times=None, week_start=None, limit=None,
):
    """Enumerate and rank all feasible complete course schedules.

    Existing enrollments are fixed. Credit bounds and scores cover the entire
    result. No week means check all dated participation against recurring slots.
    Invalid requests return data=None; infeasible requests return empty schedules
    with explanatory errors. limit truncates output, not the feasible count.
    """
    errors = validate_search_request(
        data, required_course_ids, candidate_course_ids, min_credits, max_credits,
        forbidden_slots, preferences, weights, student_id, limit,
    )
    if errors:
        return _result(None, errors)
    effective_max = max_credits
    if student_id is not None:
        student = next(s for s in data['students'] if s['student_id'] == student_id)
        effective_max = (min(max_credits, student['max_credits']) if max_credits is not None
                         else student['max_credits'])
    courses = {course['course_id']: course for course in data['courses']}
    enrolled_ids = list(dict.fromkeys(e['course_id'] for e in data['enrollments']
                                      if student_id is not None and e['student_id'] == student_id))
    enrolled_set = set(enrolled_ids)
    fixed_ids = list(dict.fromkeys(enrolled_ids + list(required_course_ids or [])))
    blocked = {tuple(slot) for slot in forbidden_slots or []}
    related = [a for a in data.get('activities', [])
               if student_id is not None and student_id in a['participant_ids']]
    activities, errors = project_activities(related, period_times, week_start)
    if errors:
        return _result(None, errors)
    blocked.update(tuple(slot) for activity in activities for slot in activity['time_slots'])
    counts = {}
    for enrollment in data['enrollments']:
        cid = enrollment['course_id']
        counts[cid] = counts.get(cid, 0) + 1
    excluded, evaluated = [], 0

    def payload(rows):
        return dict(schedules=rows, total_feasible=len(rows), evaluated_combinations=evaluated,
                    applied_credit_bounds=dict(min_credits=min_credits, max_credits=effective_max),
                    excluded_courses=deepcopy(excluded))

    def unavailable(course):
        cid = course['course_id']
        # A student already owns their enrolled seat, including the final seat.
        own_seat = 1 if cid in enrolled_set else 0
        reasons = []
        if course['capacity'] - counts.get(cid, 0) + own_seat <= 0:
            reasons.append('課程已額滿或選課資料超出容量。')
        overlap = _course_slots_set(course) & blocked
        if overlap:
            ordered = sorted(overlap, key=lambda slot: (slot[0], PERIODS.index(slot[1])))
            reasons.append(f'與禁止時段或已參加活動衝突：{ordered}')
        return reasons

    fixed_courses, fixed_slots, fixed_credits = [], set(), 0
    fixed_errors = []
    for cid in fixed_ids:
        course = courses[cid]
        fixed_errors.extend(f'{cid}：{reason}' for reason in unavailable(course))
        slots = _course_slots_set(course)
        if slots & fixed_slots:
            fixed_errors.append(f'{cid} 與其他已選課或必修課衝堂。')
        fixed_courses.append(course)
        fixed_slots.update(slots)
        fixed_credits += course['credits']
    if effective_max is not None and fixed_credits > effective_max:
        fixed_errors.append(f'已選課與必修課共 {fixed_credits} 學分，超過上限 {effective_max}。')
    if effective_max is not None and min_credits > effective_max:
        fixed_errors.append(f'最低學分 {min_credits} 超過學生有效上限 {effective_max}。')
    if fixed_errors:
        return _result(payload([]), fixed_errors)
    candidates = []
    for cid in dict.fromkeys(candidate_course_ids or []):
        if cid in fixed_ids:
            continue
        course = courses[cid]
        slots = _course_slots_set(course)
        reasons = unavailable(course)
        if slots & fixed_slots:
            reasons.append('與已選課或必修課衝堂。')
        if effective_max is not None and fixed_credits + course['credits'] > effective_max:
            reasons.append('加入後超過有效學分上限。')
        if reasons:
            excluded.append(dict(course_id=cid, reasons=reasons))
        else:
            candidates.append((course, slots))
    solutions = []
    # Cache remaining-credit bounds once instead of summing at every branch.
    remaining_credits = [0] * (len(candidates) + 1)
    for index in range(len(candidates) - 1, -1, -1):
        remaining_credits[index] = remaining_credits[index + 1] + candidates[index][0]['credits']

    def backtrack(index, electives, slots, credits):
        nonlocal evaluated
        if index == len(candidates):
            evaluated += 1
            if credits >= min_credits:
                selection = fixed_courses + electives
                solutions.append(dict(course_ids=sorted(c['course_id'] for c in selection),
                                      courses=deepcopy(selection), total_credits=credits,
                                      **score_schedule(selection, preferences, weights)))
            return
        course, course_slots = candidates[index]
        next_credits = credits + course['credits']
        if not slots & course_slots and (effective_max is None or next_credits <= effective_max):
            backtrack(index + 1, electives + [course], slots | course_slots, next_credits)
        if credits + remaining_credits[index + 1] >= min_credits:
            backtrack(index + 1, electives, slots, credits)

    backtrack(0, [], fixed_slots, fixed_credits)
    solutions.sort(key=lambda row: (-row['score'], -row['total_credits'], tuple(row['course_ids'])))
    result = payload(solutions)
    if not solutions:
        return _result(result, ['無可行課表：在衝堂、名額、禁止時段及學分限制下，無法滿足最低學分。'])
    result['schedules'] = solutions if limit is None else solutions[:limit]
    return _result(result)


def render_weekly_grid(selected_courses):
    """Return an F3-compatible 12x7 course grid; reject invalid/overlapping input."""
    errors = _validate_courses(selected_courses)
    if errors:
        raise ValueError('\n'.join(errors))
    grid = create_empty_timetable()
    for course in selected_courses:
        for day, period in course['time_slots']:
            row, column = period_to_index(period), day_to_index(day)
            if grid[row][column] is not None:
                raise ValueError('課表包含衝堂，無法覆寫既有課程。')
            grid[row][column] = dict(kind='course', id=course['course_id'], name=course['name'])
    return grid


if __name__ == '__main__':
    from main import f7_demo
    f7_demo()
