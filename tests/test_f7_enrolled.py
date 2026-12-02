import unittest
from modules.F7 import search_best_schedules


def course(cid, slots, credits=3, capacity=10):
    return {"course_id": cid, "name": cid, "credits": credits,
            "capacity": capacity, "time_slots": slots}


class TestF7EnrolledCourses(unittest.TestCase):
    def test_candidate_clashing_with_enrolled_course_is_excluded(self):
        data = {
            "courses": [course("C1", [[1, "1"]]), course("C2", [[1, "1"]])],
            "students": [{"student_id": "S1", "max_credits": 20}],
            "enrollments": [{"student_id": "S1", "course_id": "C1"}],
        }
        res = search_best_schedules(data, candidate_course_ids=["C2"], student_id="S1")
        self.assertTrue(res["ok"])
        for schedule in res["data"]["schedules"]:
            self.assertNotIn("C2", schedule["course_ids"])


if __name__ == "__main__":
    unittest.main()