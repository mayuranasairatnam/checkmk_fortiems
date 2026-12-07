"""
Verify the default MKP produced by the same command used in CI.

Input:
    The project sources, license and expected package manifest.

Output:
    Offline tests for archive contents, permissions and reproducibility.
"""
import ast
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PackageTests(unittest.TestCase):
    """
    Check the package manifest against the installed files.

    Input:
        The test method selected by the unittest runner.

    Output:
        A PackageTests instance for the selected test.
    """

    def test_package_contents(self):
        """
        Build the MKP in an isolated directory.

        Input:
            The package builder and plug-in source directories.

        Output:
            Assertions verify both manifests, file contents and executable permissions.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copyfile(ROOT / 'build_mkp.py', root / 'build_mkp.py')
            expected = json.loads(Path(__file__).with_name('expected_package.json').read_text())
            version = runpy.run_path(str(ROOT / 'build_mkp.py'))['VERSION']
            for name in ('cmk_addons_plugins', 'plugins', 'LICENSE'):
                source = ROOT / name
                if source.exists():
                    (root / name).symlink_to(source, target_is_directory=source.is_dir())
            command = [sys.executable, '-B', 'build_mkp.py']
            subprocess.run(command, cwd=root, check=True, stdout=subprocess.PIPE)
            package, = root.glob('*.mkp')
            self.assertEqual(package.name, f"{expected['name']}-{version}.mkp")
            first = package.read_bytes()
            subprocess.run(command, cwd=root, check=True, stdout=subprocess.PIPE)
            self.assertEqual(first, package.read_bytes())
            executable = expected['executable']
            files = expected['files']
            license_path = expected['name'].removeprefix('check_') + '/LICENSE'
            self.assertIn(license_path, files['cmk_addons_plugins'])
            license_text = (ROOT / 'LICENSE').read_text()
            self.assertIn('GNU GENERAL PUBLIC LICENSE', license_text)
            self.assertIn('Version 2, June 1991', license_text)
            self.assertIn('[GPL-2.0-or-later](LICENSE)', (ROOT / 'README.md').read_text())
            self.assertTrue(any(executable in names for names in files.values()))
            with tarfile.open(package) as archive:
                info = json.load(archive.extractfile('info.json'))
                self.assertEqual(ast.literal_eval(archive.extractfile('info').read().decode()), info)
                self.assertEqual(info['name'], expected['name'])
                self.assertEqual(info['title'], expected['title'])
                self.assertEqual(info['author'], 'Mayuran Asairatnam')
                self.assertEqual(info['version'], version)
                self.assertEqual(info['version.min_required'], '2.4.0')
                self.assertEqual(info['version.packaged'], '2.4.0')
                self.assertEqual(info['version.usable_until'], '2.5.99')
                self.assertEqual(info['files'], files)
                self.assertEqual(info['num_files'], sum(map(len, files.values())))
                self.assertCountEqual(archive.getnames(), ['info', 'info.json', *[f'{k}.tar' for k in files]])
                for group, names in files.items():
                    source = ROOT / ('plugins' if group == 'notifications' else group)
                    with tarfile.open(fileobj=archive.extractfile(f'{group}.tar')) as inner:
                        self.assertEqual(inner.getnames(), names)
                        for name in names:
                            path = ROOT / 'LICENSE' if name.endswith('/LICENSE') else source / name
                            self.assertEqual(inner.extractfile(name).read(), path.read_bytes())
                            self.assertEqual(inner.getmember(name).mode, 0o755 if name == executable else 0o644)


if __name__ == '__main__':
    unittest.main()
