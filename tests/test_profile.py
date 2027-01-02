import importlib.util
import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('profile_renderer', ROOT / 'scripts/profile.py')
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / 'data/profile.json').read_text())

    def test_valid_svg_and_reduced_motion_all_tiers_and_themes(self):
        panels = ['intro', 'projects-header', 'activity'] + [f'project-{pr["slug"]}' for pr in p.PROJECTS]
        for theme in ('dark', 'light'):
            for tier in ('desktop', 'compact', 'mobile'):
                for panel in panels:
                    svg = p.render(self.data, tier=tier, panel=panel, theme=theme)
                    root = ET.fromstring(svg)
                    if panel == 'intro':
                        self.assertNotIn('ONLINE', svg)
                        self.assertNotIn('FOCUS', svg)
                    if panel == 'activity':
                        self.assertIn('prefers-reduced-motion', svg)
                        self.assertIn('LONGEST STREAK', svg)
                    for a in root.iter('{http://www.w3.org/2000/svg}animate'):
                        values = a.attrib['values'].split(';')
                        times = list(map(float, a.attrib['keyTimes'].split(';')))
                        self.assertEqual(len(values), len(times))
                        self.assertEqual(times[0], 0)
                        self.assertEqual(times[-1], 1)
                        self.assertEqual(times, sorted(times))

    def test_inline_hero_row_fits_desktop_and_compact(self):
        for theme in ('dark', 'light'):
            for tier, max_w in (('desktop', 831), ('compact', 610)):
                intro_root = ET.fromstring(p.render(self.data, tier=tier, panel='intro', theme=theme))
                intro_w = int(intro_root.attrib['width'])
                intro_h = int(intro_root.attrib['height'])
                total_w = intro_w
                for contact in p.CONTACTS:
                    c_root = ET.fromstring(p.render_contact(contact, tier=tier, theme=theme))
                    self.assertEqual(int(c_root.attrib['height']), intro_h)
                    total_w += int(c_root.attrib['width'])
                self.assertLessEqual(total_w + 16, max_w)

    def test_contact_keys_fit_single_mobile_row_both_themes(self):
        for theme in ('dark', 'light'):
            total_width = 0
            for contact in p.CONTACTS:
                root = ET.fromstring(p.render_contact(contact, tier='mobile', theme=theme))
                self.assertEqual(int(root.attrib['height']), 30)
                total_width += int(root.attrib['width'])
            self.assertLessEqual(total_width + 16, 360)

    def test_dual_theme_palettes_differ(self):
        dark_svg = p.render(self.data, tier='desktop', panel='intro', theme='dark')
        light_svg = p.render(self.data, tier='desktop', panel='intro', theme='light')
        self.assertIn('#15181e', dark_svg)
        self.assertIn('#f4f3ee', light_svg)

    def test_project_logos_embedded_where_available(self):
        monelu_svg = p.render(self.data, tier='desktop', panel='project-monelu')
        vidloom_svg = p.render(self.data, tier='desktop', panel='project-vidloom')
        prep_svg = p.render(self.data, tier='desktop', panel='project-interview-prep')
        self.assertIn('#15284C', monelu_svg)
        self.assertIn('#E7402E', vidloom_svg)
        self.assertNotIn('#E7402E', prep_svg)

    def test_readme_is_fluid_dual_theme_with_inline_contacts(self):
        md = p.readme(self.data)
        self.assertIn('width="100%"', md)
        self.assertIn('width="32.2%"', md)
        self.assertIn('(prefers-color-scheme: light)', md)
        self.assertIn('contact-portfolio-compact.svg', md)
        self.assertIn('contact-portfolio-light-mobile.svg', md)
        self.assertIn('project-vidloom-light.svg', md)
        self.assertIn('<a href="https://github.com/Walid-peach/Vidloom"><picture>', md)
        self.assertIn('- [VidLoom](https://github.com/Walid-peach/Vidloom) — local video & voice studio', md)
        self.assertNotIn('Private repo', md)
        self.assertNotIn('wootd', md)
        self.assertIn('longest contribution streak', md)

    def test_vidloom_card_is_live_and_clickable(self):
        for theme in ('dark', 'light'):
            svg = p.render(self.data, tier='desktop', panel='project-vidloom', theme=theme)
            self.assertIn('>LIVE<', svg)
            self.assertIn('>OPEN ↗<', svg)
            self.assertNotIn('>LOCAL<', svg)
            mobile_svg = p.render(self.data, tier='mobile', panel='project-vidloom', theme=theme)
            self.assertIn('>LIVE<', mobile_svg)
            self.assertIn('>↗<', mobile_svg)

    def test_ball_stays_inside_playfield_and_hits_only_active_bricks(self):
        bricks = [{'x': c * 15, 'y': r * 15, 'size': 11, 'count': (c + r) % 2}
                  for c in range(40) for r in range(7)]
        frames, hits, pw, py = p.simulate(bricks, 600, 250)
        self.assertTrue(hits)
        for x, y, paddle in frames:
            self.assertTrue(0 <= x <= 600 and 0 <= y <= 250)
            self.assertTrue(0 <= paddle <= 600 - pw)
        self.assertTrue(all(bricks[i]['count'] > 0 for i in hits))

    def test_language_accounting_includes_other(self):
        parts = p.language_parts({'Jupyter Notebook': 1000, 'Python': 20, 'TypeScript': 30, 'HTML': 10, 'CSS': 5, 'Go': 2})
        self.assertEqual(sum(v for _, v in parts), 67)
        self.assertNotIn('Jupyter Notebook', dict(parts))
        self.assertEqual(parts[-1], ('Other', 7))

    def test_longest_streak_picks_peak_run_and_handles_gaps(self):
        data = {'updated': '2026-09-12', 'weeks': [{'contributionDays': [
            {'date': '2026-09-01', 'contributionCount': 2},
            {'date': '2026-09-02', 'contributionCount': 4},
            {'date': '2026-09-03', 'contributionCount': 1},
            {'date': '2026-09-04', 'contributionCount': 0},
            {'date': '2026-09-05', 'contributionCount': 5},
            {'date': '2026-09-06', 'contributionCount': 3},
            {'date': '2026-09-08', 'contributionCount': 7},
            {'date': '2026-09-09', 'contributionCount': 0},
        ]}]}
        self.assertEqual(p.longest_streak(data), 3)
        data['weeks'][0]['contributionDays'].extend([
            {'date': '2026-09-10', 'contributionCount': 1},
            {'date': '2026-09-11', 'contributionCount': 1},
            {'date': '2026-09-12', 'contributionCount': 1},
            {'date': '2026-09-13', 'contributionCount': 1},
        ])
        self.assertEqual(p.longest_streak(data), 4)
        for d in data['weeks'][0]['contributionDays']:
            d['contributionCount'] = 0
        self.assertEqual(p.longest_streak(data), 0)

    def test_empty_activity_and_languages_are_supported(self):
        self.data['languages'] = {}
        for w in self.data['weeks']:
            for d in w['contributionDays']:
                d['contributionCount'] = 0
        for theme in ('dark', 'light'):
            ET.fromstring(p.render(self.data, theme=theme))


if __name__ == '__main__':
    unittest.main()
