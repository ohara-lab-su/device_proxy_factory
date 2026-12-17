# Specification

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/device_proxy_factory/en/specification.html) [![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/device_proxy_factory/ja/specification.html)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Fdevice__proxy__factory-181717?logo=github)](https://github.com/ohara-lab-su/device_proxy_factory/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/device_proxy_factory/en/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.en.html)

## Purpose and non-goals

The common `DeviceProxy` is a factory for instantiating clients from multiple device classes, including classes implemented over different transport frameworks, in one process. It does not abstract transport, discover devices, maintain a database, manage connections, or implement dynamic method dispatch. It does not replace existing device-specific clients.

## Registration and construction

Import the device registration module. The common factory queries the public
APIs of `grpc_frame.device_proxy` and `ese774_frame.clients.device_proxy` in
`sys.modules`. For a frame entry, `get_device_proxy_entry(name)` returns the
requested key and that frame's `create_device_proxy(name)` callable without
copying the registration.

`DeviceProxy(name, *args, **kwargs)` forwards arguments unchanged. The common
`create_device_proxy(name)` binds the name and resolves it on each call.
Unknown names raise `KeyError`. Ambiguous names raise `ValueError` on lookup
and when listing all sorted names and aliases with `list_device_proxies()`.

`register_device_proxy(name, creator)` rejects empty, padded or taken names,
including frame aliases. Common `unregister_device_proxy(name)` removes only
direct registrations and raises `KeyError` otherwise. Remove frame entries
through the originating frame.

## Optional async/sync helper

`make_async_sync_factory(async_client_cls=..., sync_client_cls=..., default_async_mode=True)` creates a factory that interprets `async_mode=True/False/None`. `None` uses the configured default. Missing requested modes raise `ValueError` rather than silently falling back. Tango clients are not required to use this helper.

## Compatibility

The common package requires Python 3.7+ and `typing_extensions`. It imports
no transport frameworks. Check each device package for its own dependencies
and supported Python versions.

## Device-specific declarations

`device_proxy_factory.make_pyi.update_device_stub(name, entry)` takes a name
or alias and its transport framework entry. It derives return types from
`async_client_cls`, `sync_client_cls` and `default_async_mode`, then returns
the output directory as a `Path`. Method signatures come from the client stubs.

The generator places `device_proxy_factory-stubs` under the virtual environment's
purelib or the user site-packages directory outside a virtual environment.
It re-exports public names in `__init__.pyi`, writes per-name return types in
`core.pyi` and marks the stubs as partial in `py.typed`. The distributed Factory
files and runtime registrations remain unchanged.
