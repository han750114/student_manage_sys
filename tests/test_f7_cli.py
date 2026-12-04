"""F7 command-line integration against temporary stores; no production writes."""
import contextlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from main import main
from modules.storage import save_records
from tests.test_f4 import period_times
from tests.test_f5 import make_data


class F7CliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.data = make_data()
        self.data['activities'] = []
        self.data['enrollments'] = []
        self.write_data()

    def write_data(self):
        for name, rows in self.data.items():
            save_records(self.directory / f'{name}.json', rows)

    def snapshot(self):
        return {p.name: p.read_bytes() for p in self.directory.glob('*.json')}

    def cli(self, answers):
        stream = io.StringIO()
        with patch('builtins.input', side_effect=answers), contextlib.redirect_stdout(stream):
            main(self.directory)
        return stream.getvalue()

    def fields(self, student='S1', required='', candidates='C1,C2', minimum='3', maximum='6'):
        # Student, mandatory IDs, candidate IDs, minimum/maximum credits,
        # forbidden slots, preferred IDs, early periods, five weights, result limit.
        return [student, required, candidates, minimum, maximum, '', '', '',
                '', '', '', '', '', '5']

    def test_search_displays_ranked_complete_grid_without_saving(self):
        before = self.snapshot()
        output = self.cli(['7', '1', *self.fields(), '0', '0'])
        self.assertIn('最佳課表搜尋', output)
        self.assertIn('可行課表總數：', output)
        self.assertIn('總學分：', output)
        self.assertIn('節次 | 星期1', output)
        self.assertIn('尚未加選或存檔', output)
        self.assertEqual(self.snapshot(), before)

    def test_enrolled_required_is_retained_and_survives_restart(self):
        self.data['enrollments'] = [dict(student_id='S1', course_id='C1')]
        self.write_data()
        before = self.snapshot()
        fields = self.fields(required='C1', candidates='', minimum='3', maximum='3')
        for _ in range(2):
            output = self.cli(['7', '1', *fields, '0', '0'])
            self.assertIn('可行課表總數：1', output)
            self.assertIn('總學分：3', output)
        self.assertEqual(self.snapshot(), before)

    def test_no_solution_reports_reason_and_excluded_courses(self):
        output = self.cli(['7', '1', *self.fields(candidates='C1', minimum='6'), '0', '0'])
        self.assertIn('無可行課表', output)

    def test_invalid_numbers_recover_to_search_menu(self):
        output = self.cli(['7', '1', 'S1', '', '', 'bad', '', '0', '0'])
        self.assertIn('請輸入整數', output)
        self.assertGreaterEqual(output.count('最佳課表搜尋'), 2)

    def test_unknown_student_and_invalid_weight_preserve_files(self):
        before = self.snapshot()
        output = self.cli(['7', '1', *self.fields(student='missing'), '0', '0'])
        self.assertIn('學生不存在', output)
        fields = self.fields()
        fields[8] = 'nan'
        output = self.cli(['7', '1', *fields, '0', '0'])
        self.assertIn('有限的非負', output)
        self.assertEqual(self.snapshot(), before)

    def test_cancel_invalid_option_and_eof(self):
        output = self.cli(['7', 'bad', '0', '0'])
        self.assertIn('無效選項', output)
        with patch('builtins.input', side_effect=['7', EOFError]), contextlib.redirect_stdout(io.StringIO()):
            main(self.directory)

    def test_activity_constraints_accept_explicit_week_and_clocks(self):
        self.data['activities'] = [dict(activity_id='A1', name='Event', date='2026-11-09',
                                       start_time='08:10', end_time='08:40', classroom_id='R2',
                                       participant_ids=['S1'], status='scheduled')]
        self.write_data()
        fields = self.fields(candidates='C1', minimum='0')
        times = [f'{start}-{end}' for start, end in period_times().values()]
        output = self.cli(['7', '1', *fields, '2026-11-09', *times, '0', '0'])
        self.assertIn('可行課表總數：', output)

    def test_unrelated_activity_does_not_require_clocks(self):
        self.data['activities'] = [dict(activity_id='A1', name='Event', date='2026-11-09',
                                       start_time='08:10', end_time='08:40', classroom_id='R2',
                                       participant_ids=['S2'], status='scheduled')]
        self.write_data()
        output = self.cli(['7', '1', *self.fields(), '0', '0'])
        self.assertIn('可行課表總數：', output)

    def test_legacy_module_demo_runs_from_another_directory(self):
        root = Path(__file__).resolve().parents[1]
        code = 'import runpy,sys; sys.path.insert(0, sys.argv[1]); runpy.run_module("modules.F7", run_name="__main__")'
        result = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-c', code, str(root)],
                                cwd=self.directory, capture_output=True, text=True,
                                encoding='utf-8', timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('可行課表總數：', result.stdout)

    def test_uppercase_early_period_is_accepted_like_slot_input(self):
        fields = self.fields()
        fields[7] = 'A'
        output = self.cli(['7', '1', *fields, '0', '0'])
        self.assertNotIn('含有無效節次', output)
        self.assertIn('可行課表總數：', output)


if __name__ == '__main__':
    unittest.main()
