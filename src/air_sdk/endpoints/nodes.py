# SPDX-FileCopyrightText: Copyright (c) 2022-2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: MIT

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from http import HTTPStatus
from typing import TYPE_CHECKING, Any, Iterator, cast

from air_sdk.air_model import AirModel, BaseEndpointAPI, PrimaryKey
from air_sdk.bc import (
    BaseCompatMixin,
    NodeCompatMixin,
    NodeEndpointAPICompatMixin,
)
from air_sdk.endpoints import mixins
from air_sdk.endpoints.history import HistoryModelMixin
from air_sdk.endpoints.images import Image
from air_sdk.endpoints.simulations import Simulation
from air_sdk.endpoints.systems import System
from air_sdk.types import NodeBreakoutOption, NodeManagementInterfaceInfo
from air_sdk.utils import join_urls, raise_if_invalid_response, validate_payload_types

if TYPE_CHECKING:
    from air_sdk.endpoints.checkpoints import Checkpoint
    from air_sdk.endpoints.devices import Device, DeviceEndpointAPI
    from air_sdk.endpoints.interfaces import Interface, InterfaceEndpointAPI
    from air_sdk.endpoints.links import LinkEndpointAPI
    from air_sdk.endpoints.node_instructions import NodeInstructionEndpointAPI
    from air_sdk.endpoints.services import Service, ServiceEndpointAPI


@dataclass(eq=False)
class Node(HistoryModelMixin, BaseCompatMixin, NodeCompatMixin, AirModel):
    id: str
    created: datetime = field(repr=False)
    modified: datetime = field(repr=False)
    name: str
    simulation: Simulation = field(metadata=AirModel.FIELD_FOREIGN_KEY, repr=False)
    image: Image = field(metadata=AirModel.FIELD_FOREIGN_KEY, repr=False)
    category: str = field(repr=False)
    state: str
    status_from_worker: str = field(repr=False)
    split_options: list[int] | None = field(repr=False)
    cpu: int = field(repr=False)
    memory: int = field(repr=False)
    storage: int = field(repr=False)
    pos_x: int = field(repr=False)
    pos_y: int = field(repr=False)
    cdrom: dict[str, Any] | None = field(repr=False)
    storage_pci: dict[str, Any] | None = field(repr=False)
    labels: dict[str, Any] | None = field(repr=False)
    metadata: str | None = field(repr=False)
    advanced: dict[str, Any] = field(repr=False)
    console_password: str = field(repr=False)
    management_interfaces: dict[str, NodeManagementInterfaceInfo] | None = field(
        default=None, repr=False
    )
    emulation_type: str | None = field(default=None, repr=False)
    model: str | None = field(default=None, repr=False)
    number_of_ports: int | None = field(default=None, repr=False)
    port_type: str | None = field(default=None, repr=False)
    default_split: str | None = field(default=None, repr=False)
    simulator_config: dict[str, Any] | None = field(default=None, repr=False)
    placement_group: str = field(default='', repr=False)

    @classmethod
    def get_model_api(cls) -> type[NodeEndpointAPI]:
        """Returns the respective `AirModelAPI` type for this model."""
        return NodeEndpointAPI

    @property
    def model_api(self) -> NodeEndpointAPI:
        """The current model API instance."""
        return self.get_model_api()(self.__api__)

    def delete_all_node_instructions(self) -> None:
        """Delete all node instructions for this node."""
        for instruction in self.instructions.list():
            instruction.delete()

    def reset(self, **kwargs: Any) -> None:
        self.model_api.reset(node=self, **kwargs)

    def rebuild(self, **kwargs: Any) -> None:
        self.model_api.rebuild(node=self, **kwargs)

    def remove_snapshots(self, **kwargs: Any) -> None:
        self.model_api.remove_snapshots(node=self, **kwargs)

    def breakout_options(self, **kwargs: Any) -> dict[str, NodeBreakoutOption]:
        return self.model_api.breakout_options(node=self, **kwargs)

    def bulk_breakout(self, **kwargs: Any) -> list[Interface]:
        return self.interfaces.bulk_breakout(node=self, **kwargs)

    @property
    def instructions(self) -> NodeInstructionEndpointAPI:
        from air_sdk.endpoints.node_instructions import NodeInstructionEndpointAPI

        return NodeInstructionEndpointAPI(
            self.__api__, default_filters={'node': str(self.__pk__)}
        )

    @property
    def services(self) -> ServiceEndpointAPI:
        from air_sdk.endpoints.services import ServiceEndpointAPI

        return ServiceEndpointAPI(
            self.__api__, default_filters={'node': str(self.__pk__)}
        )

    @validate_payload_types
    def create_service(self, *, interface_name: str, **kwargs: Any) -> Service:
        # Resolve interface name to interface ID
        interface_obj = next(
            self.__api__.interfaces.list(node=self.id, name=interface_name), None
        )
        if not interface_obj:
            raise ValueError(
                f'Interface "{interface_name}" not found on node "{self.name}"'
            )
        interface_id = str(interface_obj.id)

        return self.services.create(interface=interface_id, **kwargs)

    @property
    def interfaces(self) -> InterfaceEndpointAPI:
        from air_sdk.endpoints.interfaces import InterfaceEndpointAPI

        return InterfaceEndpointAPI(
            self.__api__, default_filters={'node': str(self.__pk__)}
        )

    @property
    def links(self) -> LinkEndpointAPI:
        from air_sdk.endpoints.links import LinkEndpointAPI

        return LinkEndpointAPI(self.__api__, default_filters={'node': str(self.__pk__)})

    @property
    def devices(self) -> DeviceEndpointAPI:
        from air_sdk.endpoints.devices import DeviceEndpointAPI

        return DeviceEndpointAPI(
            self.__api__, default_filters={'parent': str(self.__pk__)}
        )

    @validate_payload_types
    def add_device(self, **kwargs: Any) -> Device:
        """Plug a device into this node."""
        return self.devices.create(parent=self, **kwargs)

    def list_devices(self, **kwargs: Any) -> Iterator[Device]:
        """This node's children -- DPUs and NICs alike, in one call."""
        return self.devices.list(**kwargs)


