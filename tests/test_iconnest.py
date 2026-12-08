"""Automated unit tests for IconNest core modules."""
from __future__ import annotations

import ctypes
import json
import re
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from iconnest import app, classify, desk, i18n, layout, pipeline, resolve, tray, win


class TestWinMetadata(unittest.TestCase):
    def test_explorer_pe_version_info_nonzero(self):
        info = win.file_version_info(r"C:\Windows\explorer.exe")
        self.assertTrue(info["company"], f"Expected non-empty CompanyName, got {info}")
        self.assertIn("microsoft", info["company"].lower())

    def test_empty_path_returns_empty_dict(self):
        info = win.file_version_info("")
        self.assertEqual(info, {"company": "", "desc": "", "product": "", "orig": ""})

    def test_registry_match_no_short_prefix_false_positive(self):
        fake_db = {
            "adobe acrobat": {"publisher": "Adobe", "install": "", "icon": ""},
            "r": {"publisher": "R Foundation", "install": "", "icon": ""},
            "visual studio code": {"publisher": "Microsoft", "install": "", "icon": ""},
        }
        with mock.patch.object(win, "uninstall_db", return_value=fake_db):
            # 1-2 char icon names must NOT falsely match "adobe acrobat"
            self.assertEqual(win.registry_match("a"), {})
            self.assertEqual(win.registry_match("ad"), {})
            # Icon starting with "r" must NOT falsely match 1-char registry entry "r"
            self.assertEqual(win.registry_match("Readme"), {})
            # Word-boundary prefix match should succeed
            self.assertEqual(win.registry_match("Visual Studio")["publisher"], "Microsoft")
            # Exact match works even for short names
            self.assertEqual(win.registry_match("R")["publisher"], "R Foundation")


class TestResolve(unittest.TestCase):
    def test_url_shortcut_steam_and_http(self):
        with tempfile.TemporaryDirectory() as td:
            steam_url = Path(td) / "Elden Ring.url"
            steam_url.write_text(
                "[InternetShortcut]\nURL=steam://rungameid/1245620\nIconIndex=0\n",
                encoding="utf-8",
            )
            self.assertEqual(resolve.shortcut_target(steam_url), "steam://rungameid/1245620")

            web_url = Path(td) / "GitHub.url"
            web_url.write_text(
                "[InternetShortcut]\nURL=https://github.com/sovit79/iconnest?a=1%202\n",
                encoding="utf-8",
            )
            self.assertEqual(
                resolve.shortcut_target(web_url),
                "https://github.com/sovit79/iconnest?a=1%202",
            )

    def test_lnk_com_initialized_across_multiple_worker_threads(self):
        with tempfile.TemporaryDirectory() as td:
            lnk = Path(td) / "test_notepad.lnk"
            # Create a real .lnk shortcut via WScript.Shell
            with resolve.com_scope():
                import win32com.client
                sh = win32com.client.Dispatch("WScript.Shell")
                sc = sh.CreateShortcut(str(lnk))
                sc.TargetPath = r"C:\Windows\notepad.exe"
                sc.save()
                sc = None
                sh = None

            results: list[str] = []

            def worker():
                results.append(resolve.shortcut_target(lnk))

            for _ in range(3):
                th = threading.Thread(target=worker)
                th.start()
                th.join(timeout=5)

            self.assertEqual(len(results), 3)
            for res in results:
                self.assertTrue(res.lower().endswith("notepad.exe"), f"Got {res!r}")


