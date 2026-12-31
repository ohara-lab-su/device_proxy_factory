# Changelog — device-proxy-factory

[![en](https://img.shields.io/badge/lang-en-red.svg)](CHANGELOG.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](CHANGELOG.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Fdevice__proxy__factory-181717?logo=github)](https://github.com/ohara-lab-su/device_proxy_factory/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/device_proxy_factory/en/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.en.html)

## v0.0.7 (2026-12-31)

- Because numerous critical bugs were found in the changes made over the preceding
  24 hours, this release reverts
  the v0.0.6 changes to synchronous and asynchronous client
  selection and type declaration generation. Both use the v0.0.5
  implementation again.
  The only differences between `main` just before the [v0.0.6](https://github.com/ohara-lab-su/device_proxy_factory/pull/15)
  update and the [v0.0.7 rollback](https://github.com/ohara-lab-su/device_proxy_factory/pull/16) are the version
  in `pyproject.toml` and the changelogs. The v0.0.6 tag remains in place.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.0.6 (2026-12-31)

- Make the branches and loops explicit in client selection and type declaration
  generation. Preserve the selected client, arguments, errors, and generated
  declarations.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.0.5 (2026-12-24)

- bugfix
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.0.4 (2026-12-24)

- bugfix
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.0.3 (2026-12-22)

- Exposed the installed distribution version through the package
  `__version__` and `version.py`'s `version()`. Manage the version in
  pyproject.toml.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## 0.0.2

### Update type completion per device package

- The bundled `core.pyi` no longer imports the device types shipped in 0.0.1.
  Completion now follows the registrations of the packages you use.
- Device packages can call `device_proxy_factory.make_pyi.update_device_stub`
  to update the synchronous, asynchronous and default return types for one
  name while preserving other entries. The existing JSON and `--modules`
  inputs to `typing_generator` remain available.

### Migrating from 0.0.1

To retain device-specific completion, install compatible device packages and
run each package's type update once with the Python interpreter your IDE uses.
For CapInspector, run `python -m cap_inspector.install-pyi`. Runtime registration,
argument forwarding and client selection are unchanged.

## 0.0.1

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
Remove duplicate direct registrations when using names already registered by a framework.

## 0.0.0

The shared registry resolves directly registered creators by name.
A JSON mapping supplies the types for the shared stub.