class NodeEndpointAPI(
    NodeEndpointAPICompatMixin,
    mixins.ListApiMixin[Node],
    mixins.CreateApiMixin[Node],
    mixins.GetApiMixin[Node],
    mixins.PatchApiMixin[Node],
    mixins.DeleteApiMixin,
    BaseEndpointAPI[Node],
):
    API_PATH = 'simulations/nodes/'
    sim_path = 'simulations/'
    from_system_node_path = 'from-system-node/'
    REMOVE_SNAPSHOTS_PATH = 'remove-snapshots'
    BREAKOUT_OPTIONS_PATH = 'breakout-options'
    model = Node

    @validate_payload_types
    def update(self, *, node: Node | PrimaryKey, **kwargs: Any) -> Node:
        node_id = node.id if isinstance(node, Node) else node
        return self.patch(node_id, **kwargs)

    @validate_payload_types
    def create_from_system_node(self, **kwargs: Any) -> Node:
        url = join_urls(self.url, self.from_system_node_path)
        response = self.__api__.client.post(url, data=mixins.serialize_payload(kwargs))
        raise_if_invalid_response(response, status_code=HTTPStatus.CREATED)
        return self.load_model(response.json())

    @validate_payload_types
    def breakout_options(
        self, *, node: Node | PrimaryKey, **kwargs: Any
    ) -> dict[str, NodeBreakoutOption]:
        url = mixins.build_resource_url(self.url, node, self.BREAKOUT_OPTIONS_PATH)
        params = json.loads(mixins.serialize_payload(kwargs))
        if isinstance(params.get('interfaces'), list):
            params['interfaces'] = ','.join(params['interfaces'])
        response = self.__api__.client.get(url, params=params)
        raise_if_invalid_response(response)
        return cast(dict[str, NodeBreakoutOption], response.json())

    def list_system_nodes(self, **kwargs: Any) -> Iterator[System]:
        return self.__api__.systems.list(**kwargs)

    def reset(self, *, node: Node | PrimaryKey, **kwargs: Any) -> None:
        if isinstance(node, Node):
            resolved_node = node
        else:
            resolved_node = self.get(node)
        resolved_node.simulation.node_bulk_reset(
            nodes=[kwargs | {'id': resolved_node.id}]
        )

    def rebuild(self, *, node: Node | PrimaryKey, **kwargs: Any) -> None:
        if isinstance(node, Node):
            resolved_node = node
        else:
            resolved_node = self.get(node)
        resolved_node.simulation.node_bulk_rebuild(
            nodes=[kwargs | {'id': resolved_node.id}]
        )

    @validate_payload_types
    def remove_snapshots(
        self,
        *,
        node: Node | PrimaryKey,
        checkpoint: Checkpoint | PrimaryKey | None = None,
        all_checkpoints: bool = False,
    ) -> None:
        if (checkpoint is None) == (all_checkpoints is not True):
            raise ValueError(
                'Specify exactly one of `checkpoint` or `all_checkpoints=True`.'
            )
        body: dict[str, Any] = (
            {'all_checkpoints': True} if all_checkpoints else {'checkpoint': checkpoint}
        )
        url = mixins.build_resource_url(self.url, node, self.REMOVE_SNAPSHOTS_PATH)
        response = self.__api__.client.patch(url, data=mixins.serialize_payload(body))
        raise_if_invalid_response(
            response, status_code=HTTPStatus.NO_CONTENT, data_type=None
        )
