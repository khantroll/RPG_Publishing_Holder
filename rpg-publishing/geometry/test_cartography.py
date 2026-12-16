import copy, unittest, xml.etree.ElementTree as ET
from cartography import THEMES, SYMBOLS, render, validate, digest
from demo import fixture

class GeometryTests(unittest.TestCase):
    def test_styles_preserve_geometry(self):
        m=fixture(); h=digest(m); base=None; ns={'s':'http://www.w3.org/2000/svg'}
        for t in THEMES:
            root=ET.fromstring(render(m,t)); self.assertEqual(digest(m),h)
            self.assertIn(h,root.find('s:desc',ns).text)
            geometry=[ET.tostring(n) for n in root.find('s:defs/s:clipPath',ns)]
            if base is None: base=geometry
            else: self.assertEqual(base,geometry)
    def test_out_of_bounds(self):
        m=fixture();m['features'][0]['at']=[-1,0]
        with self.assertRaises(ValueError):validate(m)
    def test_self_intersection(self):
        m=fixture();m['regions'][0]['points']=[[1,1],[6,6],[1,6],[5,1]]
        with self.assertRaises(ValueError):validate(m)
    def test_duplicate_labels(self):
        m=fixture();m['labels'].append(copy.deepcopy(m['labels'][0]))
        with self.assertRaises(ValueError):validate(m)
    def test_invalid_circle(self):
        m=fixture();m['regions'].append({'kind':'circle','center':[0,0],'radius':2})
        with self.assertRaises(ValueError):validate(m)
    def test_legend_uses_only_present_features(self):
        m=fixture();m['features']=[{'kind':'door','at':[2,2]}];s=render(m)
        self.assertIn('>door</text>',s);self.assertNotIn('>pillar</text>',s)
    def test_escape(self):
        m=fixture();m['labels'][0]['text']='<script>';root=ET.fromstring(render(m))
        self.assertFalse(any(n.tag.endswith('script') for n in root.iter()))
    def test_unknown_symbol(self):
        m=fixture();m['features'][0]['kind']='invalid'
        with self.assertRaises(ValueError):validate(m)
if __name__=='__main__':unittest.main()
