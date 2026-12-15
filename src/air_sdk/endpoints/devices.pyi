# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES.
# All rights reserved.
# SPDX-License-Identifier: MIT

"""
Stub file for devices endpoint type hints.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Iterator, List, Literal

from air_sdk.air_model import AirModel, BaseEndpointAPI, PrimaryKey
from air_sdk.endpoints.device_instructions import DeviceInstructionEndpointAPI
from air_sdk.endpoints.images import Image
from air_sdk.endpoints.nodes import Node
from air_sdk.endpoints.simulations import Simulation
from air_sdk.types import (
    DevicePciConfig,
    DeviceVmConfig,
    DeviceVmConfigWrite,
)

@dataclass(eq=False)
class Device(AirModel):
    """A child entity plugged into an emulated node, or into a device that runs one.

    A device either boots an operating system of its own (e.g. a DPU) or is
    emulated hardware without one (e.g. a NIC). A device with an OS can host
    devices of its own (a DPU hosts its BMC); a hosted device's parent is
    that device, not a node.

    Attributes:
        id: Unique identifier for the device
        created: Timestamp when the device was created
        modified: Timestamp when the device was last modified
        name: Name of the device, unique among its parent's children
        parent: What this device is plugged into: the emulated `Node`, or the
            `Device` hosting it (a DPU for its BMC). Loaded lazily on first
            attribute access; `parent_type` tells which it is without a
            request
        parent_type: `node` when `parent` is a node, `device` when it is the
            device hosting this one. Read-only, set by the API from the
            parent given at create. `node` from an Air release that does not
            report it yet, where every parent is a node
        has_os: Whether this device boots an operating system of its own.
            A device without one (a NIC) takes no instructions and has
            nothing to reset. A device hosted inside its parent (a DPU's
            BMC) boots one but runs no Air agent, so it takes no
            instructions either, and it is reset with its parent
        emulation_type: Emulation type of this device (e.g. `NIC_ETHERNET`)
        hw_type: Hardware type of this device's emulation type (e.g. `NIC`).
            Read-only. `None` when the emulation type has not been classified
        model: Hardware model this device emulates (e.g. `connectx7`)
        number_of_ports: Ports this device emulates, as resolved at create --
            it can differ from what was requested. `None` when the platform
            declares no port count
        port_type: Port type this device emulates (e.g. `ethernet`)
        default_split: Port split override this device was created with. `None`
            for a device with no OS of its own, and when it uses the platform's
            own default split
        pci_config: The PCI slot this device occupies on its parent
        vm_config: The node this device runs; empty when it boots no OS
        simulator_config: Simulator-engine configuration for this device
    """

    id: str
    created: datetime
    modified: datetime
    name: str
    parent: Node | Device
    has_os: bool
    emulation_type: str | None
    hw_type: str | None
    model: str | None
    number_of_ports: int | None
    port_type: str | None
    default_split: str | None
    pci_config: DevicePciConfig
    vm_config: DeviceVmConfig
    simulator_config: dict[str, Any]
    parent_type: Literal['node', 'device'] = 'node'

    @classmethod
    def get_model_api(cls) -> type[DeviceEndpointAPI]: ...
    @property
    def model_api(self) -> DeviceEndpointAPI: ...
    @property
    def simulation(self) -> Simulation:
        """The simulation this device belongs to.

        A device carries no simulation of its own -- the API derives it from
        the parent. This follows `parent` up to the first node and returns its
        simulation, so it is the same for a DPU and for the BMC hosted on it.
        Costs one request per parent not already loaded: one for a DPU, two
        for its BMC.

        Returns:
            The Simulation of the node this device descends from

        Raises:
            AirModelAttributeError: A parent on the way to the node was kept as
                its raw id, because the API reported a `parent_type` this SDK
                does not know

        Example:
            >>> bmc.simulation.id == dpu.simulation.id == host.simulation.id
            True
        """
        ...

    @property
    def instructions(self) -> DeviceInstructionEndpointAPI:
        """Access the instructions endpoint for this device.

        Only a device which boots an operating system of its own, in a
        simulator container of its own (a DPU), runs instructions. The API
        refuses one for a device with no OS (a NIC), and for a device hosted
        inside its parent (a DPU's BMC), which runs no Air agent of its own.
        Reading this property makes no request; the refusal comes back from
        `create()` as `AirUnexpectedResponse`.

        Returns:
            DeviceInstructionEndpointAPI instance filtered to this device

        Example:
            >>> for instruction in dpu.instructions.list():
            ...     print(instruction.name, instruction.state)
        """
        ...

    @property
    def devices(self) -> DeviceEndpointAPI:
        """Access the devices endpoint for the devices hosted on this device.

        Only a device which boots an operating system of its own can host
        devices. A hosted device (a DPU's BMC) boots one too, but the API
        refuses children under it.

        Returns:
            DeviceEndpointAPI instance filtered to the devices hosted on this
            device

        Raises:
            AirModelAttributeError: This device boots no operating system of its
                own, so it cannot host devices

        Example:
            >>> for device in dpu.devices.list():
            ...     print(device.name)
        """
        ...

    def add_device(
        self,
        *,
        name: str,
        emulation_type: str,
        model: str = ...,
        number_of_ports: int = ...,
        port_type: str = ...,
        default_split: str = ...,
        pci_config: DevicePciConfig = ...,
        vm_config: DeviceVmConfigWrite = ...,
        simulator_image: Image | PrimaryKey = ...,
        simulator_config: dict[str, Any] = ...,
    ) -> Device:
        """Plug a device into this device.

        The parent is this device, so there is no `parent` argument;
        everything else is as in `api.devices.create()`.

        Args:
            name: Name of the device, unique among the children hosted on this
                device across all kinds
            emulation_type: Emulation type to create (e.g. `BMC`)
            model: (optional) Hardware model to emulate; defaults to the
                manifest's first platform
            number_of_ports: (optional) Ports to emulate, from the model's own
                options; not for a device hosted inside its parent
            port_type: (optional) Port type to emulate; defaults from the
                model; not for a device hosted inside its parent
            default_split: (optional) Port split to build the device's
                interfaces at, from the platform's own `split_options`; not for
                a device hosted inside its parent
            pci_config: (optional) The slot on this device; auto-assigned to
                the next free one when omitted
            vm_config: (optional) The node the new device runs. Optional for an
                emulation type hosted inside its parent with a default OS image
                (a DPU's BMC): omit it, or omit `image` inside it, to take the
                manifest's default
            simulator_image: (optional) Pin a simulator build; only for a
                device which boots an OS of its own in its own container, not
                for a device hosted inside its parent
            simulator_config: (optional) Simulator-engine knobs; only keys the
                manifest declares are accepted

        Returns:
            The created Device instance

        Raises:
            AirModelAttributeError: This device boots no operating system of its
                own, so it cannot host devices

        Example:
            >>> bmc = dpu.add_device(name='bmc1', emulation_type='BMC')
        """
        ...

    def list_devices(
        self,
        *,
        name: str = ...,
        search: str = ...,
        limit: int = ...,
        offset: int = ...,
        ordering: str = ...,
        **params: Any,
    ) -> Iterator[Device]:
        """The devices hosted on this device.

        Args:
            name: Filter by exact device name
            search: Search by device name
            limit: Number of results to return per page
            offset: The initial index from which to return the results
            ordering: Order by `created`, `modified` or `name`. Prefix with `-`
                for descending
            **params: Additional query parameters

        Returns:
            Iterator of Device instances

        Raises:
            AirModelAttributeError: This device boots no operating system of its
                own, so it cannot host devices

        Example:
            >>> for device in dpu.list_devices():
            ...     print(device.name, device.has_os)
        """
        ...

    def update(
        self,
        *,
        name: str = ...,
        pci_config: DevicePciConfig = ...,
        vm_config: DeviceVmConfigWrite = ...,
        simulator_config: dict[str, Any] = ...,
    ) -> None:
        """Update this device's properties.

        Args:
            name: New name for the device, unique among its parent's children
            pci_config: Move the device to a different PCI slot on its parent
            vm_config: Update the node this device runs. Merges into the stored
                configuration; only accepted for a device which boots an OS
            simulator_config: Replaces the stored config wholesale -- keys left
                out are removed

        Example:
            >>> device.update(name='dpu01')
            >>> device.update(vm_config={'memory': 32768})
            >>> device.update(pci_config={'pci_address': '0000:04:00.0'})
        """
        ...

    def delete(self) -> None:
        """Delete this device, reclaiming its resources.

        For a device which boots an OS this also removes the node behind it.

        Example:
            >>> device.delete()
        """
        ...

    def reset(self) -> None:
        """Reset this device.

        The API has no per-device reset route, so this goes through
        `bulk_reset` with a single device. It reads `simulation`, which
        follows the parents up to a node and costs a request per parent not
        already loaded. Refused for a device which boots no operating system
        of its own.

        A device hosted inside its parent (a DPU's BMC) is reset with its
        parent, never on its own: resetting the DPU resets the BMC along with
        it, and the API refuses a reset naming the BMC alone, telling you to
        reset the parent instead. The SDK does not check this before sending;
        the API's refusal comes back as `AirUnexpectedResponse`.

        Raises:
            AirUnexpectedResponse: The API refused the reset (status 400), e.g.
                for a device with no OS, or for a hosted device named alone

        Example:
            >>> dpu.reset()  # resets the BMC hosted inside the DPU along with it
        """
        ...

class DeviceEndpointAPI(BaseEndpointAPI[Device]):
    """API client for device endpoints."""

    API_PATH: str
    BULK_RESET_PATH: str
    model: type[Device]

    def create(
        self,
        *,
        name: str,
        parent: Node | Device | PrimaryKey,
        emulation_type: str,
        model: str = ...,
        number_of_ports: int = ...,
        port_type: str = ...,
        default_split: str = ...,
        pci_config: DevicePciConfig = ...,
        vm_config: DeviceVmConfigWrite = ...,
        simulator_image: Image | PrimaryKey = ...,
        simulator_config: dict[str, Any] = ...,
    ) -> Device:
        """Create a device on an emulated node, or on the device that runs one.

        The simulation is derived from the parent, so there is no `simulation`
        argument. A `vm_config` is required for an emulation type which boots
        an operating system (e.g. a DPU), unless it is hosted inside its parent
        with a default OS image (a DPU's BMC), and rejected for one which does
        not boot one (e.g. a NIC).

        Args:
            name: Name of the device, unique among the parent's children across
                all kinds
            parent: The emulated node this device plugs into, or the device
                that runs it (a DPU) for a device hosted inside it. The API
                tells the two apart by id, and reports which in the created
                device's `parent_type`
            emulation_type: Emulation type to create (e.g. `DPU_ETHERNET`,
                `NIC_ETHERNET`)
            model: (optional) Hardware model to emulate (e.g. `bluefield4`,
                `connectx7`); defaults to the manifest's first platform
            number_of_ports: (optional) Ports to emulate, from the model's own
                options
            port_type: (optional) Port type to emulate; defaults from the model
            default_split: (optional) Port split to build the device's
                interfaces at, from the platform's own `split_options`. Needs a
                `vm_config` -- a device with no OS has no port map to split; not
                for a device hosted inside its parent
            pci_config: (optional) The slot on the parent; auto-assigned to the
                next free one when omitted
            vm_config: (optional) The node this device runs. Optional for an
                emulation type hosted inside its parent with a default OS image
                (a DPU's BMC): omit it, or omit `image` inside it, to take the
                manifest's default.
            simulator_image: (optional) Pin a simulator build instead of letting
                resolution pick the newest matching one. Only for a device which
                boots an OS of its own; not for a device hosted inside its parent
            simulator_config: (optional) Simulator-engine knobs; only keys the
                manifest declares are accepted

        Returns:
            The created Device instance

        Example:
            >>> # a DPU: boots its own OS, so it carries a vm_config
            >>> dpu = api.devices.create(
            ...     name='dpu01',
            ...     parent=host,
            ...     emulation_type='DPU_ETHERNET',
            ...     model='bluefield4',
            ...     vm_config={
            ...         'image': bfb_image,
            ...         'cpu': 16,
            ...         'memory': 65536,
            ...         'storage': 20,
            ...     },
            ... )

            >>> # a NIC: emulated hardware with no OS, so no vm_config
            >>> nic = api.devices.create(
            ...     name='nic0',
            ...     parent=host,
            ...     emulation_type='NIC_ETHERNET',
            ...     model='connectx7',
            ...     pci_config={'pci_address': '0000:04:00.0'},
            ... )
            >>> nic.has_os
            False

            >>> # a DPU's BMC: hosted inside the DPU, so the manifest
            >>> # supplies the OS image and the model
            >>> bmc = api.devices.create(
            ...     name='bmc1',
            ...     parent=dpu,
            ...     emulation_type='BMC',
            ... )
        """

    def list(
        self,
        *,
        simulation: Simulation | PrimaryKey = ...,
        parent: Node | Device | PrimaryKey = ...,
        name: str = ...,
        search: str = ...,
        limit: int = ...,
        offset: int = ...,
        ordering: str = ...,
        **params: Any,
    ) -> Iterator[Device]:
        """List devices, optionally filtered.

        Args:
            simulation: Filter to devices in a specific simulation
            parent: Filter to the children of a node, or of the device that
                runs it (a DPU) -- DPUs and NICs alike, since they are rows in
                the same table
            name: Filter by exact device name
            search: Search by device name
            limit: Number of results to return per page
            offset: The initial index from which to return the results
            ordering: Order by `created`, `modified` or `name`. Prefix with `-`
                for descending
            **params: Additional query parameters

        Returns:
            Iterator of Device instances

        Example:
            >>> # every child of a host, in one call
            >>> for device in api.devices.list(parent=host):
            ...     print(device.name, device.has_os)

            >>> # the devices hosted inside a DPU, by the DPU itself
            >>> for device in api.devices.list(parent=dpu):
            ...     print(device.name)

            >>> for device in api.devices.list(simulation=sim, ordering='name'):
            ...     print(device.name)
        """
        ...

    def get(self, pk: PrimaryKey) -> Device:
        """Get a specific device by ID.

        Args:
            pk: The device ID (string or UUID)

        Returns:
            The Device instance

        Example:
            >>> device = api.devices.get('device-id')
        """
        ...

    def update(
        self,
        *,
        device: Device | PrimaryKey,
        name: str = ...,
        pci_config: DevicePciConfig = ...,
        vm_config: DeviceVmConfigWrite = ...,
        simulator_config: dict[str, Any] = ...,
    ) -> Device:
        """Update a device by ID.

        `emulation_type`, `model`, `number_of_ports`, `port_type`, `parent`,
        `parent_type`, `has_os`, `simulator_image` and `default_split` are fixed
        at create (`parent_type` and `has_os` by the API, from the parent and
        from whether the device boots an OS) and are refused here rather than
        ignored. To change one, delete the device and create it again.

        Args:
            device: The device to update (Device object or ID)
            name: New name for the device
            pci_config: Move the device to a different PCI slot on its parent
            vm_config: Update the node this device runs; merges into the stored
                configuration
            simulator_config: Replaces the stored config wholesale

        Returns:
            The updated Device instance

        Example:
            >>> device = api.devices.update(device=dpu, vm_config={'memory': 32768})
        """
        ...

    def patch(
        self,
        pk: PrimaryKey,
        *,
        name: str = ...,
        pci_config: DevicePciConfig = ...,
        vm_config: DeviceVmConfigWrite = ...,
        simulator_config: dict[str, Any] = ...,
    ) -> Device:
        """Update a device's properties.

        Args:
            pk: The device ID (string or UUID)
            name: New name for the device
            pci_config: Move the device to a different PCI slot on its parent
            vm_config: Update the node this device runs; merges into the stored
                configuration
            simulator_config: Replaces the stored config wholesale

        Returns:
            The updated Device instance

        Example:
            >>> device = api.devices.patch('device-id', name='dpu02')
        """
        ...

    def delete(self, pk: PrimaryKey) -> None:
        """Delete a device by ID.

        Args:
            pk: The device ID (string or UUID)

        Example:
            >>> api.devices.delete('device-id')
        """
        ...

    def bulk_reset(
        self,
        *,
        simulation: Simulation | PrimaryKey,
        devices: List[Device | PrimaryKey],
    ) -> None:
        """Reset several devices at once.

        Every device must boot an operating system of its own and belong to the
        given simulation, which must be `ACTIVE`. Including a NIC is refused --
        there is nothing to reset without an OS.

        A device hosted inside its parent (a DPU's BMC) is reset with its
        parent: named alongside its parent, the API drops it from the reset,
        since resetting the parent resets it along with it; named without its
        parent it is refused, and the whole request fails telling you to reset
        the parent instead.

        Unlike the node bulk actions this route is not nested under the
        simulation, so the simulation is named in the payload instead.

        Args:
            simulation: The simulation the devices belong to
            devices: The devices to reset

        Raises:
            AirUnexpectedResponse: The API refused the request (status 400),
                e.g. for a device with no OS, a device outside the simulation,
                or a hosted device named without its parent

        Example:
            >>> api.devices.bulk_reset(simulation=sim, devices=[dpu1, dpu2])
        """
        ...
