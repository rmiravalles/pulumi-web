import tempfile
import unittest
from pathlib import Path

from site_builder import build_site


class SiteBuildTests(unittest.TestCase):
    def test_favicon_is_available_from_all_generated_pages(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            content = root / "content"
            content.mkdir()
            fundamentals = content / "fundamentals"
            fundamentals.mkdir()
            deeper_dive = content / "deeper-dive"
            deeper_dive.mkdir()
            (fundamentals / "projects.md").write_text("# Projects\n", encoding="utf-8")
            (deeper_dive / "stack-configuration.md").write_text("# Stack Configuration\n", encoding="utf-8")
            output = root / "site"
            build_site(content, output)

            for name, href in (
                ("index.html", "favicon.svg"),
                ("error.html", "favicon.svg"),
                ("fundamentals/projects.html", "../favicon.svg"),
                ("concepts/projects.html", "../favicon.svg"),
                ("deeper-dive/stack-configuration.html", "../favicon.svg"),
            ):
                with self.subTest(page=name):
                    page = (output / name).read_text(encoding="utf-8")
                    self.assertIn(f'<link rel="icon" type="image/svg+xml" href="{href}">', page)
                    self.assertTrue(((output / name).parent / href).is_file())

    def test_concept_pages_are_in_learning_order(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            content = root / "content"
            content.mkdir()
            fundamentals = content / "fundamentals"
            fundamentals.mkdir()
            deeper_dive = content / "deeper-dive"
            deeper_dive.mkdir()
            for name in (
                "stacks",
                "programs",
                "projects",
                "pulumi-vs-terraform",
                "what-is-pulumi",
                "what-is-infrastructure-as-code",
                "component-resources",
            ):
                (fundamentals / f"{name}.md").write_text(f"# {name.title()}\n", encoding="utf-8")
            (deeper_dive / "stack-configuration.md").write_text("# Stack Configuration\n", encoding="utf-8")
            output = root / "site"
            build_site(content, output)
            home = (output / "index.html").read_text(encoding="utf-8")
            self.assertLess(
                home.index('href="fundamentals/what-is-infrastructure-as-code.html"'),
                home.index('href="fundamentals/what-is-pulumi.html"'),
            )
            self.assertLess(
                home.index('href="fundamentals/what-is-pulumi.html"'),
                home.index('href="fundamentals/pulumi-vs-terraform.html"'),
            )
            self.assertLess(
                home.index('href="fundamentals/pulumi-vs-terraform.html"'),
                home.index('href="fundamentals/projects.html"'),
            )
            self.assertLess(home.index('href="fundamentals/projects.html"'), home.index('href="fundamentals/programs.html"'))
            self.assertLess(home.index('href="fundamentals/programs.html"'), home.index('href="fundamentals/stacks.html"'))
            self.assertLess(
                home.index('href="fundamentals/stacks.html"'),
                home.index('href="fundamentals/component-resources.html"'),
            )
            for number, name in enumerate(
                (
                    "what-is-infrastructure-as-code",
                    "what-is-pulumi",
                    "pulumi-vs-terraform",
                    "projects",
                    "programs",
                    "stacks",
                    "component-resources",
                ),
                1,
            ):
                with self.subTest(concept=name):
                    self.assertIn(
                        f'href="fundamentals/{name}.html"><span class="card-number">{number:02d} / FUNDAMENTALS</span>',
                        home,
                    )
            self.assertIn('href="deeper-dive/stack-configuration.html"', home)
            self.assertIn("DEEPER EXPLORATIONS / ARTICLE", (output / "deeper-dive" / "stack-configuration.html").read_text(encoding="utf-8"))

    def test_rebuild_keeps_published_inventory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            content = root / "content"
            content.mkdir()
            output = root / "site"
            build_site(content, output)
            snapshot = '{"available": true, "resources": []}'
            (output / "inventory.json").write_text(snapshot, encoding="utf-8")
            build_site(content, output)
            self.assertEqual((output / "inventory.json").read_text(encoding="utf-8"), snapshot)

    def test_build_renders_markdown_and_links_concept(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            content = root / "content"
            content.mkdir()
            (content / "projects.md").write_text(
                "# Projects\n\nA **project** groups your program.\n", encoding="utf-8"
            )
            output = root / "site"
            build_site(content, output)
            page = (output / "fundamentals" / "projects.html").read_text(encoding="utf-8")
            home = (output / "index.html").read_text(encoding="utf-8")
            self.assertIn("<strong>project</strong>", page)
            self.assertIn('href="fundamentals/projects.html"', home)

    def test_analytics_controls_and_script_are_available_on_each_page(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            content = root / "content"
            content.mkdir()
            (content / "projects.md").write_text("# Projects\n", encoding="utf-8")
            output = root / "site"
            build_site(content, output)

            for name, prefix in (("index.html", ""), ("fundamentals/projects.html", "../")):
                page = (output / name).read_text(encoding="utf-8")
                with self.subTest(page=name):
                    self.assertIn('id="analytics-consent"', page)
                    self.assertIn('id="analytics-settings"', page)
                    self.assertIn(f'src="{prefix}analytics.js"', page)
                    self.assertIn(f'data-config-url="{prefix}inventory.json"', page)
            self.assertTrue((output / "analytics.js").is_file())
            home = (output / "index.html").read_text(encoding="utf-8")
            for section in ("fundamentals", "deeper-dive", "infrastructure", "about"):
                self.assertIn(f'data-analytics-section="{section}"', home)

    def test_homepage_includes_about_section_and_contact_links(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            content = root / "content"
            content.mkdir()
            output = root / "site"
            build_site(content, output)
            home = (output / "index.html").read_text(encoding="utf-8")

            self.assertIn('href="index.html#about">About</a>', home)
            self.assertIn('id="about"', home)
            self.assertIn('href="mailto:miravalles@gmail.com"', home)
            self.assertIn('href="https://github.com/rmiravalles"', home)
            self.assertIn('href="https://www.linkedin.com/in/rodrigomiravalles/"', home)
            self.assertIn('aria-label="GitHub profile, rmiravalles"', home)
            self.assertIn('aria-label="LinkedIn profile, rodrigomiravalles"', home)
            self.assertEqual(home.count('class="contact-icon"'), 2)
            self.assertEqual(home.count('class="contact-icon" width="20" height="20"'), 2)
            self.assertIn('id="feedback-form"', home)
            self.assertIn('name="message"', home)
            self.assertIn('name="email"', home)
            self.assertIn('class="feedback-field"', home)
            self.assertIn('class="contact-link"', home)
            style = (output / "style.css").read_text(encoding="utf-8")
            self.assertIn(".feedback-section{display:grid", style)
            self.assertIn(".about-contact{display:grid", style)
            self.assertIn("site_builder.py", home)

    def test_rebuild_removes_deleted_entry(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            content = root / "content"
            content.mkdir()
            entry = content / "stacks.md"
            entry.write_text("# Stacks\n\nText.\n", encoding="utf-8")
            output = root / "site"
            build_site(content, output)
            entry.unlink()
            build_site(content, output)
            self.assertFalse((output / "fundamentals" / "stacks.html").exists())
            self.assertFalse((output / "concepts" / "stacks.html").exists())

    def test_entry_without_title_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            content = root / "content"
            content.mkdir()
            (content / "invalid.md").write_text("No title\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "heading"):
                build_site(content, root / "site")

    def test_empty_heading_is_not_taken_from_the_following_line(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            content = root / "content"
            content.mkdir()
            (content / "invalid.md").write_text("#\nParagraph\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "heading"):
                build_site(content, root / "site")


if __name__ == "__main__":
    unittest.main()
