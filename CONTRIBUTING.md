# Contributing

Bug reports, documentation corrections and focused pull requests are welcome.

## Reporting bugs

Check existing issues first. Include the Checkmk and MKP versions.
Include the EMS version, authentication method and deployment type (Self-
hosted Dedicated, Self-hosted Shared or Cloud).

Describe how to reproduce the problem, what you expected and what happened.
Include relevant error messages and a minimal, sanitized response if useful.

## Suggesting changes

For substantial changes, open an issue first. Describe the use case, the
proposed behavior and how the change would affect existing installations.

## Development and testing

Start with the [README](README.md) and the [development guide](docs/development.md).
Create a branch for your change. From the repository root, run the offline
tests and build the MKP in a virtual environment.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install 'requests>=2.31,<3'
python3 -B -m unittest discover -s tests -v
python3 -B build_mkp.py
```

Tests use mocked HTTPS and Checkmk API doubles. Before release, install the
MKP in a real Checkmk site and run discovery for each affected deployment
(Self-hosted Dedicated/Shared or Cloud) and authentication method.

Keep check, section, service, metric and rule identifiers stable across
upgrades. Preserve valid zero measurements and report missing or invalid
data explicitly. Follow the existing multiline docstring style with
`Input:` and `Output:` sections. Add regression tests for behavior changes.

Edit the source files in `cmk_addons_plugins/fortiems/`. Preserve tenant
isolation and secret references. Cover transport, parsing, discovery and check
behavior in regression tests.

## Documentation

Keep the README concise. Update the relevant guides in English when behavior
or configuration changes. See [installation](docs/installation.md),
[authentication](docs/authentication.md), [monitoring](docs/monitoring.md)
and [development](docs/development.md). Verify examples against the code
and check local links and heading anchors.
Preserve the README header and service comparison by authentication method.
Each guide should link to the README and the other three guides. Document
units, calculations and graphs in the monitoring guide.

## Security and sensitive data

Remove passwords, API keys, tokens, cookies, serial numbers, internal
addresses and customer data from logs, screenshots and response samples before
sharing them. Never publish full server settings.
Keep credentials and sensitive responses out of command-line arguments,
exceptions, logs and service output.

## Pull requests

Target `main` and focus on one change. Explain the problem, the resulting
behavior and any compatibility impact. List offline results and live checks
separately, including any checks you could not perform.

Exclude generated MKPs, virtual environments and Python caches. Leave release
tags and package publishing to CI. Keep the package version unchanged for
documentation-only edits.

Review and verify AI-generated changes. Mention substantial AI assistance
in the pull request description. You remain responsible for your submission.

## License and Code of Conduct

Submit only work you have the right to contribute under
[GPL-2.0-or-later](LICENSE). Preserve copyright and license notices and
identify third-party code and its license in the pull request.
Follow the [Code of Conduct](CODE_OF_CONDUCT.md) when reporting issues,
reviewing changes and discussing contributions.
