import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from publish_black_pyramid import fidelity_result, grid_map, source_tokens, structured_source


class PublicationTests(unittest.TestCase):
    def test_structured_layout_retains_source_token_order(self):
        source = '1) Room\nThe note says "Read this".\n\nAppendix 1: Creature\nName: Example'
        rendered = structured_source(source)
        self.assertIn('class="encounter"', rendered)
        self.assertIn('class="stat-block"', rendered)
        self.assertEqual(fidelity_result(source, 'Original adventure text ' + source + ' Canonical cartography')['source_fidelity_pass'], True)

    def test_inn_ascii_preserves_explicit_wall_door_and_feature_glyphs(self):
        result = grid_map('---\\\n|+|', 'inn-fixture')
        self.assertGreater(len(result['walls']), 0)
        self.assertEqual(len(result['doors']), 1)
        self.assertEqual(result['features'][0]['label'], '+')


if __name__ == '__main__':
    unittest.main()
