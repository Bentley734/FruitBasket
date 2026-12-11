#!/usr/bin/env python3
"""PC-only installer format validation and parity with loose app/payload mirrors."""
import hashlib, json, pathlib, struct, subprocess, sys, tempfile, unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'sdk/tools'))
import repo

def elf(section):
    names = b'\0.shstrtab\0.fruitbasket\0'
    shoff = 64 + len(section) + len(names)
    header = bytearray(64); header[:7] = b'\x7fELF\x02\x01\x01'
    struct.pack_into('<Q', header, 40, shoff)
    struct.pack_into('<HHH', header, 58, 64, 3, 1)
    sh = struct.Struct('<IIQQQQIIQQ')
    return bytes(header) + section + names + bytes(64) + sh.pack(1, 3, 0, 0, 64 + len(section), len(names), 0, 0, 1, 0) + sh.pack(11, 1, 2, 0, 64, len(section), 0, 0, 1, 0)

class InstallerTest(unittest.TestCase):
    def setUp(self):
        self.parts = {'APP_ELF': b'\x7fELFtest app', 'APP_JSON': json.dumps({
            'slug': 'test', 'name': 'Test App', 'version': '0.1', 'description': 'test',
            'changes': 'first', 'depends': ['radio']}).encode(), 'APP_ICON': bytes(range(256)) * 64}
        self.section, self.locations = repo.pack_installer(self.parts)
        self.elf = elf(self.section)

    def test_round_trip_with_and_without_icon(self):
        for icon in (True, False):
            parts = {k: v for k, v in self.parts.items() if icon or k != 'APP_ICON'}
            with self.subTest(icon=icon): self.assertEqual(repo.extract_installer(elf(repo.pack_installer(parts)[0])), parts)

    def test_each_part_checksum(self):
        for name, (offset, size) in self.locations.items():
            b = bytearray(self.section); b[offset + size // 2] ^= 1
            with self.subTest(part=name), self.assertRaisesRegex(ValueError, 'SHA256'):
                repo.extract_installer(elf(b))

    def test_invalid_toc(self):
        cases = []
        b = bytearray(self.section); b[0] ^= 1; cases.append(('magic', b))
        b = bytearray(self.section); struct.pack_into('<I', b, 8, 2); cases.append(('version', b))
        b = bytearray(self.section); struct.pack_into('<I', b, 12, 4); cases.append(('count', b))
        b = bytearray(self.section); struct.pack_into('<I', b, 16, 4); cases.append(('unknown', b))
        b = bytearray(self.section); struct.pack_into('<I', b, 16, 2); cases.append(('duplicate', b))
        b = bytearray(self.section); struct.pack_into('<Q', b, 20, len(b)); cases.append(('offset', b))
        b = bytearray(self.section); struct.pack_into('<Q', b, 28, len(b)); cases.append(('size', b))
        b = bytearray(self.section); struct.pack_into('<Q', b, 20, 0); cases.append(('metadata overlap', b))
        cases += [('truncated header', self.section[:10]), ('truncated entries', self.section[:30])]
        b = bytearray(self.section); b[self.locations['APP_ELF'][0] + self.locations['APP_ELF'][1]] = 1; cases.append(('NUL', b))
        for name, b in cases:
            with self.subTest(case=name), self.assertRaises(ValueError): repo.extract_installer(elf(b))
        parts = dict(self.parts); parts['APP_ELF'] = b'not an ELF'
        with self.assertRaisesRegex(ValueError, 'app is not an ELF'): repo.extract_installer(elf(repo.pack_installer(parts)[0]))
        # Valid checksums, but two entries claim the same data.
        b = bytearray(self.section)
        kind, offset, size, digest = repo.INSTALL_ENTRY.unpack_from(b, 16)
        repo.INSTALL_ENTRY.pack_into(b, 16 + repo.INSTALL_ENTRY.size, 2, offset, size, digest)
        with self.assertRaisesRegex(ValueError, 'overlapping'): repo.extract_installer(elf(b))

    def test_invalid_elf(self):
        for b in (b'not an ELF', self.elf[:63], self.elf[:-1], self.elf.replace(b'.fruitbasket', b'.otherbasket')):
            with self.subTest(size=len(b)), self.assertRaises(ValueError): repo.extract_installer(b)

    def test_slug_mismatch_writes_nothing(self):
        with tempfile.TemporaryDirectory() as root:
            pk = {}
            with self.assertRaisesRegex(ValueError, 'app.json says'):
                repo.install(root, pk, {'slug': 'other'}, self.elf)
            self.assertEqual(pk, {}); self.assertEqual(list(pathlib.Path(root).iterdir()), [])

    def test_mirror_parity_and_local_mode(self):
        for icon in (True, False):
            with self.subTest(icon=icon), tempfile.TemporaryDirectory() as root:
                parts = {k: v for k, v in self.parts.items() if icon or k != 'APP_ICON'}
                data = elf(repo.pack_installer(parts)[0]); pk_install, pk_app, pk_local = {}, {}, {}
                assets = {'install-test.elf': data, 'test.elf': parts['APP_ELF'], 'app.json': parts['APP_JSON']}
                if icon: assets['icon.bc7'] = parts['APP_ICON']
                release = json.dumps({'tag_name': 'v0.1', 'assets': [
                    {'name': name, 'browser_download_url': 'https://assets/' + name} for name in assets]}).encode()
                def fetch(url, accept=None): return release if url.startswith('https://api.github.com/') else assets[url.removeprefix('https://assets/')]
                m = {'slug': 'test', 'github': 'you/test'}
                with patch.object(repo, 'fetch', side_effect=fetch) as mocked:
                    repo.mirror(root + '/install', pk_install, dict(m, install='install-test.elf'))
                    self.assertEqual(mocked.call_count, 2)   # release API and exactly one asset
                    repo.mirror(root + '/app', pk_app, dict(m, app='test.elf'))
                source = pathlib.Path(root) / 'install-test.elf'; source.write_bytes(data)
                with patch.object(repo, 'fetch', side_effect=AssertionError('local mode fetched from GitHub')):
                    repo.mirror(root + '/local', pk_local, dict(m, install=source.name, file=str(source)))
                self.assertEqual(pk_install, pk_app); self.assertEqual(pk_install, pk_local)
                for entry in ('install', 'app', 'local'):
                    files = {str(p.relative_to(pathlib.Path(root) / entry)): p.read_bytes()
                             for p in (pathlib.Path(root) / entry).rglob('*') if p.is_file()}
                    if entry == 'install': expected = files
                    else: self.assertEqual(files, expected)

    def test_legacy_payload_mirror(self):
        release = json.dumps({'tag_name': 'v0.1', 'assets': [{'name': 'test.elf', 'browser_download_url': 'https://assets/test.elf'}]}).encode()
        with tempfile.TemporaryDirectory() as root, patch.object(repo, 'fetch', side_effect=[release, self.parts['APP_ELF']]):
            pk = {}; repo.mirror(root, pk, {'slug': 'test', 'name': 'Test Payload', 'github': 'you/test', 'asset': 'test.elf'})
            self.assertEqual(pk['test']['Kind'], 'payload')
            self.assertEqual(pk['test']['SHA256'], hashlib.sha256(self.parts['APP_ELF']).hexdigest())

    def test_standalone_store_workflow(self):
        # FruitBasket-repo's sparse checkout takes repo.py alone from sdk/tools.
        with tempfile.TemporaryDirectory() as root:
            path = pathlib.Path(root)
            (path / 'repo.py').write_text(pathlib.Path(repo.__file__).read_text())
            (path / 'install-test.elf').write_bytes(self.elf)
            (path / 'mirrors.json').write_text(json.dumps([{'slug': 'test', 'install': 'install-test.elf',
                                                          'file': str(path / 'install-test.elf')}]))
            subprocess.run([sys.executable, 'repo.py', 'store', '--mirrors', 'mirrors.json'], cwd=root,
                           check=True, capture_output=True)
            stanza = repo.stanzas((path / 'store/Packages').read_text())[0]
            self.assertEqual((path / 'store' / stanza['Filename']).read_bytes(), self.parts['APP_ELF'])

if __name__ == '__main__': unittest.main()
