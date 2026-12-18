import unittest

from black_pyramid_collection import inferred_map, traced_map
from cartography import validate


class CollectionTests(unittest.TestCase):
    def test_source_grid_conversion_preserves_keyed_labels_and_glyphs(self):
        raw={'width':8,'height':5,'rows':['--------','- 1 \\s-','-  2  -','--------'],
             'labels':[{'id':'1','x':2,'y':1},{'id':'2','x':3,'y':2}],
             'source_sha256':'fixture'}
        result=inferred_map(raw,2)
        validate(result)
        self.assertEqual([label['text'] for label in result['labels']],['1','2'])
        self.assertEqual(len(result['doors']),2)
        self.assertEqual(result['doors'][1]['type'],'secret')
        self.assertEqual(result['provenance']['confidence'],'inferred')

    def test_traced_map_polygonizes_wall_network_and_attaches_doors(self):
        raw={'width':8,'height':5,'rows':['--------','- 1  \\-','-  2   -','--------'],
             'labels':[{'id':'1','x':2,'y':1},{'id':'2','x':3,'y':2}],
             'source_sha256':'fixture'}
        svg='''<svg viewBox="0 0 192 120"><path d="M 0 0 L 192 0" stroke-width="3.2"/><path d="M 192 0 L 192 120" stroke-width="3.2"/><path d="M 192 120 L 0 120" stroke-width="3.2"/><path d="M 0 120 L 0 0" stroke-width="3.2"/><path d="M 96 0 L 96 120" stroke-width="3.2"/></svg>'''
        result=traced_map(raw,svg,2)
        validate(result)
        self.assertGreaterEqual(len(result['regions']),2)
        self.assertGreater(len(result['walls']),0)
        self.assertEqual([label['text'] for label in result['labels']],['1','2'])


if __name__ == '__main__': unittest.main()
