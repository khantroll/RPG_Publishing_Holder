import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('package_manager', ROOT / 'scripts/package_manager.py')
manager = importlib.util.module_from_spec(spec)
spec.loader.exec_module(manager)


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.data = manager.manifest()
        self.skills = manager.selected(self.data, pack='desktop-publishing')

    def test_all_packages_have_integrity_and_complete_notices(self):
        self.assertEqual(len(self.data['skills']),19)
        for s in self.data['skills']:
            manager.validate_skill(s)
            self.assertFalse(s['runtime_dependencies'])
            self.assertEqual(set(s['files']), {'SKILL.md','LICENSE.txt','NOTICE.md'})

    def test_desktop_publishing_pack_is_complete_and_installable(self):
        expected = ['asc-desktop-publishing','asc-editorial-layout','asc-print-typography','asc-scribus','asc-typst','asc-paged-media','asc-book-production','asc-print-preflight','asc-publication-review']
        skills = manager.selected(self.data, pack='desktop-publishing')
        self.assertEqual([s['name'] for s in skills], expected)
        self.assertFalse(manager.export_bundle(skills)['execution_enabled'])
        for target, path in manager.TARGETS.items():
            with self.subTest(target=target), tempfile.TemporaryDirectory() as d:
                project = Path(d)
                plan = manager.install_plan(skills, project, target)
                self.assertFalse((project/path).exists())
                manager.apply_plan(plan)
                self.assertTrue(all(x['action']=='unchanged' for x in manager.install_plan(skills, project, target)))

    def test_rpg_pack_is_complete(self):
        skills = manager.selected(self.data, pack='rpg-publishing')
        self.assertEqual([s['name'] for s in skills], ['asc-rpg-publication','asc-rpg-module-layout','asc-dungeon-cartography','asc-world-cartography','asc-rpg-statblocks','asc-rpg-encounter-design','asc-adventure-validation','asc-rpg-handouts','asc-rpg-art-direction','asc-vtt-export'])
        self.assertFalse(manager.export_bundle(skills)['execution_enabled'])
        for target in manager.TARGETS:
            with tempfile.TemporaryDirectory() as d:
                plan = manager.install_plan(skills, Path(d), target)
                manager.apply_plan(plan)
                self.assertTrue(all(x['action']=='unchanged' for x in manager.install_plan(skills, Path(d), target)))

    def test_native_layouts_and_generic_layout_install_idempotently(self):
        for target,path in manager.TARGETS.items():
            with self.subTest(target=target), tempfile.TemporaryDirectory() as d:
                project=Path(d)
                plan=manager.install_plan(self.skills,project,target)
                self.assertFalse((project/path).exists(), 'dry-run must not create directories')
                manager.apply_plan(plan)
                for s in self.skills:
                    self.assertEqual((project/path/s['name']/'SKILL.md').read_text(),
                                     (manager.package_path(s)/'SKILL.md').read_text())
                self.assertTrue(all(x['action']=='unchanged' for x in manager.install_plan(self.skills,project,target)))

    def test_collision_preflight_does_not_write_other_packages(self):
        with tempfile.TemporaryDirectory() as d:
            project=Path(d);last=self.skills[-1]
            collision=project/'.agents/skills'/last['name'];collision.mkdir(parents=True)
            (collision/'SKILL.md').write_text('user-owned content')
            with self.assertRaises(ValueError):manager.install_plan(self.skills,project,'codex')
            self.assertFalse((project/'.agents/skills'/self.skills[0]['name']).exists())
            self.assertEqual((collision/'SKILL.md').read_text(),'user-owned content')

    def test_symlink_escape_is_rejected(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as outside:
            project=Path(d)
            link=project/'.claude'
            try:
                link.symlink_to(outside,target_is_directory=True)
            except OSError:
                # Windows may deny symlink creation without Developer Mode or
                # SeCreateSymbolicLinkPrivilege. A junction is still a
                # reparse-point path escape and exercises the same resolver.
                result=subprocess.run(['cmd','/c','mklink','/J',str(link),str(outside)],capture_output=True,text=True)
                if result.returncode:
                    self.fail(f'Could not create symlink or junction: {result.stderr or result.stdout}')
            with self.assertRaises(ValueError):manager.install_plan(self.skills,project,'claude')
            self.assertEqual(list(Path(outside).iterdir()),[])

    def test_generic_export_is_self_contained_and_inert(self):
        bundle=manager.export_bundle(self.skills)
        self.assertFalse(bundle['execution_enabled'])
        for s in bundle['skills']:
            self.assertIn('instructions',s)
            self.assertIn('license_notice',s)
            self.assertIn('attribution_notice',s)
            self.assertNotIn('instructions',manager.export_bundle([s],True)['skills'][0])

    def test_unknown_selection_and_path_traversal_are_rejected(self):
        with self.assertRaises(ValueError):manager.selected(self.data,['not-a-package'])
        bad=dict(self.skills[0]);bad['path']='../outside'
        with self.assertRaises(ValueError):manager.validate_skill(bad)

    def test_tampered_file_hash_is_rejected(self):
        bad=dict(self.skills[0]);bad['files']=dict(bad['files'])
        bad['files']['SKILL.md']='0'*64
        with self.assertRaises(ValueError):manager.validate_skill(bad)
        bad=dict(self.skills[0]);bad['name']='../../outside'
        with self.assertRaises(ValueError):manager.validate_skill(bad)


if __name__ == '__main__':unittest.main()
