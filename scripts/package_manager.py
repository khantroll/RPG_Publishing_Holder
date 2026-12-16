#!/usr/bin/env python3
"""Validate, export, and install the agent-neutral method packages. Standard library only."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {'codex': '.agents/skills', 'claude': '.claude/skills', 'generic': 'skills'}
PACKS = {
    'desktop-publishing': ['asc-desktop-publishing','asc-editorial-layout','asc-print-typography','asc-scribus','asc-typst','asc-paged-media','asc-book-production','asc-print-preflight','asc-publication-review'],
    'rpg-publishing': ['asc-rpg-publication','asc-rpg-module-layout','asc-dungeon-cartography','asc-world-cartography','asc-rpg-statblocks','asc-rpg-encounter-design','asc-adventure-validation','asc-rpg-handouts','asc-rpg-art-direction','asc-vtt-export'],
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest():
    return json.loads((ROOT / 'packages/manifest.json').read_text())


def package_path(skill):
    path = ROOT / skill['path']
    if path.is_symlink() or not path.resolve().is_relative_to((ROOT / 'packages/skills').resolve()):
        raise ValueError('Package path is outside the managed package directory')
    return path


def validate_skill(skill):
    name = skill['name']
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name) or len(name) > 64:
        raise ValueError('Invalid skill name: ' + name)
    path = package_path(skill)
    if path.name != name:
        raise ValueError('Directory name differs from skill name')
    actual_files = {str(p.relative_to(path)) for p in path.rglob('*') if p.is_file()}
    if actual_files != set(skill['files']):
        raise ValueError('Package file inventory differs: ' + name)
    for relative, expected in skill['files'].items():
        file = path / relative
        if file.is_symlink() or not file.resolve().is_relative_to(path.resolve()):
            raise ValueError('Unsafe package file path')
        if digest(file) != expected:
            raise ValueError('Hash mismatch: ' + name + '/' + relative)
    text = (path / 'SKILL.md').read_text()
    match = re.match(r'\A---\nname: ([^\n]+)\ndescription: ([^\n]+)\n---\n', text)
    if not match or match[1] != name:
        raise ValueError('Unsupported or invalid portable frontmatter: ' + name)
    description = json.loads(match[2])
    if not isinstance(description, str) or not 1 <= len(description) <= 1024:
        raise ValueError('Description is missing or too long')
    if description != skill['description']:
        raise ValueError('Manifest description differs from package')
    if not {'SKILL.md', 'LICENSE.txt', 'NOTICE.md'} <= actual_files:
        raise ValueError('Missing instructions or attribution')
    if 'MIT License' not in (path / 'LICENSE.txt').read_text():
        raise ValueError('License notice unavailable')
    return skill


def selected(data, names=(), pack=None, all_skills=False):
    wanted = set(names)
    if pack:
        wanted.update(PACKS[pack])
    if all_skills:
        wanted.update(s['name'] for s in data['skills'])
    known = {s['name'] for s in data['skills']}
    if wanted - known:
        raise ValueError('Unknown package: ' + ', '.join(sorted(wanted - known)))
    if not wanted:
        raise ValueError('Select --skill, --pack, or --all explicitly')
    return [validate_skill(s) for s in data['skills'] if s['name'] in wanted]


def export_bundle(skills, metadata_only=False):
    records = []
    for s in skills:
        record = dict(s)
        for embedded in ('instructions', 'license_notice', 'attribution_notice'):
            record.pop(embedded, None)
        if not metadata_only:
            path = package_path(s)
            record['instructions'] = (path / 'SKILL.md').read_text()
            record['license_notice'] = (path / 'LICENSE.txt').read_text()
            record['attribution_notice'] = (path / 'NOTICE.md').read_text()
        records.append(record)
    return {'schema_version': 1, 'kind': 'portable_skill_bundle', 'release': '0.1.0',
            'authorization': 'host-owned; no permission expansion',
            'execution_enabled': False, 'skills': records}


def assert_safe_destination(project, destination):
    if project.is_symlink():
        raise ValueError('Project root must not be a symlink')
    root = project.resolve()
    if not destination.resolve().is_relative_to(root):
        raise ValueError('Install destination escapes the project')
    current = destination
    while current != project:
        if current.is_symlink():
            raise ValueError('Install path contains a symlink')
        current = current.parent


def install_plan(skills, project, target):
    project = Path(project).absolute()
    if not project.is_dir():
        raise ValueError('Project directory does not exist')
    base = project / TARGETS[target]
    assert_safe_destination(project, base)
    plan = []
    for s in skills:
        destination = base / s['name']
        assert_safe_destination(project, destination)
        if destination.exists():
            if not destination.is_dir():
                raise ValueError('Destination already exists: ' + str(destination))
            files = {str(p.relative_to(destination)) for p in destination.rglob('*') if p.is_file()}
            if files != set(s['files']) or any((destination / p).is_symlink() or digest(destination / p) != h
                                                for p, h in s['files'].items()):
                raise ValueError('Existing package differs; no files overwritten: ' + str(destination))
            action = 'unchanged'
        else:
            action = 'create'
        plan.append({'skill': s, 'project': str(project), 'destination': str(destination), 'action': action})
    return plan


def apply_plan(plan):
    # All collisions are preflighted before the first write; never replace user files.
    for item in plan:
        if item['action'] == 'unchanged':
            continue
        source = package_path(item['skill'])
        destination = Path(item['destination'])
        destination.parent.mkdir(parents=True, exist_ok=True)
        assert_safe_destination(Path(item['project']), destination)
        destination.mkdir(exist_ok=False)
        for relative in item['skill']['files']:
            target = destination / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as output:
                output.write((source / relative).read_bytes())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command', choices=['list', 'validate', 'export', 'install'])
    p.add_argument('--skill', action='append', default=[])
    p.add_argument('--pack', choices=PACKS)
    p.add_argument('--all', action='store_true')
    p.add_argument('--metadata-only', action='store_true')
    p.add_argument('--target', choices=TARGETS)
    p.add_argument('--project', type=Path)
    p.add_argument('--apply', action='store_true', help='Write install plan; default is dry-run')
    args = p.parse_args()
    try:
        data = manifest()
        if args.command == 'validate':
            names = [s['name'] for s in data['skills']]
            if len(set(names)) != len(names):
                raise ValueError('Duplicate package names')
            for s in data['skills']:
                validate_skill(s)
            print(json.dumps({'packages':len(names),'structure_and_hashes':'passed',
                              'behavioral_validation':'see evaluations/runs and package manifest'}))
        elif args.command == 'list':
            print(json.dumps({'release':data['release'],'packs':PACKS,
                              'skills':[{'name':s['name'],'description':s['description']} for s in data['skills']]},indent=2))
        else:
            skills = selected(data, args.skill, args.pack, args.all)
            if args.command == 'export':
                print(json.dumps(export_bundle(skills,args.metadata_only),indent=2))
            else:
                if args.target is None or args.project is None:
                    raise ValueError('Install requires --target and --project')
                plan = install_plan(skills,args.project,args.target)
                if args.apply:
                    apply_plan(plan)
                print(json.dumps({'applied':args.apply,'plan':[{k:v for k,v in i.items() if k!='skill'} for i in plan]},indent=2))
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as error:
        p.exit(1, str(error)+'\n')


if __name__ == '__main__':
    main()
