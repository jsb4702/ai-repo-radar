#!/usr/bin/env python3
"""trends.gen() 이 마크다운 강조 기호를 지우는지 확인. 실행: python3 scripts/test_trends.py"""
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trends


class GenTest(unittest.TestCase):
    def gen(self, *answers):
        with patch.object(trends.llm, "complete", side_effect=list(answers)):
            return trends.gen("프롬프트")

    def test_strips_bold(self):
        self.assertEqual(self.gen("에이전트가 **시스템 통합**으로\n이동한다."), "에이전트가 시스템 통합으로 이동한다.")

    def test_strips_unclosed_bold(self):
        self.assertEqual(self.gen("핵심은 **경량화"), "핵심은 경량화")

    def test_plain_text_unchanged(self):
        self.assertEqual(self.gen("C++ · A*B 탐색은 그대로 둔다."), "C++ · A*B 탐색은 그대로 둔다.")

    def test_retries_when_only_marks_or_empty(self):
        self.assertEqual(self.gen("****", "", "세 번째 답"), "세 번째 답")


if __name__ == "__main__":
    unittest.main(verbosity=2)
