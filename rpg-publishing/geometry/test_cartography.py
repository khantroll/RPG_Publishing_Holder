import copy, json, unittest, xml.etree.ElementTree as ET
from io import BytesIO
from pathlib import Path
from cartography import THEMES, SYMBOLS, adjacency, normalize_winding, physically_validated_adjacency, render, validate, digest
from demo import fixture

class GeometryTests(unittest.TestCase):
    def architectural_fixture(self):
        return {'schema_version':1,'id':'architectural','title':'Architectural Test','status':'draft','source':'rights-cleared synthetic fixture','width':10,'height':8,'grid':2,'grid_origin':[.5,.5],
            'regions':[{'id':'west','kind':'polygon','points':[[1,1],[6,1],[6,6],[1,6]],'holes':[[[2,2],[3,2],[3,3],[2,3]]]}, {'id':'east','kind':'polygon','points':[[5,1],[9,1],[9,6],[5,6]]}],
            'walls':[{'id':'partition','from':[5,1.5],'to':[5,5.5],'regions':['west','east']}],
            'doors':[{'at':[5,3.5],'wall_id':'partition','offset':2,'width':1,'orientation':0,'opening':'single','provenance':{'confidence':'confirmed'}}],
            'features':[{'kind':'pillar','at':[7,3],'angle':45,'provenance':{'confidence':'confirmed'}}],
            'labels':[{'text':'W','at':[3.5,4]},{'text':'E','at':[7,4]}],
            'connections':[{'id':'west-east','from':'west','to':'east','kind':'traversable'}],
            'scale':{'units_per_grid':5,'unit':'feet'}}

    def test_styles_preserve_geometry(self):
        m=fixture(); h=digest(m); base=None; ns={'s':'http://www.w3.org/2000/svg'}
        for t in THEMES:
            root=ET.fromstring(render(m,t)); self.assertEqual(digest(m),h)
            self.assertIn(h,root.find('s:desc',ns).text)
            geometry=[ET.tostring(n) for n in root.find('s:defs/s:clipPath',ns)]
            if base is None: base=geometry
            else: self.assertEqual(base,geometry)
    def test_clip_path_has_only_children_browsers_accept(self):
        root=ET.fromstring(render(fixture())); clip=root.find('.//{http://www.w3.org/2000/svg}clipPath')
        self.assertTrue(len(clip)); self.assertLessEqual({n.tag.split('}')[1] for n in clip},{'path','circle'})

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
        self.assertIn('data-door-type="single"', render(m))

    def test_invalid_door_orientation(self):
        m=fixture(); m['doors']=[{'at':[7,2.5],'orientation':360}]
        with self.assertRaises(ValueError): validate(m)

    def test_colliding_labels(self):
        m=fixture(); m['labels'][1]['at']=m['labels'][0]['at']
        with self.assertRaises(ValueError): validate(m)

    def test_structured_wall_and_scale(self):
        m=fixture(); m['doors']=[]; m['walls']=[{'from':[7,2],'to':[7,3],
            'provenance':{'confidence':'confirmed'}}]
        m['scale']={'units_per_grid':5,'unit':'feet'}
        self.assertTrue(validate(m))

    def test_themes_keep_all_authoritative_feature_coordinates(self):
        m=fixture(); expected=copy.deepcopy((m['regions'],m['walls'],m['features'],m['labels']))
        for t in THEMES:
            render(m,t)
            self.assertEqual((m['regions'],m['walls'],m['features'],m['labels']), expected)

    def test_theme_specific_symbol_variants_are_presentation_only(self):
        m=self.architectural_fixture(); m['features']=[{'kind':'stairs','at':[4,4]}]
        technical=render(m,'technical'); classic=render(m,'classic-blue')
        self.assertIn('data-symbol-variant="technical"',technical); self.assertIn('data-symbol-variant="classic"',classic)
        self.assertEqual(digest(m),digest(self.architectural_fixture() | {'features':[{'kind':'stairs','at':[4,4]}]}))

    def test_missing_fields_are_validation_errors(self):
        with self.assertRaises(ValueError): validate({'schema_version':1})

    def test_overlapping_regions_and_holes_are_valid_architecture(self):
        m=self.architectural_fixture(); self.assertTrue(validate(m)); svg=render(m)
        self.assertIn('clip-rule="nonzero"',svg); self.assertIn('url(#floor)',svg)

    def test_hole_must_be_inside_region(self):
        m=self.architectural_fixture(); m['regions'][0]['holes'][0][0]=[0,0]
        with self.assertRaises(ValueError): validate(m)

    def test_hole_may_not_touch_region_boundary(self):
        m=self.architectural_fixture(); m['regions'][0]['holes'][0][0]=[1,2]
        with self.assertRaises(ValueError): validate(m)

    def test_intersecting_holes_are_rejected_by_exact_backend(self):
        m=self.architectural_fixture(); m['regions'][0]['holes'].append([[2.5,2.5],[4,2.5],[4,4],[2.5,4]])
        with self.assertRaises(ValueError): validate(m)

    def test_door_must_attach_to_wall_interval(self):
        m=self.architectural_fixture(); m['doors'][0]['at']=[5,4]
        with self.assertRaises(ValueError): validate(m)

    def test_door_interval_cannot_cross_wall_boundary(self):
        m=self.architectural_fixture(); m['doors'][0]['offset']=.25
        with self.assertRaises(ValueError): validate(m)

    def test_door_type_state_width_and_wall_opening_render(self):
        m=self.architectural_fixture(); m['doors'][0].update(type='double',state='locked',opening='double',width=1.5)
        m['walls'][0]['openings']=[{'start':.25,'end':.5}]
        s=render(m); self.assertIn('data-door-state="locked"',s); self.assertIn('width="48"',s); self.assertIn('door: double (locked)',s)

    def test_connections_reference_regions(self):
        m=self.architectural_fixture(); m['connections'][0]['to']='missing'
        with self.assertRaises(ValueError): validate(m)

    def test_adjacency_separates_clue_edges(self):
        m=self.architectural_fixture(); m['connections'].append({'from':'west','to':'east','kind':'clue'})
        self.assertEqual(adjacency(m)['west'],['east'])

    def test_typed_secret_door_is_not_traversable_adjacency(self):
        m=self.architectural_fixture(); m['doors'][0]['type']='secret'; m['doors'][0].pop('opening', None); m['connections']=[]
        self.assertEqual(adjacency(m)['west'], [])

    def test_physical_adjacency_is_separate_from_declared_links(self):
        m=self.architectural_fixture(); self.assertEqual(physically_validated_adjacency(m)['west'],['east'])

    def test_png_pipeline_starts_from_canonical_svg(self):
        from render_png import svg_document
        m=self.architectural_fixture(); self.assertEqual(svg_document(m,'classic-blue'),render(m,'classic-blue'))

    def test_png_raster_dimensions_follow_canonical_svg(self):
        from io import BytesIO
        from render_png import rasterize
        from PIL import Image
        m=self.architectural_fixture(); svg=render(m,'technical'); png=Image.open(BytesIO(rasterize(m,'technical')))
        root=ET.fromstring(svg); self.assertEqual(png.size,(int(float(root.attrib['width'])),int(float(root.attrib['height']))))

    def test_normalize_winding_preserves_geometry_and_reverses_hole(self):
        m=self.architectural_fixture(); m['regions'][0]['points'].reverse(); m['regions'][0]['holes'][0].reverse()
        normalized=normalize_winding(m); self.assertGreater(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(normalized['regions'][0]['points'],normalized['regions'][0]['points'][1:]+normalized['regions'][0]['points'][:1])),0)
        self.assertLess(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(normalized['regions'][0]['holes'][0],normalized['regions'][0]['holes'][0][1:]+normalized['regions'][0]['holes'][0][:1])),0)

    def test_schema_accepts_runtime_architectural_fixture(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest('jsonschema is optional')
        schema=json.loads((Path(__file__).resolve().parents[1] / 'schemas' / 'geometric-map.schema.json').read_text(encoding='utf-8'))
        jsonschema.Draft202012Validator(schema).validate(self.architectural_fixture())

    def test_hole_path_retains_subtractive_winding(self):
        s=render(self.architectural_fixture())
        self.assertIn('fill-rule="nonzero"', s)
        self.assertNotIn('reversed', s)

    def test_indicators_require_evidence_and_scale_physical_units(self):
        m=fixture(); m['presentation']={'north_arrow':True,'scale_bar':5}
        s=render(m); self.assertNotIn('data-indicator="north"', s)
        m['presentation']['north_evidence']='fixture'; self.assertIn('data-indicator="north"', render(m))

    def test_crosshatch_has_two_directions(self):
        self.assertIn('M0 8 L8 0 M0 0 L8 8', render(fixture(), 'old-school-ink'))

    def test_pixel_render_is_deterministic_across_repeated_rasterization(self):
        import cairosvg
        from PIL import Image, ImageChops
        for theme in ('classic-blue', 'monochrome', 'parchment', 'technical'):
            first = Image.open(BytesIO(cairosvg.svg2png(bytestring=render(fixture(), theme).encode()))).convert('RGBA')
            second = Image.open(BytesIO(cairosvg.svg2png(bytestring=render(fixture(), theme).encode()))).convert('RGBA')
            self.assertEqual(first.size, second.size)
            self.assertIsNone(ImageChops.difference(first, second).getbbox(), theme)

    def test_optional_exact_union_is_explicit(self):
        from boolean import available, union_regions
        if available():
            self.assertGreater(union_regions(self.architectural_fixture()).area, 0)
        else:
            with self.assertRaisesRegex(RuntimeError, 'optional Shapely'):
                union_regions(self.architectural_fixture())
if __name__=='__main__':unittest.main()
