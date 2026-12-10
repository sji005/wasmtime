"""Exercise coverage acceptance/rejection using the actual stock-Flux timing artifact."""

import copy
import json
import unittest

from check_read_buffer import HERE, check_positive_coverage


class CoverageTests(unittest.TestCase):
    def setUp(self):
        evidence = HERE / "evidence/run-48561509878"
        self.timings = json.loads((evidence / "wasmtime_wasi-timings.json").read_text())
        self.log = (evidence / "flux.log").read_text()

    def test_real_stock_result(self):
        result = check_positive_coverage(self.timings, self.log)
        self.assertEqual(result["tracing_static_entries"], 2522)
        self.assertEqual(len(result["methods"]), 3)

    def test_missing_each_method(self):
        for name in ("new", "len", "prefix"):
            with self.subTest(name=name):
                timings = copy.deepcopy(self.timings)
                timings["functions"] = [entry for entry in timings["functions"]
                                        if entry["def_path"] != f"p1::ReadBuffer::{name}"]
                with self.assertRaises(RuntimeError):
                    check_positive_coverage(timings, self.log)

    def test_duplicate_method(self):
        self.timings["functions"].append({"def_path": "p1::ReadBuffer::prefix", "time_ms": 0})
        with self.assertRaises(RuntimeError):
            check_positive_coverage(self.timings, self.log)

    def test_unexpected_body(self):
        self.timings["functions"].append({"def_path": "p1::ReadBuffer::into_guest_ptr", "time_ms": 0})
        with self.assertRaises(RuntimeError):
            check_positive_coverage(self.timings, self.log)

    def test_false_aggregate_summary(self):
        for before, after in (("2525 checked", "3 checked"),
                              ("3988 trusted", "3989 trusted"),
                              ("0 ignored", "1 ignored")):
            with self.subTest(after=after), self.assertRaises(RuntimeError):
                check_positive_coverage(self.timings, self.log.replace(before, after))

    def test_missing_or_duplicate_summary(self):
        for log in ("", self.log + "\n" + self.log):
            with self.subTest(empty=not log), self.assertRaises(RuntimeError):
                check_positive_coverage(self.timings, log)

    def test_missing_timing_entries(self):
        with self.assertRaises(KeyError):
            check_positive_coverage({}, self.log)

    def test_unaccounted_static_entry(self):
        self.timings["functions"].append({"def_path": "p1::example::__CALLSITE", "time_ms": 0})
        with self.assertRaises(RuntimeError):
            check_positive_coverage(self.timings, self.log)


if __name__ == "__main__":
    unittest.main()
