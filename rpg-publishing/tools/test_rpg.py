import unittest
from rpg import import_ascii, validate_map, render_svg, validate_adventure, export_scene

class Tests(unittest.TestCase):
    def test_transcription(self):
        s='-----\n- 12\\\n--s--\n'; m=import_ascii(s,'test')
        self.assertEqual(m['source_text'],s)
        self.assertEqual(m['labels'],[{'id':'12','x':2,'y':1}])
        self.assertEqual(validate_map(m),[])
        self.assertIn('>12</text>',render_svg(m))
        m['rows'][0]='broken'; self.assertTrue(validate_map(m))
    def test_duplicates(self):
        self.assertTrue(validate_map(import_ascii('1 1','x')))
    def test_ambiguous_maps_not_exportable(self):
        with self.assertRaises(ValueError): export_scene(import_ascii('---','x'))
    def test_scoped_references(self):
        data={'encounters':[{'id':'inn:1'},{'id':'pyramid:1'}], 'maps':[{'room_ids':['pyramid:1','pyramid:2']}], 'dependencies':[{'from':'inn:1','to':'pyramid:9'}]}
        self.assertEqual(validate_adventure(data),['Map-only ID: pyramid:2','Unmapped encounter: inn:1','Unknown dependency endpoint: pyramid:9'])
    def test_scene(self):
        d={'geometry_status':'reviewed','review_evidence':'fixture','player_art_approved':True,'player_image':'map.png','grid_px':70,'image_width':140,'image_height':140,'wall_segments':[[0,0,140,0]],'doors':[[70,0,70,70]]}
        self.assertEqual(export_scene(d)['format'],'asc-neutral-scene-v1')
        d['doors']=[[0,0,200,0]]
        with self.assertRaises(ValueError): export_scene(d)

if __name__=='__main__':unittest.main()
