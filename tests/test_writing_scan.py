#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""novel-lint 确定性扫描层回归测试（违规必抓 + 正常文学白描零误报）。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import writing_scan as ws  # noqa: E402


class TestWritingScan(unittest.TestCase):
    def test_clean_prose_and_snappy_dialogue_zero_hits(self):
        clean = (
            "他推开门，风从走廊里灌进来。桌上的台灯还亮着，茶杯底下压着半张收据，"
            "他把钥匙搁在玄关柜上，弯腰解开湿透的鞋带。\n\n"
            "「走了。」他拎起帆布包。「钥匙留桌上。」她没抬头，指尖还按在账册第三行。\n\n"
            "「妈的，火又灭了。」老周甩了甩潮湿的打火机，把烟盒塞回工装口袋。他其实并不难过。\n"
        )
        hits = ws.scan(clean)
        self.assertEqual(hits, [], f"正常克制白描与短对白不应误报: {hits}")

    def test_choppy_period_cancer_detected(self):
        choppy = "晚七点半。冷雨落下。他推开门。屋里没人。灯也没开。\n"
        hits = ws.scan_choppy_periods(choppy)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["rule"], "2. 碎句号断气")

    def test_greasy_fake_slang_detected(self):
        greasy = "老子一脚踹开那扇破铁门，屋里他妈的连张正经椅子都没有，这鬼地方真是操蛋透了。\n"
        hits = ws.scan_greasy_slang(greasy)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["rule"], "2. 伪口语油腻腔")

    def test_existing_rules_preserved(self):
        sample = (Path(__file__).resolve().parent.parent / "examples" / "chapter.txt").read_text(encoding="utf-8")
        hits = ws.scan(sample.replace(" ", ""))
        rules = {h["rule"] for h in hits}
        self.assertIn("2. 排比堆砌", rules)
        self.assertIn("4. 情绪直写", rules)
        self.assertIn("5. 元素重复", rules)
        self.assertIn("6. 信息过载", rules)

    def test_display_file_label_strips_absolute_host_paths(self):
        fake_abs = Path.cwd().resolve() / "examples" / "chapter.txt"
        self.assertEqual(ws._display_file_label(str(fake_abs)), "examples/chapter.txt")


if __name__ == "__main__":
    unittest.main()
