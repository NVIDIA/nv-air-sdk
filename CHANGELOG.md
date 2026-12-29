# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

# [1.15.0] - 2026-12-28
- Fixed `repr()` of a publish access record sending an API request. Printing an `ImagePublishAccessRecord` or a `MarketplaceDemoPublishAccessRecord`, as a debugger, a log line or an interactive prompt does, fetched the record's image or marketplace demo with a `GET`, and raised when that request failed. The representation now shows the record's own fields and sends no request. `record.image` and `record.marketplace_demo` still load the related object when read.
- Added `console_password` to `Node`: the password for signing in to the node's VNC console. It is read-only and always present, so loading a node from an Air release that does not report it raises `AirModelAttributeError`. It is left out of a printed node so the password does not end up in logs, and loading a node no longer warns that the SDK failed to assign the `console_password` field.
- Passing `console_password` when creating or updating a node is no longer silently ignored. It is sent to the API, which rejects it because the password is read-only, so remove it from those calls.

# [1.14.1] - 2026-12-22
- Fixed a spurious warning on plugin image manifests whose simulator image belongs to no organization. The API reports `org_name` as `None` for such a manifest, and `api.plugin_image_manifests.list()`, `get()` and `create()` raised a `UserWarning` ending in "Consider updating your SDK" for each one, although no newer SDK changed it. `PluginImageManifest.org_name` is now typed `str | None` and reads `None` without a warning.

# [1.14.0] - 2026-12-07
- The package description on PyPI and the heading of the API reference use the product name NVIDIA DSX Air.
- Added `hw_type` to `Device`: the hardware type of the device's emulation type, such as `NIC` or `DPU`. It is read-only, and is `None` for a device whose emulation type has not been classified.

