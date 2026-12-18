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
    def test_door_orientation_and_provenance(self):
        m=fixture(); m['doors']=[{'at':[7,2.5],'orientation':90,'opening':'single',
            'provenance':{'confidence':'inferred','source_span':'fixture door'}}]
        self.assertTrue(validate(m))
        self.assertIn('>D</text>', render(m))

    def test_invalid_door_orientation(self):
        m=fixture(); m['doors']=[{'at':[7,2.5],'orientation':360}]
        with self.assertRaises(ValueError): validate(m)

    def test_colliding_labels(self):
        m=fixture(); m['labels'][1]['at']=m['labels'][0]['at']
        with self.assertRaises(ValueError): validate(m)

    def test_structured_wall_and_scale(self):
        m=fixture(); m['walls']=[{'from':[7,2],'to':[7,3],
            'provenance':{'confidence':'confirmed'}}]
        m['scale']={'units_per_grid':5,'unit':'feet'}
        self.assertTrue(validate(m))

    def test_themes_keep_all_authoritative_feature_coordinates(self):
        m=fixture(); expected=(m['regions'],m['walls'],m['features'],m['labels'])
        for t in THEMES:
            render(m,t)
            self.assertEqual((m['regions'],m['walls'],m['features'],m['labels']), expected)

    def test_missing_fields_are_validation_errors(self):
        with self.assertRaises(ValueError): validate({'schema_version':1})
if __name__=='__main__':unittest.main()
