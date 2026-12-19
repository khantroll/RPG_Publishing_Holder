"""Synthetic regressions. No private book assets or fonts required."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).parent))
from complete import maps
from book_audit import references
from types import SimpleNamespace
from book import exact, Leaf, check_page, pdf
from publish_black_pyramid import fidelity_result, bookmark_errors


class BookTests(unittest.TestCase):
    def test_inn_scope_and_wrapped_reference(self):
        ms = SimpleNamespace(lines=['Room (3), room ten, room (10)', 'appendix', '2'])
        refs = references(ms,[Leaf('Test','',(1,1654))])
        self.assertEqual([(r['scope'],r['key']) for r in refs],
                         [('inn',3),('inn',10),('inn',10),('appendix',2)])

    def test_order_completeness_and_trailing_text(self):
        for actual in ('A C B', 'A B', 'A B C A', 'A A B C'):
            with self.assertRaises(ValueError):
                exact('A B C', actual, 'page')
            self.assertFalse(fidelity_result('A B C','Original adventure text '+actual+
                                             ' Canonical cartography')['source_fidelity_pass'])

    def test_unexpected_player_text_even_when_template_contains_it(self):
        with pdf.open() as doc:
            page = doc.new_page(width=612, height=792)
            page.insert_text((50,80),'Letter')
            check_page(page,Leaf('Letter','Letter',handout='Letter'))
            page.insert_text((50,100),'Trigger')
            with self.assertRaisesRegex(ValueError,'player allowlist'):
                check_page(page,Leaf('Letter','Letter Trigger',handout='Letter'))
            self.assertTrue(bookmark_errors(doc))

    def test_entrance_not_lost_and_door_exactly_on_wall(self):
        with patch.dict(maps.MAPS, {'floor-1':(1,4,0,7)}):
            data = maps.trace(['-------','-1 - 2-','-  =  -','-  ----'],'floor-1','fixture')
        self.assertIn('room-1', [r['id'] for r in data['regions']])
        door, = data['doors']
        self.assertEqual(door['at'],[3.5,2.5])
        self.assertEqual(door['orientation'],0)
        wall = next(w for w in data['walls'] if w['id']==door['wall_id'])
        self.assertEqual(wall['from'],[3.5,2])
        self.assertEqual(wall['to'],[3.5,3])
        for theme in maps.PALETTE:
            root = ET.fromstring(maps.plate(data,theme))
            self.assertTrue(root.findall('.//{*}clipPath/{*}path'))
            self.assertFalse(root.findall('.//{*}clipPath/{*}g'))

    def test_inn_door_bed_and_window_are_distinct(self):
        with patch.dict(maps.MAPS, {'inn-room-3':(1,5,0,6)}):
            data = maps.trace(['---/--','|=  =|','|    |','| == |','---w--'],'inn-room-3','fixture')
        self.assertEqual(len(data['doors']),1)
        self.assertEqual(data['doors'][0]['orientation'],90)
        self.assertEqual([f['label'] for f in data['features']],list('====w'))
        self.assertEqual(data['height'],5)


if __name__=='__main__':
    unittest.main()
