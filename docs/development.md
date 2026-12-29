# Development, tests and releases

[← README](../README.md) · [Installation](installation.md) · [Authentication](authentication.md) · [Monitoring](monitoring.md)

## Source layout, tests and reproducible package build

The native special agent uses Agent-based API v2, Rulesets API v1,
Server-side Calls API v1 and Graphing API v1.

Sources live under `cmk_addons_plugins/fortiems/`. `cmk_addons/plugins` is a
symlink to `../cmk_addons_plugins`, enabling local imports through
`cmk_addons.plugins.fortiems`. Only the FortiEMS plugin sources are packaged;
the local import symlink is excluded.

| File | Purpose |
| --- | --- |
| `libexec/agent_fortiems` | Self-hosted and Cloud transports, login/logout, tenant collection and JSON output |
| `server_side_calls/fortiems.py` | Builds the special-agent command with host settings and secret references |
| `rulesets/special_agent.py` | Authentication method, credentials, deployment type, login site, Shared selection and TLS settings |
| `rulesets/check_parameters.py` | Configurable thresholds and monitoring states |
| `graphing/fortiems.py` | Metrics and historical graphs |
| `agent_based/fortiems.py` | Compatibility imports for checks created before the module split |
| `agent_based/fortiems_api.py` | Shared JSON parser and global/tenant API status |
| `agent_based/fortiems_system.py` | System identity, firmware and auto-upgrade status |
| `agent_based/fortiems_license.py` | License capacity, usage and remaining lifetime |
| `agent_based/fortiems_certificates.py` | Assigned certificates and earliest expiry |
| `agent_based/fortiems_endpoints.py` | OS total metrics and version counts in OS service summaries |
| `agent_based/fortiems_idp.py` | Provider inventory, IDP availability, connector and synchronization health |
| `agent_based/fortiems_webfilter.py` | Webfilter inventory, profile settings and imported-firewall synchronization |
| `lib/common.py` | Shared validation, dates, tenant identities and discovery/check helpers |

All checks consume the shared `fortiems` agent section. Feature modules own their
plugin registrations. Compatibility attributes are resolved on demand to avoid
duplicate registration. The modules share the same ruleset IDs and metric
names; System information uses the separate field services in the
[monitoring reference](monitoring.md#monitoring-scope-and-services). Modules
and functions use multiline documentation with inputs and
outputs.

The data flow is: the Setup rule supplies connection settings, the server-side
call starts the collector, and the collector authenticates, queries the selected
sites and emits JSON. The parser validates the section; feature checks discover
services and produce states and metrics. System profile audits remain outside the
collection scope. Webfilter URL/category contents and firewall credentials are
not exported; only their counts and monitoring settings are retained.

Run these commands from the project root using Python 3.12 to match CI.
Create a virtual environment once and activate it in each new shell.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install 'requests>=2.31,<3'
python3 -B -m unittest discover -s tests -v
python3 -B build_mkp.py
```

Offline tests cover Local/RADIUS and Cloud login, Cloud logout and secret handling,
authentication selection and migration,
cookie/CSRF handling, tenant isolation,
selected sites, partial failures, valid zeros, missing/invalid measurements,
license calculations, expiry, configurable states, dynamic services, rule and
graph definitions, unique registration and deterministic package contents.
They make no appliance connections. API doubles do not replace installation,
discovery and monitoring checks in a real Checkmk site. The maintainer has
confirmed operation with FortiClient EMS 7.4.8.

Package construction uses the Python standard library and excludes tests,
requirements notes and Python caches. It sorts source paths, fixes archive
metadata and uses gzip timestamp zero. Identical sources and the same version
produce identical MKP bytes.

The package test compares the built MKP with `tests/expected_package.json`.
When adding, renaming or removing packaged files, review the file list and
update the expected paths and executable in the same change.

To check reproducibility, compare the default build above with a second build
using the same sources and Python environment. A silent `cmp` with exit code 0
means the files are identical.

```sh
first=$(mktemp) &&
  cp check_fortiems-1.0.4.mkp "$first" &&
  python3 -B build_mkp.py &&
  cmp "$first" check_fortiems-1.0.4.mkp &&
  rm "$first"
```

## Check the installed package

As the Checkmk site user, replace `HOST` with the configured host name.
Use `cmk -D HOST` to check the data source and `cmk -d HOST` to inspect the agent output.
After service discovery, run `cmk -nv HOST` and compare the results with the
[monitoring guide](monitoring.md). Keep the agent output private.

## CI and releases

`.github/workflows/ci.yml` runs on pull requests and pushes to `main`.
Changes limited to Markdown files (`**/*.md`) and documentation paths
(`**/docs/**`) skip the workflow. CI runs lint checks and offline tests,
then builds the MKP.

Only a successful push build on `main` triggers publication of the versioned
MKP as a GitHub Release asset. `.github/scripts/release_version.py` reuses
the highest stable `vMAJOR.MINOR.PATCH` tag on the current commit.
Otherwise it increments the highest stable tag's patch number or starts at
`v1.0.0` if no stable tags exist.

The release job uses the automatic `GITHUB_TOKEN` with `contents: write`.
Installable packages are published through the repository's
[GitHub Releases](https://github.com/mayuranasairatnam/checkmk_fortiems/releases).

Local builds default to `1.0.4` and produce `check_fortiems-1.0.4.mkp`.
To override the version for one build, run `python3 -B build_mkp.py --version 1.2.3`.

## Lint checks

Run the workflow commands from the project root with the virtual environment
active. Ruff checks Python files and the extensionless script pattern shown
below. yamllint checks YAML files.

```sh
python3 -m pip install ruff==0.17.4 yamllint==1.38.0
python3 -m ruff check --isolated --target-version py311 --select E4,E7,E9,F --config 'extend-include = ["**/libexec/agent_*"]' .
yamllint -d '{extends: default, ignore: [".git/", ".venv/", ".ansible/", "dist/"]}' .
```
