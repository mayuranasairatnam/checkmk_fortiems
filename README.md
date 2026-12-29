# API-based Checkmk Plugin for FortiClient EMS

[<img src="docs/assets/octicons/download-16.svg" width="16" height="16" alt=""> Download MKP](https://github.com/mayuranasairatnam/checkmk_fortiems/releases/latest) · [<img src="docs/assets/octicons/book-16.svg" width="16" height="16" alt=""> Installation](#installation)

[<img src="docs/assets/octicons/bug-16.svg" width="16" height="16" alt=""> Report a Bug](https://github.com/mayuranasairatnam/checkmk_fortiems/issues/new?title=Bug%3A%20) · [<img src="docs/assets/octicons/light-bulb-16.svg" width="16" height="16" alt=""> Request a Feature](https://github.com/mayuranasairatnam/checkmk_fortiems/issues/new?title=Feature%3A%20) · [<img src="docs/assets/octicons/git-pull-request-16.svg" width="16" height="16" alt=""> Contribute](CONTRIBUTING.md)

---

Author: **Mayuran Asairatnam** · Package: **check_fortiems** · Version: **1.0.4**

Monitor FortiClient EMS with a native Checkmk special agent.
The agent runs on the Checkmk server and queries the FortiClient EMS API over HTTPS.

## Monitoring scope

Monitor endpoint versions, license usage, identity providers and webfilter synchronization. Self-hosted deployments also report certificate expiry. Shared deployments support multiple customer sites.

## Authentication methods

Self-hosted EMS supports Dedicated and Shared modes on premises, in Azure and on AWS. For EMS Cloud, use your FortiCloud account email and Access Key.

| Service / function | Self-hosted RADIUS (default) | Self-hosted Local | Cloud Access Key |
| --- | --- | --- | --- |
| Credentials | Username and password | Username and password | Account email and Access Key |
| FortiClient EMS API | Yes | Yes | Yes |
| FortiClient EMS System Hostname | Yes | Yes | Not collected |
| FortiClient EMS System Serial Number | Yes | Yes | Yes |
| FortiClient EMS System Version | Yes | Yes | Yes |
| FortiClient EMS System Package Region | Yes | Yes | Yes |
| FortiClient EMS System Auto Upgrade | Yes | Yes | Not collected |
| FortiClient EMS Certificates | Yes | Yes | Not collected |
| FortiClient EMS License | Yes | Yes | Yes |
| FortiClient EMS Endpoints Windows | Yes | Yes | Yes |
| FortiClient EMS Endpoints macOS | Yes | Yes | Yes |
| FortiClient EMS Identity Providers | Yes | Yes | Yes |
| FortiClient EMS IDP &lt;NAME&gt; | Yes | Yes | Yes |
| FortiClient EMS Webfilter | Yes | Yes | Yes |
| FortiClient EMS Webfilter Profile &lt;NAME&gt; | Non-default profiles | Non-default profiles | Non-default profiles |
| FortiClient EMS Webfilter Import &lt;FIREWALL&gt; | When returned | When returned | When returned |
| Graphs for collected numeric metrics | Yes | Yes | Yes |
| Endpoint versions | OS summary; total-count graph | OS summary; total-count graph | OS summary; total-count graph |
| Deployment / scope | Dedicated (default) or Shared | Dedicated or Shared | Access Key's EMS instance; no sites |
| Session | Cookies and CSRF; no server logout | Cookies and CSRF; no server logout | Session ID; explicit logout |

Both self-hosted authentication methods collect the same services. Shared adds site prefixes and
collects system identity, auto upgrade and certificates once in Global; other
services remain per site. Availability depends on API permissions and returned
fields. See [authentication](docs/authentication.md) and [monitoring](docs/monitoring.md).

## Installation

1. Download and enable the MKP under **Setup → Maintenance → Extension packages**.
2. Create the monitoring host with **Configured API integrations, no Checkmk agent**.
3. In **Setup**, search for **FortiClient EMS**, create an integration rule and restrict it to the host.
4. Enter the required credentials and review the monitoring scope and connection settings.
5. Save the rule, activate changes, run service discovery and accept the services.

See [installation](docs/installation.md) for the exact fields and defaults,
[authentication](docs/authentication.md) for account permissions, and
[monitoring](docs/monitoring.md) for services and thresholds.

For Shared deployments, verify that each selected site returns its own data.

## Compatibility and validation

- **Checkmk:** 2.4 and 2.5
- **Requirements:** Python 3 and `requests`.
- **Compatibility:** Available services depend on the EMS deployment and account permissions.
- **Validation:** The plugin includes automated offline tests. The maintainer verified it in Checkmk using a real device or live service.

## Tested environments

| Component | Tested versions |
| --- | --- |
| FortiClient EMS Self-hosted — Dedicated and Shared | 7.4.7, 7.4.8, 7.4.9 |
| FortiClient EMS Cloud | 7.4.7 |
| Checkmk | 2.4, 2.5 |

## Documentation

| Guide | Contents |
| --- | --- |
| [Installation](docs/installation.md) | Prerequisites, host setup, connection settings, CLI, discovery and updates |
| [Authentication and API access](docs/authentication.md) | Login methods, credentials, permissions, endpoints, sessions and errors |
| [Monitoring reference](docs/monitoring.md) | All services, metrics, units, thresholds, calculations, graphs and limitations |
| [Development](docs/development.md) | Source layout, data flow, offline tests, reproducible MKP builds and CI releases |

## Contributing and license

This project is independently developed and maintained. It is not affiliated with, sponsored by, or endorsed by the vendors of the products it integrates with.

See the [Contributing Guidelines](CONTRIBUTING.md) and [Code of Conduct](CODE_OF_CONDUCT.md).

Licensed under [GPL-2.0-or-later](LICENSE). Copyright (C) 2026 Mayuran Asairatnam.
The MKP includes the license text. Device and service subscriptions are separate.
This software is provided without warranty.

[GitHub Octicons](https://github.com/primer/octicons) are licensed under [MIT](docs/assets/octicons/LICENSE).
