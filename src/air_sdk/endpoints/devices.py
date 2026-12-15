# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES.
# All rights reserved.
# SPDX-License-Identifier: MIT

from __future__ import annotations

from dataclasses import Field, dataclass, field
from datetime import datetime
from http import HTTPStatus
from typing import TYPE_CHECKING, Any, ClassVar, Iterator, Optional

from air_sdk.air_model import AirModel, BaseEndpointAPI, DataDict, PrimaryKey
from air_sdk.endpoints import mixins
from air_sdk.endpoints.nodes import Node
from air_sdk.exceptions import AirModelAttributeError
from air_sdk.types import DevicePciConfig, DeviceVmConfig, DeviceVmConfigWrite
from air_sdk.utils import join_urls, raise_if_invalid_response, validate_payload_types

if TYPE_CHECKING:
    from air_sdk.endpoints.device_instructions import DeviceInstructionEndpointAPI
    from air_sdk.endpoints.simulations import Simulation

__all__ = [
    'Device',
    'DeviceEndpointAPI',
    'DevicePciConfig',
    'DeviceVmConfig',
    'DeviceVmConfigWrite',
]


@dataclass(eq=False)
class Device(AirModel):
    """A child entity plugged into an emulated node, or into a device that runs one.

    A device either boots an operating system of its own (e.g. a DPU) or is
    emulated hardware without one (e.g. a NIC). Its `parent` is the `Node` it
    plugs into, or the `Device` hosting it (a DPU for its BMC); `parent_type`
    says which.
    """

    id: str
    created: datetime = field(repr=False)
    modified: datetime = field(repr=False)
    name: str
    parent: Node | Device = field(metadata=AirModel.FIELD_FOREIGN_KEY, repr=False)
    has_os: bool = field(repr=False)
    emulation_type: Optional[str] = field(repr=False)
    hw_type: Optional[str] = field(repr=False)
    model: Optional[str] = field(repr=False)
    number_of_ports: Optional[int] = field(repr=False)
    port_type: Optional[str] = field(repr=False)
    default_split: Optional[str] = field(repr=False)
    pci_config: dict[str, Any] = field(repr=False)
    vm_config: dict[str, Any] = field(repr=False)
    simulator_config: dict[str, Any] = field(repr=False)
    # An API from before hosted devices sends no `parent_type`: its parents are nodes.
    parent_type: str = field(default='node', repr=False)

    @classmethod
    def get_model_api(cls) -> type[DeviceEndpointAPI]:
        """Returns the respective `AirModelAPI` type for this model."""
        return DeviceEndpointAPI

    @property
    def model_api(self) -> DeviceEndpointAPI:
        """The current model API instance."""
        return self.get_model_api()(self.__api__)

    @property
    def simulation(self) -> Simulation:
        """The simulation of the node this device descends from.

        A device carries no simulation of its own; the API derives it from
        the parent. A hosted device's parent is a device, so this follows
        the parents up to the first node and reads its simulation.
        """
        parent: Any = self.parent
        while isinstance(parent, Device):
            parent = parent.parent
        if not isinstance(parent, Node):
            # A `parent_type` this SDK does not know left the parent as its raw id.
            raise AirModelAttributeError(
                f'Cannot find the simulation of device {self.id}: a parent on the way '
                f'to its node is the raw value {parent!r}, not a loaded model. '
                'Consider updating your SDK.'
            )
        return parent.simulation

    @property
    def instructions(self) -> DeviceInstructionEndpointAPI:
        from air_sdk.endpoints.device_instructions import DeviceInstructionEndpointAPI

        return DeviceInstructionEndpointAPI(
            self.__api__, default_filters={'device': str(self.__pk__)}
        )

    @property
    def devices(self) -> DeviceEndpointAPI:
        if not self.has_os:
            raise AirModelAttributeError(
                f'{self.name} boots no operating system of its own, '
                'so it cannot host devices.'
            )
        return DeviceEndpointAPI(
            self.__api__, default_filters={'parent': str(self.__pk__)}
        )

    @validate_payload_types
    def add_device(self, **kwargs: Any) -> Device:
        """Plug a device into this device."""
        return self.devices.create(parent=self, **kwargs)

    def list_devices(self, **kwargs: Any) -> Iterator[Device]:
        """The devices hosted on this device."""
        return self.devices.list(**kwargs)

    def reset(self, **kwargs: Any) -> None:
        """Reset this device, via the bulk route the API exposes.

        A hosted device (a DPU's BMC) is reset with its parent; the API
        refuses it named alone, and that refusal is surfaced as is.
        """
        self.model_api.bulk_reset(simulation=self.simulation, devices=[self], **kwargs)


class DeviceEndpointAPI(
    mixins.ListApiMixin[Device],
    mixins.CreateApiMixin[Device],
    mixins.GetApiMixin[Device],
    mixins.PatchApiMixin[Device],
    mixins.DeleteApiMixin,
    BaseEndpointAPI[Device],
):
    """API client for device endpoints."""

    API_PATH = 'simulations/devices'
    BULK_RESET_PATH = 'bulk-reset'
    model = Device
    # The model `parent` is, by the `parent_type` the API sends alongside it.
    PARENT_MODELS: ClassVar[dict[str, type[AirModel]]] = {
        'node': Node,
        'device': Device,
    }

    def get_field_hint(self, field: Field[Any], data: DataDict) -> Any:
        """Parse `parent` as the model `parent_type` names.

        A payload without `parent_type` is from an API that predates hosted
        devices, where every parent is a node. An unknown `parent_type` falls
        back to the declared annotation, which keeps the raw id with a warning.
        """
        if field.name == 'parent':
            parent_model = self.PARENT_MODELS.get(data.get('parent_type') or 'node')
            if parent_model is not None:
                return parent_model
        return super().get_field_hint(field, data)

    @validate_payload_types
    def update(self, *, device: Device | PrimaryKey, **kwargs: Any) -> Device:
        device_id = device.id if isinstance(device, Device) else device
        result = self.patch(device_id, **kwargs)
        if isinstance(device, Device):
            device.__refresh__(refreshed_obj=result)
        return result

    def bulk_reset(
        self,
        *,
        simulation: Simulation | PrimaryKey,
        devices: list[Device | PrimaryKey],
        **kwargs: Any,
    ) -> None:
        """Reset several devices at once.

        Unlike the node bulk actions this route is not nested under the
        simulation, so the simulation is named in the payload instead.
        """
        url = join_urls(self.url, self.BULK_RESET_PATH)
        payload = {'simulation': simulation, 'devices': list(devices), **kwargs}
        response = self.__api__.client.patch(url, data=mixins.serialize_payload(payload))
        raise_if_invalid_response(
            response, status_code=HTTPStatus.NO_CONTENT, data_type=None
        )
