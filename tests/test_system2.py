import time
import unittest

from token_tv.display import STYLES, render_page
from token_tv.sample import D, H, snapshot
from token_tv.themes import RENDERERS, SYS_BLACK, SYS_WHITE, render_system2


def data(*accounts, status=None):
    snap = snapshot(time.time(), list(accounts))
    for key, value in (status or {}).items():
        snap['accounts'][key]['status'] = value
    return snap


CLAUDE = ('claude_a', 'CLAUDE A', 'claude', [('5H', 41, 2 * H), ('WEEK', 86, 3 * D)])
CASES = [
    [CLAUDE],
    [('claude_a', 'CLAUDE A', 'claude', [('WEEK', 86, 13 * D)])],
    [('grok_a', 'GROK A', 'grok', [])],
    [CLAUDE, ('codex_a', 'CODEX A', 'codex', [('WINDOW', 30, 6 * D)])],
    [CLAUDE, ('codex_a', 'CODEX A', 'codex', [('WEEK', 91, D)]), ('grok_a', 'GROK A', 'grok', [('BUDGET', 18, 12 * D)])],
    [CLAUDE, ('claude_b', 'CLAUDE B', 'claude', [('WEEK', 12, 12 * D)]), ('codex_a', 'CODEX A', 'codex', [('WEEK', 97, H)]),
     ('grok_a', 'GROK A', 'grok', [])],
]


class System2Tests(unittest.TestCase):
    def test_listed_as_a_style(self):
        self.assertIn('system2', STYLES)
        self.assertIs(RENDERERS['system2'], render_system2)
        self.assertTrue(render_page(data(CLAUDE), style='system2').startswith(b'\xff\xd8'))

    def test_every_account_count_renders_a_one_bit_clock_frame(self):
        for accounts in CASES:
            with self.subTest(count=len(accounts), shape=accounts[-1][3]):
                image = render_system2(data(*accounts, status={'claude_b': 'stale'} if len(accounts) == 4 else None))
                self.assertEqual(image.size, (240, 240))
                self.assertLessEqual(set(image.getdata()), {SYS_BLACK, SYS_WHITE})

    def test_an_old_reading_looks_different_from_a_fresh_one(self):
        accounts = [('claude_a', 'CLAUDE A', 'claude', [('WEEK', 60, 3 * D)])]
        self.assertNotEqual(render_system2(data(*accounts)).tobytes(),
                            render_system2(data(*accounts, status={'claude_a': 'stale'})).tobytes())

    def test_more_use_draws_a_darker_gauge(self):
        def ink(used):
            image = render_system2(data(('codex_a', 'CODEX A', 'codex', [('WEEK', used, D)]),
                                        ('grok_a', 'GROK A', 'grok', [('BUDGET', 0, D)]),
                                        ('claude_a', 'CLAUDE A', 'claude', [('WEEK', 0, D)])))
            return sum(1 for p in image.getdata() if p == SYS_BLACK)
        self.assertLess(ink(30), ink(65))
        self.assertLess(ink(65), ink(95))


if __name__ == '__main__':
    unittest.main()
