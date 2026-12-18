import unittest

from black_pyramid_collection import inferred_map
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


if __name__ == '__main__': unittest.main()
