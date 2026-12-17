# Limitations

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/device_proxy_factory/en/limitations.html) [![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/device_proxy_factory/ja/limitations.html)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Fdevice__proxy__factory-181717?logo=github)](https://github.com/ohara-lab-su/device_proxy_factory/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/device_proxy_factory/en/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.en.html)

1. **Registry support** covers loaded ese774 and gRPC registrations. Packages
   without a supported registry, including Tango, can register a creator directly.
2. **No automatic registration.** `pip install` alone does not register devices. Explicit import or initialization is required by design.
3. **Collisions** across sources, including aliases, raise `ValueError` when
   resolving that name or listing names. Each frame controls its own overwrites.
4. **Static typing** falls back to `Any` for unknown names or modes. Runtime
   registration does not update installed stubs.
5. **No hardware tests.** HTTP/gRPC/Tango connection and device lifecycle have not been integration-tested.
6. **Arguments unchanged.** The core does not transform constructor arguments. `async_mode` is supported only by factories that explicitly implement it.
7. **Process/thread behavior.** Registry is process-local and not shared across processes. Strict synchronization between registration, removal, and construction is not provided.
8. **Python support.** The common package targets Python 3.7 and later.
   Python 3.7 execution is unverified. Check each device package separately.

## Type update limits

An update adds or replaces only the specified name. Removing or renaming a
device leaves old declarations in place. Run updates sharing a destination
one at a time. Outside virtual environments, the user site must be enabled.
The generator refuses to overwrite a symbolic link or a stub package it
does not recognize.
