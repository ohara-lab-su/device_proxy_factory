# Changelog — device-proxy-factory

[![en](https://img.shields.io/badge/lang-en-red.svg)](CHANGELOG.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](CHANGELOG.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Fdevice__proxy__factory-181717?logo=github)](https://github.com/ohara-lab-su/device_proxy_factory/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/device_proxy_factory/en/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.en.html)

## 0.0.1 (unreleased)

- Import the device module once to use its gRPC or ese774 names and aliases
  through the shared `DeviceProxy`. The original factory receives `config`,
  the sync/async selection and all other arguments.
- Listing and lookup include loaded frameworks. Conflicting names across
  registries raise `ValueError`. `unregister_device_proxy` removes only
  entries registered directly with the shared factory.
- Pass registration modules to `--modules` to generate `core.pyi` from
  dedicated client types and their sync/async defaults. The previous JSON
  input remains available.
- Added a sequential WI-5000 and COBOTTA example using each device's YAML.
- The bundled `core.pyi` maps 35 names and aliases from 17 entry modules in
  15 packages to 29 dedicated client types. Device packages remain outside
  the factory's runtime dependencies.
- Added project links for the homepage, documentation, repository, issues
  and changelog to the distribution metadata.

### Migration

Import the device registration module and use `from device_proxy_factory import DeviceProxy`.
If the previous tag was installed as `0.2.0`, select `0.0.1` explicitly because
an ordinary upgrade will not select a lower version. Remove duplicate direct
registrations when using names already registered by a framework.

## v0.0.0 (baseline)

The tagged `pyproject.toml` declared `0.2.0`. Versioning now follows the tag sequence.

The shared registry resolves directly registered creators by name.
A JSON mapping supplies the types for the shared stub.
