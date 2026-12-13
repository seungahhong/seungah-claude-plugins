#!/usr/bin/env python3
"""blog_lint.py·verify_edit.py 회귀 테스트. 실행: python3 test_scripts.py"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import blog_lint as bl  # noqa: E402

# 실제 비밀값처럼 보이는 문자열을 저장소에 남기지 않도록 조립한다.
FAKE_AWS = "AKIA" + "Q3ZT7WPLN5VXK2RD"


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(HERE / script), *args], capture_output=True, text=True,
                          env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})


def items(text: str, path: Path | None = None) -> list[str]:
    return [d["item"] for d in bl.defects(bl.Doc(text), path)]


def where(text: str) -> dict:
    return bl.metrics(bl.Doc(text))[1]


class Parse(unittest.TestCase):
    def test_code_and_comment_are_not_prose(self):
        d = bl.Doc("# 제목\n\n```js\n// 되어진다\n```\n<!-- TODO: 지우기 -->\n본문입니다.\n")
        self.assertEqual([t for _, t in d.prose], ["본문입니다."])

    def test_line_numbers_survive(self):
        d = bl.Doc("---\ntitle: 글\n---\n\n첫 문장입니다.\n둘째 문장입니다.\n")
        self.assertEqual([n for n, _ in bl.sentences(d)], [5, 6])
        self.assertEqual(d.title, "글")

    def test_decimal_does_not_split(self):
        s = bl.sentences(bl.Doc("응답 시간이 1.5초에서 0.3초로 줄었습니다. 끝입니다."))
        self.assertEqual(len(s), 2)

    def test_nested_fence(self):
        d = bl.Doc("````md\n```js\nx\n```\n````\n본문입니다.")
        self.assertEqual(len(d.fences), 1)
        self.assertIsNone(d.unclosed_fence)


class Defects(unittest.TestCase):
    def test_clean_post_has_none(self):
        self.assertEqual(items("# Redis 캐시 장애 회고\n\nRedis 7.2를 올린 날 응답이 느려졌습니다.\n\n```bash\nredis-cli info\n```\n"), [])

    def test_missing_title(self):
        self.assertIn("M3", items("본문만 있습니다."))

    def test_secret_is_found_and_masked(self):
        text = f"# 글\n\n```bash\nexport KEY={FAKE_AWS}\n```\n"
        found = [d for d in bl.defects(bl.Doc(text), None) if d["item"] == "M17"]
        self.assertTrue(found)
        self.assertNotIn(FAKE_AWS, json.dumps(found))

    def test_dummy_secret_is_ignored(self):
        self.assertNotIn("M17", items("# 글\n\n```bash\nAPI_KEY=YOUR_API_KEY_HERE\nTOKEN=${GITHUB_TOKEN}\npassword: process.env.PASSWORD\n```\n"))

    def test_internal_info(self):
        self.assertIn("M5", items("# 글\n\n서버는 10.20.3.4입니다."))
        self.assertNotIn("M5", items("# 글\n\n버전은 10.2.3입니다."))

    def test_double_passive_and_redundant(self):
        got = items("# 글\n\n값이 저장되어집니다. 서버를 다시 재시작했습니다. 약 30% 정도 줄었습니다.")
        self.assertIn("M8", got)
        self.assertEqual(got.count("M9"), 2)

    def test_single_passive_is_fine(self):
        self.assertNotIn("M8", items("# 글\n\n값이 저장됩니다. 화면이 보입니다. 로그가 쓰였습니다."))

    def test_unsourced_claim(self):
        self.assertIn("M14", items("# 글\n\n한 조사에 따르면 생산성이 올랐습니다."))
        self.assertNotIn("M14", items("# 글\n\n[DORA](https://dora.dev) 조사에 따르면 생산성이 올랐습니다."))

    def test_links(self):
        got = items("# 글\n\n## 설치 방법\n\n[위](#설치-방법) [없음](#없는-절) [빈]() ![]()\n")
        self.assertEqual(got.count("M12"), 1)
        self.assertEqual(got.count("M18"), 2)

    def test_missing_local_image(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "a.md"
            (Path(d) / "ok.png").write_bytes(b"x")
            self.assertEqual(items("# 글\n\n![있음](ok.png) ![없음](no.png)\n", p).count("M12"), 1)

    def test_unfinished(self):
        self.assertIn("M18", items("# 글\n\n이 문제는 다음과 같은 방법으로\n"))
        self.assertIn("M18", items("# 글\n\nTODO: 그림 넣기\n"))
        self.assertNotIn("M18", items("# 글\n\nTODO 앱을 만들었습니다.\n"))
        self.assertIn("M18", items("# 글\n\n배포 시각은 [확인 필요]입니다.\n"))

    def test_fences(self):
        self.assertIn("M11", items("# 글\n\n```\nx\n```\n"))
        self.assertEqual(items("# 글\n\n```js\nx\n").count("M11"), 1)


class Signals(unittest.TestCase):
    def test_connective_comma(self):
        w = where("캐시를 비우고, 서버를 올렸지만, 응답이 느렸습니다. 사용자, 관리자, 화면, 서버를 봤습니다.")
        self.assertEqual([x for _, x in w["S2 연결어미 뒤 쉼표"]], ["올렸지만,"])

    def test_ending_run(self):
        w = where("캐시를 추가합니다. 서버를 시작합니다. 로그를 확인합니다. 끝났습니다.")
        self.assertEqual(len(w["S3 같은 끝맺음 연속"]), 1)
        self.assertNotIn("S3 같은 끝맺음 연속", where("캐시를 추가합니다. 서버가 떴습니다. 로그를 확인합니다."))

    def test_past_tense_endings_are_not_all_the_same(self):
        self.assertNotIn("S3 같은 끝맺음 연속", where("서버를 올렸습니다. 캐시가 비었습니다. 로그를 확인했습니다."))

    def test_empty_section(self):
        filler = "팀의 협업 방식을 개선하면 생산성이 좋아지고 품질도 함께 좋아질 수 있습니다. " * 5
        w = where(f"# 글\n\n## 빈 절\n\n{filler}\n\n## 찬 절\n\n{filler} Redis 7.2에서 340ms가 걸렸습니다.\n")
        self.assertEqual([x for _, x in w["S7 구체 정보가 없는 절"]], ["빈 절"])

    def test_register_mix(self):
        w = where("서버를 올렸습니다. 로그를 봤습니다. 그런데 느리더라고요. 원인은 캐시였다.")
        self.assertEqual([x for _, x in w["S8 주된 문체와 다른 문장"]], ["해요체", "한다체"])

    def test_label_list_and_colon(self):
        w = where("다음과 같이 실행합니다:\n\n- **속도**: 빠릅니다\n- 그냥 항목\n")
        self.assertEqual(len(w["S6 굵은 라벨 목록"]), 1)
        self.assertEqual(len(w["S6 서술어 뒤 콜론"]), 1)

    def test_no_score_or_verdict_keys(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "a.md"
            p.write_text("# 글\n\n본문입니다.\n", encoding="utf-8")
            r = run("blog_lint.py", str(p), "--json", "--baseline", str(p))
            self.assertEqual(r.returncode, 0, r.stderr)
            keys = " ".join(json.loads(r.stdout))
            self.assertNotRegex(keys, "점수|확률|판정")


class Cli(unittest.TestCase):
    def test_bad_input_exits_2(self):
        self.assertEqual(run("blog_lint.py", "/없는/파일.md").returncode, 2)
        self.assertEqual(run("blog_lint.py").returncode, 2)


    def test_saved_baseline_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p, j = Path(d) / "a.md", Path(d) / "baseline.json"
            p.write_text("# 글\n\n서버를 올렸습니다. 느렸습니다.\n", encoding="utf-8")
            j.write_text(run("blog_lint.py", "--profile", str(p), "--json").stdout, encoding="utf-8")
            r = run("blog_lint.py", str(p), "--baseline", str(j))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("필자 범위", r.stdout)
            j.write_text("{}", encoding="utf-8")
            self.assertEqual(run("blog_lint.py", str(p), "--baseline", str(j)).returncode, 2)


class Verify(unittest.TestCase):
    BEFORE = "# 글\n\nRedis 7.2에서 340ms가 걸렸습니다.\n\n결론적으로 캐시를 비웠습니다.\n\n그대로 둡니다.\n"

    def check(self, after: str, *args: str) -> tuple[int, dict]:
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.md", Path(d) / "b.md"
            a.write_text(self.BEFORE, encoding="utf-8")
            b.write_text(after, encoding="utf-8")
            r = run("verify_edit.py", str(a), str(b), "--json", *args)
            return r.returncode, json.loads(r.stdout)

    def test_in_scope_edit_passes(self):
        code, r = self.check(self.BEFORE.replace("결론적으로 ", ""), "--lines", "5")
        self.assertEqual(code, 0, r)

    def test_out_of_scope_edit_fails(self):
        code, r = self.check(self.BEFORE.replace("그대로 둡니다", "그대로 놔둡니다"), "--lines", "5")
        self.assertEqual(code, 1)
        self.assertEqual(r["범위 밖 수정"][0]["line"], 7)

    def test_long_line_shows_the_changed_part(self):
        long = "앞부분은 그대로 두는 문장입니다. " * 10 + "여기를 비웠습니다."
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.md", Path(d) / "b.md"
            a.write_text("첫 줄\n" + long + "\n", encoding="utf-8")
            b.write_text("첫 줄\n" + long.replace("비웠", "채웠") + "\n", encoding="utf-8")
            r = json.loads(run("verify_edit.py", str(a), str(b), "--json", "--lines", "1").stdout)
        hit = r["범위 밖 수정"][0]
        self.assertIn("비웠", hit["before"])
        self.assertIn("채웠", hit["after"])

    def test_number_change_fails(self):
        code, r = self.check(self.BEFORE.replace("340ms", "300ms"), "--lines", "3")
        self.assertEqual(code, 1)
        self.assertEqual(r["보호 대상 변화"]["숫자"], {"사라짐": ["340"], "생김": ["300"]})

    def test_negation_change_goes_to_human(self):
        code, r = self.check(self.BEFORE.replace("비웠습니다", "비우지 않았습니다"), "--lines", "5")
        self.assertEqual(code, 0)
        self.assertEqual(len(r["사람이 볼 문장"]), 1)

    def test_bad_lines_spec(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "a.md"
            p.write_text("x", encoding="utf-8")
            self.assertEqual(run("verify_edit.py", str(p), str(p), "--lines", "abc").returncode, 2)


if __name__ == "__main__":
    unittest.main()
