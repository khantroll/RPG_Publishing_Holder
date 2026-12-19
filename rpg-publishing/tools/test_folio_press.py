"""Synthetic fixture tests for the independent HTML book and ink tracing utilities."""
import tempfile
import unittest
from pathlib import Path

import pymupdf as pdf
from PIL import Image

from folio_press import Page, audit, compare, reconstruct, trace, visible, map_check


class PressTests(unittest.TestCase):
    def test_all_copy_in_order(self):
        self.assertIsNone(compare('A & B',visible('<b>A</b> &amp; B')))
        for altered in ['A B','A & A & B','B & A','A & B!','A &']:
            self.assertIsNotNone(compare('A & B',altered))

    def test_indexed_pixel_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            im = Image.new('RGB',(36,22),'white')
            for x in range(0,36,2):
                im.putpixel((x,x%22),(10,90,180))
            for p in [(0,0),(35,21),(34,21)]:
                im.putpixel(p,(1,2,3))
            reconstruct(im,Path(folder)/'test')
            with Image.open(Path(folder)/'test.png') as out:
                self.assertEqual(im.tobytes(),out.convert('RGB').tobytes())

    def test_refuse_photographs(self):
        im = Image.new('RGB',(300,1))
        im.putdata([(i%256,i//256,0) for i in range(300)])
        with self.assertRaises(ValueError):
            trace(im)

    def test_hidden_map_fails_after_export(self):
        with tempfile.TemporaryDirectory() as folder, pdf.open() as doc:
            path=Path(folder)/'black.png'
            Image.new('RGB',(120,120),'black').save(path)
            page=doc.new_page()
            rect=pdf.Rect(50,50,170,170)
            page.insert_image(rect,filename=str(path))
            errors=[]
            map_check(page,[path],errors)
            self.assertFalse(errors)
            page.draw_rect(rect,fill=(1,1,1))
            map_check(page,[path],errors)
            self.assertTrue(errors)

    def test_sparse_plan_needs_distinct_visible_copies(self):
        with tempfile.TemporaryDirectory() as folder, pdf.open() as doc:
            path=Path(folder)/'plan.png'
            plan=Image.new('RGB',(120,120),'white')
            plan.paste('black',(30,30,90,34))
            plan.save(path)
            page=doc.new_page()
            rect=pdf.Rect(50,50,170,170)
            page.insert_image(rect,filename=str(path))
            errors=[]
            map_check(page,[path,path],errors)
            self.assertEqual(errors,['page 1: missing or changed map plan.png'])
            page.insert_image(pdf.Rect(200,50,320,170),filename=str(path))
            page=doc.reload_page(page)  # Drop cached pre-insertion image metadata.
            errors.clear()
            map_check(page,[path,path],errors)
            self.assertFalse(errors)
            page.draw_rect(rect,fill=(1,1,1),color=None)
            map_check(page,[path,path],errors)
            self.assertEqual(errors,['page 1: printed map mismatch plan.png'])

    def test_missing_navigation_and_spoilers_fail(self):
        with tempfile.TemporaryDirectory() as folder:
            dest=Path(folder)/'doc.pdf'
            with pdf.open() as doc:
                doc.new_page(width=612,height=792).insert_text((50,50),'Note secret')
                doc.save(dest)
            with self.assertRaises(ValueError) as caught:
                audit(dest,[Page('Note','Note secret','Note',player='Note')],[[1,'Note',1]],[])
            self.assertIn('bookmarks',str(caught.exception))
            self.assertIn('player content',str(caught.exception))


if __name__=='__main__':
    unittest.main()
