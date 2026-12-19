"""Synthetic checks only: the manuscript is private and is never needed here."""
import sys
import tempfile
import unittest
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parents[1]/'geometry'))
import design_sample as design
import publish_black_pyramid as publish
from cartography import render

CHROME = Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
ROWS = ['------', '-1=a -', '---\\--', '-  2 -', '-   --']


class DesignSampleTests(unittest.TestCase):
    def test_floor_cells_respect_walls_doors_and_openings(self):
        closed = design.floor_cells(ROWS)
        self.assertTrue({(1, 1), (2, 1), (3, 2)} <= closed)
        self.assertNotIn((1, 3), closed)  # open bottom edge leaks, so it counts as outside
        opened = design.floor_cells(ROWS, ((1, 4), (2, 4), (3, 4)))
        self.assertIn((1, 3), opened)
        self.assertNotIn((0, 0), opened)

    def test_smart_quotes_are_reversible_and_keep_measurements(self):
        text = '"Spell" (\'Wrap\') don\'t 6\' 1" thick. \'Till 1113213211"'
        self.assertEqual(design.plain(design.smart(text)), text)
        self.assertIn('6\' 1" thick', design.smart(text))

    def test_map_errors_detects_blank_map(self):
        with pymupdf.open() as doc:
            page = doc.new_page(width=612, height=792)
            errors = design.map_errors(page, ROWS, design.floor_cells(ROWS))
        self.assertTrue(any('wrong colour' in e for e in errors))
        self.assertTrue(any('label 1 missing' in e for e in errors))

    def test_map_errors_checks_door_type_and_stray_doors(self):
        cells = design.floor_cells(ROWS)
        def errors(drawn):
            art = design.floor_svg(drawn, cells).replace('font-family="Label"', 'font-family="sans-serif"')
            with pymupdf.open(stream=art.encode(), filetype='svg') as svg, pymupdf.open('pdf', svg.convert_to_pdf()) as source, pymupdf.open() as doc:
                page = doc.new_page(width=612, height=792)
                page.draw_rect(page.rect, color=None, fill=(.12, .43, .58))
                area = pymupdf.Rect(0, 0, len(ROWS[0])*design.CELL, len(ROWS)*design.CELL) + (design.MAP_X, design.MAP_Y)*2
                page.show_pdf_page(area, source, 0)
                return [e for e in design.map_errors(page, ROWS, cells) if 'door' in e or 'mark' in e]
        self.assertEqual(errors(ROWS), [])
        self.assertTrue(errors([row.replace('=', '\\') for row in ROWS]))
        self.assertTrue(errors([row.replace('2 -', '2=-') for row in ROWS]))

    def test_occurrences_finds_omission_and_duplication(self):
        self.assertEqual(design.occurrences(list('abc'), list('xabcabc')), 2)
        self.assertEqual(design.occurrences(list('abc'), list('xacb')), 0)


class FinalPdfTests(unittest.TestCase):
    def test_one_blank_room_fails_the_tile_comparison(self):
        good = Image.new('RGB', (400, 400), 'white')
        bad = good.copy()
        ImageDraw.Draw(bad).rectangle((200, 200, 240, 240), fill='#1f6f94')
        self.assertGreater(publish.tile_error(bad, good), 36)
        self.assertEqual(publish.tile_error(good, good), 0)

    def test_wrong_bookmark_destination_is_reported(self):
        with pymupdf.open() as doc:
            for title in ('Contents', 'Canonical cartography'):
                doc.new_page().insert_text((72, 90), title, fontsize=25)
            doc.set_toc([[1, 'Canonical cartography', 1]])
            self.assertEqual(len(publish.bookmark_errors(doc, ('Canonical cartography',))), 1)
            doc.set_toc([[1, 'Canonical cartography', 2]])
            self.assertEqual(publish.bookmark_errors(doc, ('Canonical cartography',)), [])

    @unittest.skipUnless(CHROME.exists(), 'Chrome is the PDF backend under test')
    def test_chrome_prints_canonical_map_like_cairosvg(self):
        import cairosvg
        data = {'schema_version': 1, 'id': 'f', 'title': 'Fixture', 'status': 'draft', 'source': 'synthetic', 'width': 24, 'height': 16, 'grid': 1,
                'regions': [{'id': 'r', 'kind': 'polygon', 'points': [[1, 1], [23, 1], [23, 15], [1, 15]]}], 'walls': [], 'doors': [], 'features': [],
                'labels': [{'text': '1', 'at': [12, 8]}]}
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            svg = render(data, 'classic-blue')
            cairosvg.svg2png(bytestring=svg.encode(), write_to=str(folder/'map.png'), scale=2)
            for name, text, expected in (('good', svg, True), ('broken', svg.replace('<clipPath id="floor">', '<clipPath id="floor"><g>').replace('</clipPath>', '</g></clipPath>'), False)):
                (folder/f'{name}.svg').write_text(text, encoding='utf-8')
                (folder/f'{name}.html').write_text(f'<style>img{{width:100%}}</style><h2>Map</h2><img src="{name}.svg">', encoding='utf-8')
                publish.chrome_pdf(folder/f'{name}.html', folder/f'{name}.pdf')
                with pymupdf.open(folder/f'{name}.pdf') as doc:
                    self.assertEqual(publish.map_pixel_check(doc, {'Map': folder/'map.png'})[0]['pass'], expected)


if __name__ == '__main__':
    unittest.main()
