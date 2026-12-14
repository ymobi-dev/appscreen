import os
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import engine


class DeviceMockupTest(unittest.TestCase):
    def test_every_store_locale_has_an_asset_folder(self):
        store_locales = {
            "pt-BR", "pt-PT", "en-US", "en-GB", "en-AU", "en-CA", "en-IN",
            "en-SG", "en-ZA", "es-419", "es-ES", "es-US", "fr-CA", "fr-FR",
            "id", "fil", "de-DE", "sw", "vi", "it-IT", "nl-NL", "sv-SE",
            "pl-PL", "uk-UA", "ru-RU", "am", "ar-SA", "ro-RO", "ko-KR",
        }
        self.assertEqual(store_locales - engine.LOCALE_TO_FOLDER.keys(), set())

    def test_portuguese_portugal_uses_its_own_screenshot_assets(self):
        self.assertEqual(engine.LOCALE_TO_FOLDER["pt-PT"], "pt-PT")

    def test_year_phrase_stays_together_on_second_headline_line(self):
        font, _ = engine.get_fonts("pt-BR")
        canvas = engine.Image.new("RGB", (engine.WIDTH, engine.HEIGHT))
        draw = engine.ImageDraw.Draw(canvas)
        title = "Leia a Bíblia em **1\u00a0ano**"

        lines = engine.wrap_text(
            engine.expand_bold_spans(title), draw, font, engine.TEXT_WIDTH
        )

        self.assertEqual(lines, ["Leia a Bíblia em", "**1\u00a0ano**"])

    def test_ios_screens_use_the_same_angle_and_zoom_presets(self):
        for slide in range(8):
            with self.subTest(slide=slide):
                self.assertEqual(
                    engine.IOS_SLIDE_CONFIGS[slide],
                    engine.SLIDE_CONFIGS[slide],
                )

    def test_single_device_slides_match_the_proposal_scale_and_angle(self):
        for slide in (0, 1, 2, 3, 5, 6, 7):
            with self.subTest(slide=slide):
                self.assertEqual(engine.SLIDE_CONFIGS[slide]["scale"], 0.72)
                self.assertEqual(engine.SLIDE_CONFIGS[slide]["angle"], 0)

    def test_widget_slide_uses_only_its_plan_screenshot(self):
        names = (
            "Home.png",
            "IA Versiculo.png",
            "Widget.png",
            "Lista de Devocionais.png",
            "Bíblia em Áudio.png",
            "Devocional por Partes.png",
            "Biblia.png",
            "Compartilhar Versiculo.png",
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            for platform in ("ios", "android"):
                asset_dir = root / f"assets/{platform}/pt"
                asset_dir.mkdir(parents=True)
                for name in (*names, "Widget Lock.png", "Widgets.png"):
                    (asset_dir / name).write_bytes(b"image")
            (root / "biblia365-translations.json").write_text(
                json.dumps({"pt-BR": {"slides": [["title", "subtitle"]] * 8}}),
                encoding="utf-8",
            )
            calls = {"ios": [], "android": []}
            with patch.object(engine, "APP_ROOT", str(root)), patch.object(
                engine, "ASSETS_DIR", str(root / "assets")
            ), patch.object(engine, "BASE_OUTPUT_DIR", str(root / "output")), patch.object(
                engine, "process_screenshot", side_effect=lambda *args, **kwargs: calls[kwargs["platform"]].append((args[1], kwargs.get("secondary_input_path")))
            ):
                engine.run_factory(target_platform="ios", target_locale="pt-BR")
                engine.run_factory(target_platform="android", target_locale="pt-BR")

        self.assertEqual([call for call in calls["ios"] if call[0] == 4], [(4, None)])
        self.assertEqual([call for call in calls["android"] if call[0] == 4], [(4, None)])

    def test_regenerating_existing_output_replaces_its_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "slide.png"
            engine.Image.new("RGB", (8, 8), "white").save(output)
            original_inode = output.stat().st_ino

            with patch.object(engine, "draw_brand_background"), patch.object(
                engine, "get_fonts", return_value=(None, None)
            ), patch.object(engine, "draw_text_block", return_value=0):
                engine.process_screenshot(
                    "pt-BR", 0, "", "", "missing.png", str(output)
                )

            self.assertNotEqual(output.stat().st_ino, original_inode)

    def test_ios_mockup_can_hide_dynamic_island(self):
        screen = engine.Image.new("RGB", (400, 800), (240, 240, 240))
        with patch.object(engine.Image, "open", return_value=screen), patch.dict(
            os.environ, {"B365_HIDE_DYNAMIC_ISLAND": "1"}
        ):
            layer = engine._build_device_layer("screen.png", 400, platform="ios")

        self.assertEqual(layer.getpixel((250, 90))[:3], (240, 240, 240))

    def test_ios_mockup_keeps_dynamic_island_by_default(self):
        screen = engine.Image.new("RGB", (400, 800), (240, 240, 240))
        with patch.object(engine.Image, "open", return_value=screen), patch.dict(os.environ, {}, clear=True):
            layer = engine._build_device_layer("screen.png", 400, platform="ios")

        self.assertEqual(layer.getpixel((250, 90))[:3], (10, 10, 10))


if __name__ == "__main__":
    unittest.main()
