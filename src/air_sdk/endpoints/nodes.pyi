# SPDX-FileCopyrightText: Copyright (c) 2025-2026 NVIDIA CORPORATION & AFFILIATES.
# All rights reserved.
# SPDX-License-Identifier: MIT

"""
Stub file for simulations endpoint type hints.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Iterator, List, Literal, TypedDict

from air_sdk.air_model import AirModel, BaseEndpointAPI, PrimaryKey
from air_sdk.bc.cloud_init import CloudInit
from air_sdk.endpoints import UserConfig
from air_sdk.endpoints.checkpoints import Checkpoint
from air_sdk.endpoints.devices import Device, DeviceEndpointAPI
from air_sdk.endpoints.history import HistoryModelMixin
from air_sdk.endpoints.images import Image
from air_sdk.endpoints.interfaces import Interface, InterfaceEndpointAPI
from air_sdk.endpoints.links import LinkEndpointAPI
from air_sdk.endpoints.node_instructions import NodeInstructionEndpointAPI
from air_sdk.endpoints.services import Service, ServiceEndpointAPI
from air_sdk.endpoints.simulations import Simulation
from air_sdk.endpoints.systems import System
from air_sdk.types import (
    DevicePciConfig,
    DeviceVmConfigWrite,
    InterfaceBreakoutEntry,
    NodeBreakoutOption,
    NodeManagementInterfaceInfo,
)

BootDevice = Literal['hd', 'network', 'cdrom']
BootConfig = BootDevice | list[BootDevice]

class NodeLabels(TypedDict, total=False):
    """Node labels for topology organization."""

    group: str | None
    model: str | None
    sku: str | None
    rack_name: str | None
    rack_unit: int | None
    scalable_unit: int | None
    rail_index: int | None
    data_hall: str | None
    tray_index: int | None
    role: str | None
    pod: int | None
    superspine_group: int | None
    plane_id: int | None

class NodeAdvanced(TypedDict, total=False):
    """Advanced node configuration options."""

    secureboot: bool | None
    uefi: bool | None
    tpm: bool | None
    cpu_options: Literal['ssse3', 'sse4.1', 'sse4.2', 'popcnt'] | None
    cpu_mode: Literal['custom', 'host-model', 'host-passthrough']
    boot: BootConfig
    nic_model: Literal['virtio', 'e1000']

class NodeCDROM(TypedDict, total=False):
    """CD-ROM configuration for a node."""

    image: Image | None

class NodeCDROMWrite(TypedDict):
    """CD-ROM assignment payload for node write operations.

    Use as the `cdrom` argument to `create`/`update`/`patch` to attach or
    replace a node's CD-ROM image; pass `cdrom=None` instead to eject.

    Attributes:
        image: Image object or image ID to insert into the node's CD-ROM drive.
    """

    image: Image | PrimaryKey

class StoragePCIField(TypedDict, total=False):
    """Represents a single storage PCI drive configuration.

    Used in storage_pci as: dict[str, StoragePCIField]
    where keys are dynamic drive names like "drive1", "drive2", etc.
    """

    name: str | None
    size: int | None
    type: Literal['NVME'] | None

class CloudInitAssignment(TypedDict):
    """Response payload for cloud-init assignment."""

    user_data: UserConfig | None
    meta_data: UserConfig | None

@dataclass(eq=False)
class Node(HistoryModelMixin, AirModel):
    """Node model representing a network node.

    Attributes:
        id: Unique identifier for the node
        name: Human-readable name of the node
        created: Timestamp when the node was created
        modified: Timestamp when the node was last modified
        state: Current state of the node
        category: Category of the node
        status_from_worker: Status of the node from the worker
        split_options: Split options for the node
        cpu: CPU of the node
        memory: Memory of the node
        storage: Storage of the node
        pos_x: X position of the node
        pos_y: Y position of the node
        labels: Labels of the node
        placement_group: Simulation-local co-location group; an empty string means
            the node is ungrouped. Defaults to empty on older API responses.
        metadata: Custom metadata for the node (JSON string)
        advanced: Advanced attributes of the node
        cdrom: CDROM attributes of the node
        storage_pci: Storage PCI attributes of the node
        cloud_init: Cloud-Init assignments of the node
        management_interfaces: Mapping of interface name to management address
            info (for example `eth0`, `eth1`). Absent when the node has no
            management addresses.
        console_password: Password for signing in to the node's VNC console.
            Read-only.
        emulation_type: Emulation type this node was created with, or `None`
            for a node with no simulator behind it
        model: Hardware model the node emulates
        number_of_ports: Ports the node emulates, as resolved at create
        port_type: Port type the node emulates (for example `ethernet`)
        default_split: Port split override the node was created with, or `None`
            when it uses the platform's own default
        simulator_config: Simulator-engine configuration for this node
    """

    id: str
    created: datetime
    modified: datetime
    name: str
    simulation: Simulation
    image: Image
    state: str
    category: str
    status_from_worker: str
    split_options: list[int] | None
    cpu: int
    memory: int
    storage: int
    pos_x: int
    pos_y: int
    labels: NodeLabels | None
    metadata: str | None
    advanced: NodeAdvanced
    cdrom: NodeCDROM | None
    storage_pci: dict[str, StoragePCIField] | None
    management_interfaces: dict[str, NodeManagementInterfaceInfo] | None
    console_password: str
    emulation_type: str | None
    model: str | None
    number_of_ports: int | None
    port_type: str | None
    default_split: str | None
    simulator_config: dict[str, Any] | None

    placement_group: str = ''

    @classmethod
    def get_model_api(cls) -> type[NodeEndpointAPI]: ...
    @property
    def model_api(self) -> NodeEndpointAPI: ...
    def update(
        self,
        *,
        name: str = ...,
        image: Image = ...,
        cpu: int = ...,
        memory: int = ...,
        storage: int = ...,
        pos_x: int = ...,
        pos_y: int = ...,
        labels: dict[str, Any] = ...,
        placement_group: str = ...,
        metadata: str | None = ...,
        advanced: dict[str, Any] = ...,
        cdrom: NodeCDROMWrite | None = ...,
        storage_pci: dict[str, StoragePCIField] | None = ...,
        management_interfaces: dict[str, NodeManagementInterfaceInfo] = ...,
        simulator_config: dict[str, Any] = ...,
    ) -> None:
        """Update the node's properties.

        Note:
            Placement-group edits require an INACTIVE simulation with no
            non-deleted checkpoints. Update the parent of a generated child;
            the API propagates membership to its direct children. Refresh any
            previously fetched child objects to see the updated membership.

        Args:
            name: Name of the node
            image: Image of the node
            cpu: CPU of the node
            memory: Memory of the node
            storage: Storage of the node
            pos_x: X position of the node
            pos_y: Y position of the node
            management_interfaces: Per-interface management addresses
            simulator_config: Simulator-engine configuration; the payload
                replaces the stored config wholesale
            labels: Labels of the node
            placement_group: Case-sensitive co-location group, at most 64
                characters. Omit to leave unchanged; pass `''` to clear.
                The API trims surrounding whitespace. `None` is not supported.
            metadata: Custom metadata for the node (JSON string)
            advanced: Advanced attributes of the node
            cdrom: CD-ROM assignment; `{'image': <Image or id>}` to attach or
                replace, or `None` to eject
            storage_pci: Storage PCI of the node

        Example:
            >>> node = api.nodes.update(
            ...     name='my-node',
            ...     image=image,
            ...     cpu=1,
            ...     memory=1024,
            ...     storage=10,
            ...     pos_x=0,
            ...     pos_y=0,
            ...     labels={'key': 'value'},
            ...     advanced={'key': 'value'},
            ...     storage_pci={'key': 'value'},
            ... )

            # attach or replace the CD-ROM image
            >>> node.update(cdrom={'image': 'image-id'})

            # eject the CD-ROM
            >>> node.update(cdrom=None)

            >>> node.update(placement_group='rack-a')
            >>> node.update(placement_group='')  # Remove group membership.
        """
        ...

    def clear_cloud_init_assignment(self, **kwargs: Any) -> None:
        """Clear cloud-init assignment for this node (V3).

        Removes any user_data and meta_data cloud-init configurations from this node.

        Example:
            >>> node.clear_cloud_init_assignment()
        """
        ...

    @property
    def instructions(self) -> NodeInstructionEndpointAPI:
        """Access the instructions endpoint for this node.

        Returns:
            NodeInstructionEndpointAPI instance scoped to this node

        Example:
            >>> node = api.nodes.get('node-id')
            >>> for instruction in node.instructions.list():
            ...     print(instruction.name)
        """
        ...

    @property
    def interfaces(self) -> InterfaceEndpointAPI:
        """Access the interfaces endpoint for this node.

        Returns:
            InterfaceEndpointAPI instance scoped to this node

        Example:
            >>> node = api.nodes.get('node-id')
            >>> for interface in node.interfaces.list():
            ...     print(interface.name)
        """
        ...

    @property
    def links(self) -> LinkEndpointAPI:
        """Access the links endpoint for this node.

        Returns:
            LinkEndpointAPI instance filtered for this node's links

        Example:
            >>> for link in node.links.list():
            ...     print(link.id)
        """
        ...

    @property
    def devices(self) -> DeviceEndpointAPI:
        """Access the devices endpoint for this node's children.

        Returns:
            DeviceEndpointAPI instance filtered to this node's children

        Example:
            >>> for device in node.devices.list():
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
        """Plug a device into this node.

        The device is created under this node, so there is no `parent` to pass.
        The remaining arguments are those of `api.devices.create()`.

        Args:
            name: Name of the device, unique among this node's children across
                all kinds
            emulation_type: Emulation type to create (e.g. `DPU_ETHERNET`,
                `NIC_ETHERNET`)
            model: (optional) Hardware model to emulate (e.g. `bluefield4`,
                `connectx7`); defaults to the manifest's first platform
            number_of_ports: (optional) Ports to emulate, from the model's own
                options
            port_type: (optional) Port type to emulate; defaults from the model
            default_split: (optional) Port split to build the device's
                interfaces at, from the platform's own `split_options`
            pci_config: (optional) The slot on this node; auto-assigned to the
                next free one when omitted
            vm_config: (optional) The node this device runs. Optional for an
                emulation type hosted inside its parent with a default OS image
                (a DPU's BMC): omit it, or omit `image` inside it, to take the
                manifest's default
            simulator_image: (optional) Pin a simulator build instead of letting
                the API pick one
            simulator_config: (optional) Simulator-engine knobs; only keys the
                manifest declares are accepted

        Returns:
            The created Device instance

        Example:
            >>> nic = host.add_device(
            ...     name='nic0',
            ...     emulation_type='NIC_ETHERNET',
            ...     model='connectx7',
            ... )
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
        """This node's children -- DPUs and NICs alike, in one call.

        Returns:
            Iterator of Device instances

        Example:
            >>> for device in host.list_devices():
            ...     print(device.name, device.has_os)
        """
        ...

    @property
    def services(self) -> ServiceEndpointAPI:
        # fmt: off
        """Query for the related services of the node.

        Returns:
            ServiceEndpointAPI instance filtered for this node's services

        Example:
            >>> for service in node.services.list():
            ...     print(f'{service.name}: {service.worker_fqdn}:{service.worker_port}')
            >>>
            >>> # Create service by interface ID
            >>> service = node.services.create(
            ...     name='ssh-service',
            ...     interface='interface-id',
            ...     node_port=22,
            ...     service_type='SSH'
            ... )
        """
        ...
        # fmt: on
    def create_service(
        self,
        *,
        interface_name: str,
        node_port: int,
        name: str = ...,
        service_type: Literal['SSH', 'HTTPS', 'HTTP', 'OTHER'] = ...,
    ) -> Service:
        """Create service by resolving interface name (v3 convenience).

        Args:
            interface_name: Interface name on this node (e.g., 'eth0', 'swp1')
            node_port: Port number on the node/interface
            name: Service name
            service_type: Service type - 'SSH', 'HTTPS', 'HTTP', or 'OTHER'

        Returns:
            Service object

        Raises:
            ValueError: If interface not found on this node

        Example:
            >>> service = node.create_service(
            ...     interface_name='eth0',
            ...     name='ssh-service',
            ...     node_port=22,
            ...     service_type='SSH',
            ... )
        """
        ...

    def delete_all_node_instructions(self) -> None:
        """Delete all node instructions for this node.

        Example:
            >>> node = api.nodes.get('node-id')
            >>> node.delete_all_node_instructions()
        """
        ...

    @property
    def cloud_init(self) -> CloudInit:
        """Get the cloud-init assignment for this node.

        Returns:
            CloudInit object containing user_data and meta_data assignments

        Example:
            >>> cloud_init = node.cloud_init
            >>> print(cloud_init.user_data)
            >>> print(cloud_init.meta_data)
        """
        ...

    def reset(self) -> None:
        """Reset this node.

        Resetting the node emulates the hardware reset button on physical machines
        where the machine is immediately restarted without a clean shutdown of the
        operating system. For nodes that are not currently running, this means simply
        booting them back up.

        Example:
            >>> node.reset()
        """
        ...

    def rebuild(self) -> None:
        """Rebuild this node.

        Rebuilding a node means returning the node to the state of its simulation's
        current checkpoint.
        When rebuilding from the initial state, all repeatable instructions
        for this node will be applied. All existing instructions created for this node
        which have not yet been completed will be failed. All existing instructions
        created for this node which have not yet been delivered will be cancelled.

        Example:
            >>> node.rebuild()
        """
        ...

    def remove_snapshots(
        self,
        *,
        checkpoint: Checkpoint | PrimaryKey | None = None,
        all_checkpoints: bool = False,
    ) -> None:
        """Remove this node's saved state from one checkpoint or all of them.

        While a checkpoint holds a node, some of the node's settings, such as its
        image, storage size and management MACs, are locked. Removing the node's
        snapshot unlocks them once no checkpoint holds the node. The next start from
        the checkpoint boots this node fresh while every other node is restored.

        The simulation must be ``INACTIVE`` and a given checkpoint must be
        ``COMPLETE`` and hold this node. A checkpoint left holding no nodes is
        deleted. With ``all_checkpoints`` the removal is all-or-nothing: if any
        checkpoint refuses, none are changed.

        Args:
            checkpoint: The checkpoint object or ID to remove the node from
            all_checkpoints: Remove the node from every checkpoint instead

        Raises:
            ValueError: Unless exactly one of ``checkpoint`` or
                ``all_checkpoints=True`` is given
            AirUnexpectedResponse: If the API refuses the removal

        Example:
            >>> # Remove the node from a single checkpoint
            >>> node.remove_snapshots(checkpoint=checkpoint)

            >>> # Remove the node from every checkpoint
            >>> node.remove_snapshots(all_checkpoints=True)
        """
        ...

    def breakout_options(
        self,
        *,
        interfaces: str | List[Interface | PrimaryKey] = ...,
        include_single_option_ports: bool = ...,
    ) -> dict[str, NodeBreakoutOption]:
        """Get how this node's physical ports are split, and how else they may be.

        Only nodes managed by a platform have breakout options. By default only
        ports whose split can be changed are returned.

        Args:
            interfaces: Interface IDs, as a comma-separated string or a list
                of Interface objects or IDs. Only the ports carrying at least
                one of these interfaces are returned, each with all of its
                interfaces. Every ID must be one of the node's own ports.
            include_single_option_ports: Also return ports with a single
                entry in `split_options`, whose split cannot be changed.
                Defaults to `False`. Applied together with `interfaces`.

        Returns:
            A mapping keyed by each port's display name to its current split,
            supported splits and interfaces

        Example:
            >>> options = node.breakout_options()
            >>> options['swp1']['split']
            '1x'
            >>> options['swp1']['split_options']
            ['1x', '2x', '4x']
            >>>
            >>> # Only the ports carrying these interfaces
            >>> node.breakout_options(interfaces=[iface1, iface2])
            >>> # Every port, including those whose split is fixed
            >>> node.breakout_options(include_single_option_ports=True)
        """
        ...

    def bulk_breakout(
        self, *, interfaces: List[InterfaceBreakoutEntry]
    ) -> List[Interface]:
        """Re-split several of this node's physical ports at once.

        Shorthand for `api.interfaces.bulk_breakout(node=node, ...)`.

        Args:
            interfaces: The ports to re-split, as `{'id': ..., 'split': ...}`
                entries. `id` may be an Interface or an interface ID.

        Returns:
            Every interface the request created, in name order

        Example:
            >>> options = node.breakout_options()
            >>> created = node.bulk_breakout(
            ...     interfaces=[
            ...         {'id': options['swp1']['interfaces'][0]['id'], 'split': '4x'},
            ...         {'id': options['swp2']['interfaces'][0]['id'], 'split': '1x'},
            ...     ]
            ... )
        """
        ...

class NodeEndpointAPI(BaseEndpointAPI[Node]):
    """API client for simulation endpoints."""

    API_PATH: str
    model: type[Node]

    def create(
        self,
        *,
        name: str,
        simulation: Simulation,
        image: Image,
        cpu: int = ...,
        memory: int = ...,
        storage: int = ...,
        pos_x: int = ...,
        pos_y: int = ...,
        labels: NodeLabels = ...,
        placement_group: str = ...,
        advanced: NodeAdvanced = ...,
        cdrom: NodeCDROMWrite | None = ...,
        storage_pci: dict[str, StoragePCIField] | None = ...,
        management_interfaces: dict[str, NodeManagementInterfaceInfo] = ...,
        emulation_type: str = ...,
        model: str = ...,
        number_of_ports: int = ...,
        port_type: str = ...,
        simulator_image: Image | PrimaryKey = ...,
        simulator_config: dict[str, Any] = ...,
        default_split: str = ...,
        platform_information_version: str = ...,
        os_template_version: str = ...,
    ) -> Node:
        """Create a new node.

        Note:
            Nodes with the same non-empty placement group in one simulation
            must fit together on one worker and use the same CPU architecture.
            Group names are independent of visual `labels.group` values.
            Requires an API deployment that supports placement groups.

        Args:
            name: Name of the node
            simulation: Simulation of the node
            image: Image of the node
            cpu: (optional) CPU of the node
            memory: (optional) Memory of the node
            storage: (optional) Storage of the node
            pos_x: (optional) X position of the node
            pos_y: (optional) Y position of the node
            labels: (optional) Labels of the node
            placement_group: Optional case-sensitive co-location group, at most
                64 characters. Omit or pass `''` for an ungrouped node. The API
                trims surrounding whitespace. `None` is not supported.
            advanced: (optional) Advanced attributes of the node
            cdrom: (optional) CD-ROM assignment; `{'image': <Image or id>}` to
                attach, or `None` to leave empty
            storage_pci: (optional) Storage PCI of the node
            management_interfaces: (optional) Per-interface management addresses
            emulation_type: (optional) Emulation type to create the node as;
                omit for a plain node
            model: (optional) Hardware model to emulate; required whenever
                `emulation_type` is set
            number_of_ports: (optional) Ports to emulate, from the model's
                own options
            port_type: (optional) Port type to emulate; defaults from the model
            simulator_image: (optional) Pin a simulator build instead of
                letting resolution pick the newest matching one
            simulator_config: (optional) Simulator-engine knobs; only keys the
                manifest declares are accepted
            default_split: (optional) Port split to build the node's interfaces
                at, from the platform's own `split_options`
            platform_information_version: (optional) Pin the Platform
                Information version, instead of the default the OS image's
                manifest points at
            os_template_version: (optional) Pin the OS Template version

        Returns:
            The created node instance

        Example
        -------
            >>> node = api.nodes.create(simulation=sim, image=image, name='my-node')

            >>> node = api.nodes.create(
            ...     simulation=sim,
            ...     image=image,
            ...     name='compute-1',
            ...     placement_group='rack-a',
            ... )

            >>> # attach a CD-ROM image at creation
            >>> node = api.nodes.create(
            ...     simulation=sim,
            ...     image=image,
            ...     name='my-node',
            ...     cdrom={'image': 'image-id'},
            ... )

            >>> # create an emulated switch on a specific platform
            >>> switch = api.nodes.create(
            ...     simulation=sim,
            ...     image=image,
            ...     name='switch01',
            ...     emulation_type='SWITCH_ETHERNET',
            ...     model='sn5600',
            ...     number_of_ports=64,
            ... )
            >>> switch.default_split  # the split its interfaces were built at
            '1x'

            >>> # pin the platform rows instead of taking the image's defaults
            >>> switch = api.nodes.create(
            ...     simulation=sim,
            ...     image=image,
            ...     name='switch02',
            ...     emulation_type='SWITCH_ETHERNET',
            ...     model='sn5600',
            ...     platform_information_version='1.2.0',
            ...     os_template_version='3.4.0',
            ... )
        """

    def list(
        self,
        *,
        limit: int = ...,
        offset: int = ...,
        ordering: str = ...,
        search: str = ...,
        **kwargs: Any,
    ) -> Iterator[Node]:
        """List all nodes.

        Args:
            limit: (optional) Limit the number of nodes returned
            offset: (optional) Offset the number of nodes returned
            ordering: (optional) Order the nodes by a field
            search: (optional) Search for nodes by a keyword

        Returns:
            Iterator of Node instances

        Example:
            >>> # List all nodes
            >>> for node in api.nodes.list():
            ...     print(node.name)

            >>> # List all nodes ordered by name
            >>> for node in api.nodes.list(ordering='name'):
            ...     print(node.name)

            >>> # search for nodes by name
            >>> for node in api.nodes.list(search='my-node'):
            ...     print(node.name)

            >>> # List all nodes ordered by name descending
            >>> for node in api.nodes.list(ordering='-name'):
            ...     print(node.name)
        """

    def get(self, pk: PrimaryKey) -> Node:
        """Get a specific node by ID.

        Args:
            pk: The node ID (string or UUID)

        Returns:
            The Node instance

        Example:
            >>> node = api.nodes.get('node-id')
        """
        ...

    def delete(self, pk: PrimaryKey) -> None:
        """Delete a specific node by ID.

        Args:
            pk: The node ID (string or UUID)

        Example:
            >>> api.nodes.delete('node-id')
        """

    def update(
        self,
        *,
        node: Node | PrimaryKey,
        name: str = ...,
        image: Image = ...,
        cpu: int = ...,
        memory: int = ...,
        storage: int = ...,
        pos_x: int = ...,
        pos_y: int = ...,
        labels: NodeLabels = ...,
        placement_group: str = ...,
        advanced: NodeAdvanced = ...,
        cdrom: NodeCDROMWrite | None = ...,
        storage_pci: dict[str, StoragePCIField] | None = ...,
        management_interfaces: dict[str, NodeManagementInterfaceInfo] = ...,
        simulator_config: dict[str, Any] = ...,
    ) -> Node:
        """Update a specific node by ID.

        Note:
            Placement-group edits require an INACTIVE simulation with no
            non-deleted checkpoints. Set membership on the parent of generated
            children; the API propagates it to the direct children.

        Args:
            node: The node to update (Node object or ID)
            name: Name of the node
            image: Image of the node (image object or ID)
            cpu: CPU of the node
            memory: Memory of the node
            storage: Storage of the node
            pos_x: X position of the node
            pos_y: Y position of the node
            labels: Labels of the node
            placement_group: Case-sensitive co-location group, at most 64
                characters. Omit to leave unchanged; pass `''` to clear.
                The API trims surrounding whitespace. `None` is not supported.
            advanced: Advanced attributes of the node
            cdrom: CD-ROM assignment; `{'image': <Image or id>}` to attach or
                replace, or `None` to eject
            storage_pci: Storage PCI of the node
            management_interfaces: Per-interface management addresses
            simulator_config: Simulator-engine configuration; the payload
                replaces the stored config wholesale

        Example:
            # using node object
            >>> node = api.nodes.update(node=node, name='my-node')

            # using node ID
            >>> node = api.nodes.update(node='node-id', name='my-node')

            # attach or replace the CD-ROM image
            >>> node = api.nodes.update(node='node-id', cdrom={'image': 'image-id'})

            # eject the CD-ROM
            >>> node = api.nodes.update(node='node-id', cdrom=None)
        """
        ...

    def patch(
        self,
        pk: PrimaryKey,
        *,
        name: str = ...,
        image: Image = ...,
        cpu: int = ...,
        memory: int = ...,
        storage: int = ...,
        pos_x: int = ...,
        pos_y: int = ...,
        labels: NodeLabels = ...,
        placement_group: str = ...,
        metadata: str | None = ...,
        advanced: NodeAdvanced = ...,
        cdrom: NodeCDROMWrite | None = ...,
        storage_pci: dict[str, StoragePCIField] | None = ...,
        management_interfaces: dict[str, NodeManagementInterfaceInfo] = ...,
        simulator_config: dict[str, Any] = ...,
    ) -> Node:
        """Patch a specific node by ID.

        Note:
            Placement-group edits require an INACTIVE simulation with no
            non-deleted checkpoints. Set membership on the parent of generated
            children; the API propagates it to the direct children.

        Args:
            pk: The node ID (string or UUID)
            name: Name of the node
            image: Image of the node
            cpu: CPU of the node
            memory: Memory of the node
            storage: Storage of the node
            pos_x: X position of the node
            pos_y: Y position of the node
            labels: Labels of the node
            placement_group: Case-sensitive co-location group, at most 64
                characters. Omit to leave unchanged; pass `''` to clear.
                The API trims surrounding whitespace. `None` is not supported.
            advanced: Advanced attributes of the node
            cdrom: CD-ROM assignment; `{'image': <Image or id>}` to attach or
                replace, or `None` to eject
            storage_pci: Storage PCI of the node
            metadata: Custom metadata for the node (JSON string)
            management_interfaces: Per-interface management addresses
            simulator_config: Simulator-engine configuration; the payload
                replaces the stored config wholesale

        Returns:
            The patched Node object

        Example:
            >>> node = api.nodes.patch('node-id', name='my-node')

            # attach or replace the CD-ROM image
            >>> node = api.nodes.patch('node-id', cdrom={'image': 'image-id'})

            # eject the CD-ROM
            >>> node = api.nodes.patch('node-id', cdrom=None)
        """
        ...

    def create_from_system_node(
        self,
        system_node: System | PrimaryKey,
        name: str,
        simulation: Simulation | PrimaryKey,
        image: Image | PrimaryKey = ...,
        cpu: int = ...,
        memory: int = ...,
        storage: int = ...,
        pos_x: int = ...,
        pos_y: int = ...,
        labels: NodeLabels = ...,
        metadata: str | None = ...,
        advanced: NodeAdvanced = ...,
        cdrom: NodeCDROMWrite | None = ...,
        storage_pci: dict[str, StoragePCIField] | None = ...,
        management_interfaces: dict[str, NodeManagementInterfaceInfo] = ...,
        placement_group: str = ...,
        **kwargs: Any,
    ) -> Node:
        # fmt: off
        """Create a node from a system node template.

        Args:
            system_node: System node template ID to create from
            name: Name of the new node
            simulation: Simulation object or ID where the node will be created
            image: Optional image to use (overrides template)
            cpu: Optional CPU count (overrides template)
            memory: Optional memory in MB (overrides template)
            storage: Optional storage in GB (overrides template)
            pos_x: Optional X position on canvas
            pos_y: Optional Y position on canvas
            labels: Optional node labels
            metadata: Optional custom metadata for the node (JSON string)
            advanced: Optional advanced configuration
            cdrom: Optional CD-ROM assignment; `{'image': <Image or id>}` to
                attach, or `None` to leave empty
            storage_pci: Optional storage PCI configuration
            management_interfaces: Optional per-interface management addresses
            placement_group: Optional case-sensitive co-location group, at most
                64 characters. Omit or pass `''` for an ungrouped node. The API
                trims surrounding whitespace. `None` is not supported.
            **kwargs: Additional parameters

        Returns:
            The created Node object
        Example:
            # using system node template object
            >>> system_node = api.systems.get('system-node-template-id')
            >>> node = api.nodes.create_from_system_node(
            ...     system_node=system_node,
            ...     name='my-node',
            ...     simulation='simulation-id'
            ... )
            # using system node template ID
            >>> node = api.nodes.create_from_system_node(
            ...     system_node='system-node-template-id',
            ...     name='my-node',
            ...     simulation='simulation-id',
            ...     placement_group='rack-a',
            ... )
        """
        ...
        # fmt: on
    def list_system_nodes(self, **kwargs: Any) -> list[System]:  # type: ignore[valid-type]
        """List all available system nodes.

        Args:
            limit: (optional) Limit the number of system nodes returned
            offset: (optional) Offset the number of system nodes returned
            ordering: (optional) Order the system nodes by a field
            search: (optional) Search for system nodes by a keyword
            simulation: (optional) Filter system nodes by simulation

        Returns:
            List of System objects that can be used to create nodes.

        Example:
            >>> system_nodes = api.nodes.list_system_nodes()
            >>> for system_node in system_nodes:
            ...     print(system_node.name)
        """
        ...

    def reset(self, *, node: Node | PrimaryKey) -> None:
        """Reset a node.

        Resetting the node emulates the hardware reset button on physical machines
        where the machine is immediately restarted without a clean shutdown of the
        operating system. For nodes that are not currently running, this means simply
        booting them back up.

        Args:
            node: The node object or node ID to reset

        Example:
            >>> # Reset using node object
            >>> api.nodes.reset(node=node)

            >>> # Reset using node ID
            >>> api.nodes.reset(node='node-uuid-123')
        """
        ...

    def rebuild(self, *, node: Node | PrimaryKey) -> None:
        """Rebuild a node.

        Rebuilding a node means returning the node to the state of its simulation's
        current checkpoint.
        When rebuilding from the initial state, all repeatable instructions
        for the node will be applied. All existing instructions created for the node
        which have not yet been completed will be failed. All existing instructions
        created for the node which have not yet been delivered will be cancelled.

        Args:
            node: The node object or node ID to rebuild

        Example:
            >>> # Rebuild using node object
            >>> api.nodes.rebuild(node=node)

            >>> # Rebuild using node ID
            >>> api.nodes.rebuild(node='node-uuid-123')
        """
        ...

    def remove_snapshots(
        self,
        *,
        node: Node | PrimaryKey,
        checkpoint: Checkpoint | PrimaryKey | None = None,
        all_checkpoints: bool = False,
    ) -> None:
        """Remove a node's saved state from one checkpoint or all of them.

        While a checkpoint holds a node, some of the node's settings, such as its
        image, storage size and management MACs, are locked. Removing the node's
        snapshot unlocks them once no checkpoint holds the node. The next start from
        the checkpoint boots the node fresh while every other node is restored.

        The simulation must be ``INACTIVE`` and a given checkpoint must be
        ``COMPLETE`` and hold the node. A checkpoint left holding no nodes is
        deleted. With ``all_checkpoints`` the removal is all-or-nothing: if any
        checkpoint refuses, none are changed.

        Args:
            node: The node object or node ID
            checkpoint: The checkpoint object or ID to remove the node from
            all_checkpoints: Remove the node from every checkpoint instead

        Raises:
            ValueError: Unless exactly one of ``checkpoint`` or
                ``all_checkpoints=True`` is given
            AirUnexpectedResponse: If the API refuses the removal

        Example:
            >>> # Remove the node from a single checkpoint
            >>> api.nodes.remove_snapshots(node=node, checkpoint=checkpoint)

            >>> # Remove the node from every checkpoint, using the node ID
            >>> api.nodes.remove_snapshots(node='node-uuid-123', all_checkpoints=True)
        """
        ...

    def breakout_options(
        self,
        *,
        node: Node | PrimaryKey,
        interfaces: str | List[Interface | PrimaryKey] = ...,
        include_single_option_ports: bool = ...,
    ) -> dict[str, NodeBreakoutOption]:
        """Get how a node's physical ports are split, and how else they may be.

        Only nodes managed by a platform have breakout options. By default only
        ports whose split can be changed are returned.

        Args:
            node: The node object or node ID
            interfaces: Interface IDs, as a comma-separated string or a list
                of Interface objects or IDs. Only the ports carrying at least
                one of these interfaces are returned, each with all of its
                interfaces. Every ID must be one of the node's own ports.
            include_single_option_ports: Also return ports with a single
                entry in `split_options`, whose split cannot be changed.
                Defaults to `False`. Applied together with `interfaces`.

        Returns:
            A mapping keyed by each port's display name (a label, not an
            identifier) to its current split, supported splits and interfaces

        Example:
            >>> options = api.nodes.breakout_options(node=node)
            >>> for port, option in options.items():
            ...     print(port, option['split'], option['split_options'])
        """
        ...
