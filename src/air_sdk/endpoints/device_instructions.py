# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES.
# All rights reserved.
# SPDX-License-Identifier: MIT

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from air_sdk.air_model import AirModel, BaseEndpointAPI, PrimaryKey
from air_sdk.endpoints import mixins
from air_sdk.endpoints.devices import Device
from air_sdk.utils import validate_payload_types


@dataclass(eq=False)
class DeviceInstruction(AirModel):
    """An instruction addressed to a device rather than to the node it runs.

    Names the `device`, not that node: the node an OS-bearing device runs is
    deliberately not addressable, so this route withholds its id. Only a
    device which boots an operating system of its own can be instructed.
    """

    id: str = field(repr=False)
    name: str
    device: Device = field(metadata=AirModel.FIELD_FOREIGN_KEY, repr=False)
    data: dict[str, Any] = field(repr=False)
    created: datetime = field(repr=False)
    modified: datetime = field(repr=False)
    state: str
    run_again_on_rebuild: bool = field(repr=False)

    @classmethod
    def get_model_api(cls) -> type[DeviceInstructionEndpointAPI]:
        """Returns the respective `AirModelAPI` type for this model."""
        return DeviceInstructionEndpointAPI

    @property
    def model_api(self) -> DeviceInstructionEndpointAPI:
        """The current model API instance."""
        return self.get_model_api()(self.__api__)


class DeviceInstructionEndpointAPI(
    mixins.ListApiMixin[DeviceInstruction],
    mixins.CreateApiMixin[DeviceInstruction],
    mixins.GetApiMixin[DeviceInstruction],
    mixins.PatchApiMixin[DeviceInstruction],
    mixins.DeleteApiMixin,
    BaseEndpointAPI[DeviceInstruction],
):
    """API client for device instruction endpoints."""

    API_PATH = 'simulations/devices/instructions'
    model = DeviceInstruction

    @validate_payload_types
    def update(
        self, *, device_instruction: DeviceInstruction | PrimaryKey, **kwargs: Any
    ) -> DeviceInstruction:
        device_instruction_id = (
            device_instruction.id
            if isinstance(device_instruction, DeviceInstruction)
            else device_instruction
        )
        result = self.patch(device_instruction_id, **kwargs)
        if isinstance(device_instruction, DeviceInstruction):
            device_instruction.__refresh__(refreshed_obj=result)
        return result