# [1.13.0] - 2026-12-01
- `api.devices.create()` and `api.devices.list()` take a device as `parent` (a DPU) as well as a node, so a device that hosts others is used like a node: `bmc = dpu.add_device(name='bmc1', emulation_type='BMC')`, `dpu.list_devices()`, `dpu.devices.list()`. Needs an API with the matching change.
- `Device.parent` is the `Node` a device plugs into, or the `Device` hosting it (a DPU for its BMC), and the new read-only `Device.parent_type` (`node` or `device`) says which without a request. Against an Air release that does not report `parent_type` yet, every parent is a node and `parent_type` reads `node`.
- Added `Device.simulation`, the simulation of the node a device descends from, following the parents up from a hosted device. `Device.reset()` uses it. A device hosted inside its parent (a DPU's BMC) is reset with its parent, not on its own: `dpu.reset()` resets the BMC along with it, and the API refuses a reset naming the BMC alone, which `Device.reset()` and `api.devices.bulk_reset()` raise as `AirUnexpectedResponse`. A BMC named alongside its DPU in `bulk_reset()` is dropped by the API and reset with the DPU.
- A device hosted inside its parent with a default OS image (a DPU's BMC) needs no `image` in `vm_config`, and no `vm_config` at all: omit either in `api.devices.create()` and `Node.add_device()` to take the manifest's default. `model` is optional for it too and defaults to the manifest's first platform.
- `api.images.list(provider=...)` accepts `FILE`, the provider of a raw file handed to a simulator as-is, such as a BMC OS image.
- Added `hosting`, `os_read_only` and `default_os_image` to `PluginImageManifest`. `hosting` and `os_read_only` are set at create; `default_os_image` can also be changed afterwards with `manifest.update(default_os_image=...)` or `api.plugin_image_manifests.patch(...)`, and `None` clears it.
- Added `hidden` to `Image`, which hides an image from organizations that do not own it.
- Added `image_provider` and `image_hidden` to `ImagePublishAccessRecord`, which report the provider and `hidden` value of the record's image.
- Reading the ID of a related object no longer requires an API call.
- Added `Node.remove_snapshots()` and `api.nodes.remove_snapshots()` to remove a node's saved state from one checkpoint or all of them, unlocking its image and other checkpoint-locked settings. Pass `checkpoint=` for one checkpoint or `all_checkpoints=True` for all of them. The next start from that checkpoint boots the node fresh while every other node is restored, and a checkpoint left holding no nodes is deleted. The simulation must be `INACTIVE`. Needs an Air release that includes this endpoint.
- The checkpoints example notebook shows how to remove a node from a checkpoint.
- Added support for emulated nodes and devices.
- Added device instructions: a new `api.device_instructions` endpoint and `Device.instructions`.
- Added `device` to `Interface`, so `api.interfaces.create()` can attach an interface to a device, and `api.interfaces.list(device=...)` lists the interfaces of a device.

# [1.12.0] - 2026-11-17
- Fixed the deprecated `links.bulk_create()` rejecting a tuple, generator or other iterable of link dicts with `TypeError` since 1.13.0. It again accepts any iterable of link dicts, as it did in 1.11.0, not only a list. Passing a string, bytes or a single dict instead of an iterable of dicts raises `TypeError` with a clear message.
- Added breakout options for nodes managed by a platform: you can now see how a node's physical ports are currently split, which splits each supports, and which interfaces each carries.
- Added bulk breakout for nodes managed by a platform: you can now re-split several of a node's ports in a single request, which is applied in full or not at all and returns the interfaces it created. On these nodes, use bulk breakout instead of breaking out or reverting interfaces one at a time, which isn't supported for them.
- Added support for marketplace demo previews. A restricted demo can now be published in "preview" mode, which lists it for every authenticated user while keeping provisioning limited to the allowlisted organizations. Pass `preview=True` when publishing or requesting a visibility change, and read the new `preview`, `is_owned_by_client`, `access_request_status`, and `can_provision` fields on `MarketplaceDemo`. `can_provision` tells you whether your organization can launch a demo it can see, so check it before calling `provision()`. Demos can also be filtered by `is_owned_by_client`.
- Added marketplace demo access requests. An organization that cannot yet provision a preview demo can request access with `marketplace_demo.request_access(company_name=...)` and read its own request with `marketplace_demo.get_access_request()`. Administrators review requests through the new `api.marketplace_demo_access_requests` endpoint, which supports listing, retrieving, and accepting or denying a request. Accepting one adds the requesting organization to the demo's allowlist.
- Added `preview` and `prefer_preview` to `MarketplaceDemoPublishAccessRecord`, plus a `preview` option on its `approve()` and `set_visibility()` actions.
- Added examples for demo previews and access requests to the marketplace demo and publishing example notebooks.
- The new preview fields read as `None` against an Air deployment that does not report them yet, so upgrading the SDK ahead of the API is safe.
- Fixed argument validation being silently skipped on some arguments, which now raise `TypeError` when given the wrong type instead of sending a malformed request. Affects the `simulation` argument of `simulations.create_service()`, and the `links` argument of the deprecated `links.bulk_create()`, which must now be a list of dicts.
- Fixed argument validation on Python 3.14, which emitted a `DeprecationWarning` for some arguments and broke when warnings are treated as errors.

# [1.11.0] - 2026-10-27
- Added a ZTP template API, exposed as `api.ztp_templates`. A ZTP template is the starting point offered in the ZTP editor for one OS type - a script for Cumulus, a configuration object for NVOS - and is shared across the platform rather than owned by an organization. Templates are identified by their OS type, so `api.ztp_templates.get('cumulus')` reads one directly. Any client with an Air role can read a template; creating, updating and deleting are restricted to Admin and SRE clients. Editing a template never changes the ZTP configuration a simulation has already saved.
- A simulation's ZTP configuration now holds one entry per OS type, so a simulation can carry an NVOS ZTP configuration alongside, or instead of, a Cumulus script. `ZTPScript.ztp_configs` holds it, keyed by OS type: `cumulus` is the provisioning script and `nvos` the ZTP JSON object. `ZTPScript.content` is still the Cumulus script, and is `None` when only NVOS is configured, so code that reads `content` should handle `None`.
- Use this release or later for NVOS ZTP. Earlier releases expect `content` to be a string, so they fail to print the ZTP script of an NVOS-only simulation.
- `simulation.create_ztp_script()`, `simulation.update_ztp_script()`, `ZTPScript.update()` and the `api.ztp_scripts` methods accept `ztp_configs` as well as `content`. An update writes only the OS types it is given and keeps the others.
- An update removes each OS type set to `None`, so `simulation.update_ztp_script(ztp_configs={'nvos': None})` removes only the NVOS configuration. An update that would remove the last OS type raises `AirUnexpectedResponse`; delete the configuration with `simulation.delete_ztp_script()` or `ZTPScript.delete()` instead.
- `ztp_configs` and a `ztp` object on topology import need an Air release with per-OS ZTP support. On an older Air, creating with `ztp_configs` fails, updating with `ztp_configs` changes nothing, and importing with a `ztp` object fails.
- Added `api.ztp_scripts.create()`, the same as `simulation.create_ztp_script()` but taking a simulation or its ID.
- Topology imports accept `ztp` as an object keyed by OS type, as well as the Cumulus script string. Exports from an Air release with per-OS ZTP support always write `ztp` as that object, also for Cumulus-only simulations, so code that reads `ztp` as the script should read its `cumulus` entry.
- `api.ztp_scripts.delete()` accepts only `simulation`, and `ZTPScript.delete()` accepts no argument. They used to accept any other argument and send it in the request body, where the API ignored it; an unknown argument now raises `TypeError` instead of deleting the whole configuration.
- A printed `ZTPScript` now lists its configured OS types.
- The ZTP script example notebook shows per-OS configuration, and no longer assumes every configuration has a Cumulus script.

# [1.10.0] - 2026-10-06
- Added `advanced_mountpoint` to `Image`, for an image whose operating system root is not a single partition and so cannot be named by `mountpoint`. Set it to `{'type': 'overlay', ...}` to declare a root assembled from several volumes, or to `{'type': 'plain', 'partition': '/dev/sda4'}` to declare a single-partition root as an object. An image names its root once, so set `mountpoint` or `advanced_mountpoint`, not both; pass `None` for the other when switching. `mountpoint` is unchanged, and images that use it need no update.
- Added `partition` to OS template render entries, which sends one rendered file to a filesystem other than the rest of the template's files. Takes a filesystem label or `/dev/` path, optionally followed by `:` and a path within it, and defaults to the image's own root file system. This lets a single template write both into the root and onto a volume outside it.

# [1.9.0] - 2026-09-29
- Added support for node placement-group.
- Added placement-group examples for node operations and simulation import/export.
- Added `secrets` field to `PluginImageManifest`.
- Widened `PluginImageManifest.artifacts_directory_max_size_gb` from `int` to `float`.

# [1.8.0] - 2026-09-08
- Added a NOS Manifest API for platform injection: new `os_image_manifests`, `os_templates`, and `platform_information` endpoints, exposed as `api.os_image_manifests`, `api.os_templates`, and `api.platform_information`.
- Added resource-level history access. `Simulation`, `Node`, `Image`, and `MarketplaceDemo` objects now expose `list_history()` and `get_history_filters()` for reading that specific resource's change history and its available filter values, without going through the top-level `histories` endpoint.

# [1.7.1] - 2026-09-02
- Raised the default `wait_for_state()` timeout from 2 minutes to 10 minutes, so waiting on a slow simulation start or shutdown no longer times out on a healthy simulation. The timeout is only an upper bound - the call still returns as soon as the target state is reached - so this does not slow down fast transitions. Pass `timeout=` for a tighter bound.

# [1.7.0] - 2026-08-27
- Added compute hour balances to `Organization` / `ResourceBudget`. `total_compute_hours` reports the compute hours the organization has been granted (including hours already consumed, and excluding voided or expired grants), and `remaining_compute_hours` reports a cached estimate of the compute hours it has left to spend. Both are read-only and are `None` when read from an Air deployment that does not yet report them.
- Addressed high-severity OSS vulnerabilities identified by internal security scanning.
- Fixed spurious warnings on Python 3.13 caused by stricter `typing.ForwardRef` handling when parsing `NodeInstruction.data`.
- Fixed `Simulation.documentation` still being returned by `GET` requests after the API dropped support for setting it via `POST`.
- Fixed incorrect return-type annotations in the ZTP script example notebook.

# [1.6.1] - 2026-08-09
- Fixed `Node.management_ip` / `Node.management_mac` returning `None` on nodes whose only management interface is not named `eth0` - most visibly `oob-mgmt-server`, which manages over `eth1`. The deprecated aliases now fall back to the node's sole management interface, restoring the pre-1.6.0 value. Nodes with several management interfaces and no `eth0` still return `None`; read `management_interfaces` for those. Assignment is unchanged and still raises, since a flat write always targets `eth0`.

# [1.6.0] - 2026-08-05
- Added `expected_resource_usage` as a read-only field to the MarketplaceDemo-related features.
- Added support for multiple management interfaces per node. `Node` now exposes a `management_interfaces` field mapping each interface name (e.g. `eth0`, `eth1`) to its `{ip, mac_address}`, and `nodes.create()` / `update()` / `patch()` accept `management_interfaces`.
- Deprecated the `management_ip` and `management_mac` node attributes. They continue to work as backward-compatible aliases for the default (`eth0`) management interface but now emit a `DeprecationWarning`; use `management_interfaces` instead. Assigning them on a node with multiple management interfaces raises an error to avoid silently diverging from the server.
- Added Publish Access Record (PAR) support for `Image` and `MarketplaceDemo`, via a new `image_publish_access_records` endpoint, letting organizations control which other organizations can access their published images and demos.
- Addressed high-severity OSS vulnerabilities identified by internal security scanning.


# [1.5.0] - 2026-07-15
- **Removed NetQ SaaS support.** NetQ SaaS reached end-of-life in December 2025 and has been removed from DSX Air. If you still need NetQ support in DSX Air, please use the NetQ image instead. The following NetQ-SaaS API surface has been removed:
  - **`Simulation` fields** — `auto_netq_enabled`, `netq_username`, and `netq_password`. These are no longer present on `Simulation` objects (not returned by the API) and are no longer accepted in `create()` / `update()` payloads.
  - **`Simulation` methods** — `enable_auto_netq()` and `disable_auto_netq()`. Removed from both the `Simulation` model and `SimulationEndpointAPI`.
  - **`simulations.list()` filter** — the `auto_netq_enabled` keyword argument. Simulations can no longer be filtered by NetQ status.
- Added support for dynamically changing a node's boot order.
- Added `Training.get_workbenches()` for listing the workbench simulations tied to a training.
- Added `Training.display_name`.
- Added a cloud-init usage example notebook.

# [1.4.0] - 2026-05-26
- Added new Image Sharing and Checkpoints sections to Jupyter Notebook examples.

# [1.3.1] - 2026-05-06
- Redacted a real looking registration token after it was flagged by GitHub.

# [1.3.0] - 2026-04-23
- Updated the SDK models and parsing to match the current API contract.
- Rebranded SDK docs to DSX Air.
- Renamed disable_auto_oob_dhcp to enable_dhcp and "attributes" to "labels" for the Node and Interface endpoints.
- Updated SDK Jupyter Notebook examples.
- Added org_id and ngc_org_name fields to the Organization dataclass given recent API changes.

# [1.2.0] - 2026-03-25
- Added `Checkpoint` model and `CheckpointEndpointAPI` to the SDK, enabling users to list, retrieve, update, and delete simulation checkpoints.
- Changed stubs of delete method in `ServiceEndpointAPI` to accept service ID only
- Introduced the Links endpoint as a proper RESTful resource, replacing the legacy connect()/disconnect() interface methods
- Interface connection handling is now managed by the Links API
- Fixed inconsistencies between the Manifest API and the SDK
- Improved SDK warnings
- Restored `Interfaces.connect()` / `.disconnect()` as backward-compatible (v1/v2-style) methods, backed by a new `set-connection` action, alongside no-op handling for other deprecated interface connect/disconnect call patterns so old code degrades gracefully instead of erroring.
- Restored backward-compatible `mgmt_ip` / `mgmt_mac` values inside `Node.metadata` for v1/v2 consumers that read them from metadata rather than the top-level `management_ip` / `management_mac` fields.
- Fixed an import error in the Links endpoint caused by a `typing_extensions` dependency.

# [1.1.0] - 2026-02-24
- Added support for breaking out network interfaces into sub-interfaces and reverting them back, implementing the v3 API breakout endpoints as interface actions
- Added backward compatibility with legacy Air and to provide users with a way to store custom metadata
- Fixed an issue that we were printing the user API key in ⁠with_ngc_config function
- Due to the design of the SDK we could interacting with the management MAC's and IP's without needing to update the SDK but the existence of those fields wasn't shown to the users so this MR is here to fix this
- Implemented comprehensive SDK support for the new Training API endpoints
- Implemented automatic PATCH requests when setting model attributes, restoring backward compatibility with the v1 SDK behavior where attribute assignments would automatically sync with the API.
- Fixed an issue that some of Image fields are marked as remove fields and they is exist
- Fixed handling of API fields conflicting with model properties
- Fixes for node + node instructions + system node endpoints

# [1.0.0] - 2026-01-26
- Added initial functionality