class TestClassify(unittest.TestCase):
    def test_steam_url_classified_as_game(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "UnknownIndieTitle.url"
            p.write_text("[InternetShortcut]\nURL=steam://rungameid/999999\n", encoding="utf-8")
            target = resolve.shortcut_target(p)
            cat, src = classify.rule_classify("UnknownIndieTitle", p, target, False, {}, {})
            self.assertEqual(cat, "game")
            self.assertEqual(src, "rule:target")

    def test_steam_client_is_program_not_game(self):
        p = Path("Steam.lnk")
        cat, _ = classify.rule_classify(
            "Steam", p, r"C:\Program Files (x86)\Steam\steam.exe", False,
            {"company": "Valve Corporation"}, {},
        )
        self.assertEqual(cat, "program")

    def test_non_exe_extensions_beat_game_name_tokens(self):
        cat_pdf, _ = classify.rule_classify("원신 공략", Path("원신 공략.pdf"), "", False, {}, {})
        self.assertEqual(cat_pdf, "document")

        cat_mp4, _ = classify.rule_classify("배틀그라운드 리플레이", Path("배틀그라운드 리플레이.mp4"), "", False, {}, {})
        self.assertEqual(cat_mp4, "media")

        cat_zip, _ = classify.rule_classify("GTA_mods", Path("GTA_mods.zip"), "", False, {}, {})
        self.assertEqual(cat_zip, "archive")

        cat_txt, _ = classify.rule_classify("테라폼 메모", Path("테라폼 메모.txt"), "", False, {}, {})
        self.assertEqual(cat_txt, "document")

    def test_cache_version_upgrade_preserves_manual_only(self):
        with tempfile.TemporaryDirectory() as td:
            cp = Path(td) / "categories.json"
            cp.write_text(json.dumps({
                "old_rule": {"cat": "web", "src": "rule:ext"},
                "user_pick": {"cat": "game", "src": "manual"},
            }), encoding="utf-8")
            loaded = classify.load_cache(cp)
            self.assertNotIn("old_rule", loaded)
            self.assertIn("user_pick", loaded)
            self.assertEqual(loaded["user_pick"]["cat"], "game")


class TestLayoutAndPipeline(unittest.TestCase):
    def test_monitors_primary_first_even_with_left_secondary(self):
        raw = [
            (False, -1920, 0, 0, 1080),
            (True, 0, 0, 1920, 1080),
            (False, 1920, 0, 3840, 1080),
        ]
        sorted_m = layout._sort_monitors(list(raw))
        self.assertEqual(sorted_m[0], (0, 0, 1920, 1080))
        self.assertEqual(sorted_m[1], (-1920, 0, 0, 1080))
        self.assertEqual(sorted_m[2], (1920, 0, 3840, 1080))

    def test_assign_monitors_forced_and_cat_screen(self):
        mons = [(0, 0, 1920, 1080), (1920, 0, 3840, 1080)]
        items = [
            {"name": "Game1", "cat": "game", "x": 100, "y": 100},
            {"name": "Doc1", "cat": "document", "x": 2000, "y": 100},
            {"name": "App1", "cat": "program", "x": 2100, "y": 100},
        ]
        per = layout.assign_monitors_forced(items, mons, target=-1, cat_screen={"game": 1, "document": 0})
        self.assertEqual([i["name"] for i in per[0]], ["Doc1"])
        self.assertEqual({i["name"] for i in per[1]}, {"Game1", "App1"})

    def test_layout_modes_stay_within_work_area(self):
        work = (0, 0, 1920, 1040)
        cell = (120, 112)
        for mode_fn in (
            lambda its: layout.layout_grid(its, work, cols=6, cell=cell, cluster=True),
            lambda its: layout.layout_groups(its, work, cell=cell, cluster=True),
            lambda its: layout.layout_columns(its, work, cell=cell, cluster=True),
        ):
            items = [
                {"name": f"Item{i}", "cat": layout.ORDER[i % len(layout.ORDER)], "x": 0, "y": 0}
                for i in range(60)
            ]
            mode_fn(items)
            for it in items:
                self.assertGreaterEqual(it["tx"], work[0])
                self.assertLess(it["tx"], work[2])
                self.assertGreaterEqual(it["ty"], work[1])
                self.assertLess(it["ty"], work[3])

    def test_snapshot_v2_and_legacy_compat(self):
        with tempfile.TemporaryDirectory() as td:
            sp = Path(td) / "snapshot.json"
            items = [{"name": "A", "x": 10, "y": 20}, {"name": "B", "x": 130, "y": 20}]
            layout.snapshot(items, sp, meta={"auto_arrange": False, "spacing": [120, 112]})
            by_name = {"A": [{"index": 5}], "B": [{"index": 2}]}
            self.assertEqual(layout.restore(sp, by_name), [(5, 10, 20), (2, 130, 20)])
            self.assertEqual(layout.snapshot_meta(sp), {"auto_arrange": False, "spacing": [120, 112]})

            # Legacy list-only format still restores cleanly
            sp.write_text(json.dumps(items), encoding="utf-8")
            self.assertEqual(layout.restore(sp, by_name), [(5, 10, 20), (2, 130, 20)])
            self.assertEqual(layout.snapshot_meta(sp), {})

    def test_apply_layout_handles_zero_movable_items(self):
        fake_desk = mock.MagicMock()
        fake_desk.__enter__.return_value = fake_desk
        fake_desk.count.return_value = 1
        fake_desk.name.return_value = "Recycle Bin"
        fake_desk.position.return_value = (10, 10)
        fake_desk.window_origin.return_value = (0, 0)
        items = [{"index": 0, "name": "Recycle Bin", "x": 10, "y": 10, "cat": "system"}]
        with mock.patch.object(desk, "DesktopIcons", return_value=fake_desk), \
             mock.patch.object(layout, "monitors", return_value=[(0, 0, 1920, 1040)]):
            moved = pipeline.apply_layout(items)
            self.assertEqual(moved, 0)


class TestTrayAndCtypesSafety(unittest.TestCase):
    def test_hotkey_is_ctrl_alt_i(self):
        mods, vk = tray.HOTKEY
        self.assertEqual(mods, tray.MOD_ALT | tray.MOD_CONTROL)
        self.assertEqual(vk, ord("I"))

    def test_separator_constant_is_mf_separator(self):
        self.assertEqual(tray.MF_SEPARATOR, 0x0800)

    def test_ctypes_argtypes_and_restypes_64bit_safe(self):
        # desk.py
        self.assertIsNotNone(desk.SendMessageW.argtypes)
        self.assertEqual(desk.SendMessageW.restype, ctypes.c_ssize_t)
        self.assertIsNotNone(desk.kernel32.WriteProcessMemory.argtypes)
        self.assertIsNotNone(desk.kernel32.ReadProcessMemory.argtypes)
        self.assertIsNotNone(desk.kernel32.VirtualAllocEx.argtypes)
        self.assertIsNotNone(desk.kernel32.VirtualFreeEx.argtypes)
        self.assertIsNotNone(desk.kernel32.CloseHandle.argtypes)
        # layout.py
        self.assertIsNotNone(layout.user32.GetMonitorInfoW.argtypes)
        # tray.py
        self.assertEqual(tray.user32.DefWindowProcW.restype, ctypes.c_ssize_t)
        self.assertIsNotNone(tray.user32.CreatePopupMenu.restype)
        self.assertIsNotNone(tray.user32.DestroyMenu.argtypes)
        self.assertIsNotNone(tray.shell32.Shell_NotifyIconW.argtypes)


class TestI18n(unittest.TestCase):
    def test_all_33_languages_complete_and_placeholders_match(self):
        self.assertEqual(len(i18n.ORDER), 33)
        en_keys = set(i18n.STR["en"].keys())
        en_cats = set(i18n.CATS["en"].keys())
        en_modes = set(i18n.MODE_WORD["en"].keys())
        for code in i18n.ORDER:
            self.assertEqual(set(i18n.STR[code].keys()), en_keys, f"STR mismatch in {code}")
            self.assertEqual(set(i18n.CATS[code].keys()), en_cats, f"CATS mismatch in {code}")
            self.assertEqual(set(i18n.MODE_WORD[code].keys()), en_modes, f"MODE_WORD mismatch in {code}")
            self.assertIn(code, i18n.NAMES)
            for k, en_v in i18n.STR["en"].items():
                if isinstance(en_v, str):
                    en_ph = set(re.findall(r"\{[^}]+\}", en_v))
                    v_ph = set(re.findall(r"\{[^}]+\}", i18n.STR[code][k]))
                    self.assertEqual(en_ph, v_ph, f"Placeholder mismatch in {code}.{k}")

    def test_lang_detection_hungarian_and_chinese_sublangs(self):
        # Hungarian primary LANGID = 0x0e (14), sublang 1 -> 0x040e
        self.assertEqual(i18n.lang_from_lcid(0x040E), "hu")
        # zh-TW (0x0404), zh-CN (0x0804), zh-HK (0x0C04), zh-SG (0x1004), zh-MO (0x1404)
        self.assertEqual(i18n.lang_from_lcid(0x0404), "zh-TW")
        self.assertEqual(i18n.lang_from_lcid(0x0804), "zh-CN")
        self.assertEqual(i18n.lang_from_lcid(0x0C04), "zh-TW")
        self.assertEqual(i18n.lang_from_lcid(0x1004), "zh-CN")
        self.assertEqual(i18n.lang_from_lcid(0x1404), "zh-TW")

    def test_set_lang_base_zh_resolves_to_zh_cn(self):
        prev = i18n.LANG
        try:
            self.assertEqual(i18n.set_lang("zh"), "zh-CN")
            self.assertEqual(i18n.set_lang("zh-TW"), "zh-TW")
            self.assertEqual(i18n.set_lang("hu"), "hu")
        finally:
            i18n.set_lang(prev)


class TestAppLifecycle(unittest.TestCase):
    def test_single_instance_mutex_blocks_second_acquire(self):
        h1 = app._acquire_single_instance()
        self.assertIsNotNone(h1)
        try:
            h2 = app._acquire_single_instance()
            self.assertIsNone(h2)
        finally:
            k32 = ctypes.windll.kernel32
            k32.CloseHandle.argtypes = [ctypes.c_void_p]
            k32.CloseHandle(h1)


if __name__ == "__main__":
    unittest.main()
