#!/usr/bin/env python3
"""
Build a deterministic native MKP for Checkmk 2.4 and 2.5 using the Python standard library.
"""
import argparse
import gzip
import io
import json
from pathlib import Path
import pprint
import re
import tarfile

ROOT = Path(__file__).resolve().parent
NAME = 'check_fortiems'
VERSION = '1.0.3'
TITLE = 'FortiClient EMS'
DESCRIPTION = 'FortiClient EMS Self-hosted Dedicated/Shared and Cloud monitoring: system, licenses, endpoints, identity providers and webfilter; Self-hosted certificates.'
DOWNLOAD_URL = ''
FAMILY = 'fortiems'
EXECUTABLE = 'fortiems/libexec/agent_fortiems'


def package_version(value):
    """
    Validate a semantic version for package metadata and filenames.

    Input:
        value: Candidate version in MAJOR.MINOR.PATCH format.

    Output:
        Validated version string. Raises an argument error for invalid input.

    """
    if not re.fullmatch(r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)', value):
        raise argparse.ArgumentTypeError('Expected a version such as 1.0.0')
    return value


def entry(archive, name, data, executable=False):
    """
    Add a deterministic file member to the MKP archive.

    Input:
        archive: Open tar archive receiving the new member.
        name: Name assigned to the object being created.
        data: File contents as bytes.
        executable: Whether to store executable permissions on the archive member.

    Output:
        None; writes the data to the archive with fixed metadata.

    """
    info = tarfile.TarInfo(name)
    info.size = len(data)
    info.mode = 0o755 if executable else 0o644
    info.mtime = 0
    archive.addfile(info, io.BytesIO(data))


def package_files():
    """
    Map archive groups and member names to their source files.

    Input:
        Plugin files for FAMILY and the LICENSE file under ROOT.

    Output:
        A dictionary mapping the cmk_addons_plugins archive group to a sorted
        mapping of archive member names to source file paths.

    """
    folder = ROOT / 'cmk_addons_plugins'
    files = {}
    for path in (folder / FAMILY).rglob('*'):
        relative = path.relative_to(folder)
        if not path.is_file() or path.suffix in ('.pyc', '.pyo'):
            continue
        if any(part.startswith('.') or part == '__pycache__' for part in relative.parts):
            continue
        files[relative.as_posix()] = path
    files[f'{FAMILY}/LICENSE'] = ROOT / 'LICENSE'
    return {'cmk_addons_plugins': dict(sorted(files.items()))}


def build(version=VERSION):
    """
    Build a reproducible native Checkmk package.

    Input:
        Plugin sources, package constants and optional release version.

    Output:
        Path to the generated MKP; also writes the package and prints its path.

    """
    version = package_version(version)
    groups = package_files()
    metadata = {
        'name': NAME, 'title': TITLE, 'version': version,
        'author': 'Mayuran Asairatnam',
        'description': DESCRIPTION,
        'download_url': DOWNLOAD_URL, 'version.min_required': '2.4.0', 'version.packaged': '2.4.0',
        'version.usable_until': '2.5.99',
        'num_files': sum(len(files) for files in groups.values()),
        'files': {group: list(files) for group, files in groups.items()},
    }
    output = ROOT / f'{NAME}-{version}.mkp'
    with output.open('wb') as raw, gzip.GzipFile(filename='', fileobj=raw, mode='wb', mtime=0) as compressed:
        with tarfile.open(fileobj=compressed, mode='w', format=tarfile.USTAR_FORMAT) as archive:
            entry(archive, 'info', (pprint.pformat(metadata, sort_dicts=True) + '\n').encode())
            entry(archive, 'info.json', (json.dumps(metadata, indent=2, sort_keys=True) + '\n').encode())
            for group, files in groups.items():
                inner = io.BytesIO()
                with tarfile.open(fileobj=inner, mode='w', format=tarfile.USTAR_FORMAT) as content:
                    for name, path in files.items():
                        entry(content, name, path.read_bytes(), name == EXECUTABLE)
                entry(archive, f'{group}.tar', inner.getvalue())
    print(output)
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', type=package_version, default=VERSION)
    build(parser.parse_args().version)
