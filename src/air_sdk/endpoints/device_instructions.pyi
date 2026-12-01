# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES.
# All rights reserved.
# SPDX-License-Identifier: MIT

"""
Stub file for device instructions endpoint type hints.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Iterator, Literal

from air_sdk.air_model import AirModel, BaseEndpointAPI, PrimaryKey
from air_sdk.endpoints.devices import Device
from air_sdk.endpoints.node_instructions import (
    FileData,
    FileDataResponse,
    InitData,
    InitDataResponse,
    ReachabilityCheck,
    ShellData,
    ShellDataResponse,
)

@dataclass(eq=False)
class DeviceInstruction(AirModel):
    """An instruction addressed to a device rather than the node it runs.

    Mirrors `NodeInstruction`, but names the `device`. The node an OS-bearing
    device runs is deliberately not addressable, so this route withholds its
    id and there is no `node` attribute here.

    Attributes:
        id: Unique identifier for the instruction
        name: Name of the instruction
        device: The device this instruction runs on
        data: Instruction payload, shaped by its executor
        created: Timestamp when the instruction was created
        modified: Timestamp when the instruction was last modified
        state: Current state of the instruction
        run_again_on_rebuild: Whether it runs again when the device is rebuilt
    """

    id: str
    name: str
    device: Device
    data: ShellDataResponse | FileDataResponse | InitDataResponse
    created: datetime
    modified: datetime
    state: str
    run_again_on_rebuild: bool

    @classmethod
    def get_model_api(cls) -> type[DeviceInstructionEndpointAPI]: ...
    @property
    def model_api(self) -> DeviceInstructionEndpointAPI: ...
    def update(self, *, name: str = ..., run_again_on_rebuild: bool = ...) -> None:
        """Update this instruction.

        Only `name` and `run_again_on_rebuild` are writable; everything else
        is read-only.

        Args:
            name: New name for the instruction
            run_again_on_rebuild: Whether to run it again on rebuild

        Example:
            >>> instruction.update(run_again_on_rebuild=True)
        """
        ...

    def delete(self) -> None:
        """Delete this instruction.

        Example:
            >>> instruction.delete()
        """
        ...

class DeviceInstructionEndpointAPI(BaseEndpointAPI[DeviceInstruction]):
    """API client for device instruction endpoints."""

    API_PATH: str
    model: type[DeviceInstruction]

    def create(
        self,
        *,
        device: Device | PrimaryKey,
        executor: Literal['shell', 'init', 'file'],
        data: ShellData | FileData | InitData,
        name: str | None = ...,
        run_again_on_rebuild: bool | None = ...,
        wait_for_network: bool = ...,
        reachability_check: ReachabilityCheck | None = ...,
    ) -> DeviceInstruction:
        """Instruct a device.

        Names the `device`, never the node behind it -- passing a `node` here
        is refused with a pointer at `api.node_instructions`. Only a device
        which boots an operating system of its own can be instructed; a NIC
        has nothing to run the instruction on.

        Args:
            device: The device to instruct (Device object or ID)
            executor: Type of executor ('shell', 'init', 'file')
            data: Instruction payload, shaped by the executor:

                ShellData - for 'shell': `commands`, a list of shell commands

                FileData - for 'file': `files`, a list of dicts with `path`
                    and `content`; optionally `post_commands`

                InitData - for 'init': `hostname` to set on the device

            name: (optional) Name for the instruction
            run_again_on_rebuild: (optional) Run it again when the device is
                rebuilt
            wait_for_network: (optional) Whether to wait until the device is
                reachable over the network before running the instruction
            reachability_check: (optional) How to check that the device is
                reachable when waiting for the network: `reachability_ip`,
                `timeout` in seconds, and `vrf`

        Returns:
            The created DeviceInstruction instance

        Example:
            >>> instruction = api.device_instructions.create(
            ...     device=dpu,
            ...     executor='shell',
            ...     data={'commands': ['ip link set p0 up']},
            ... )
        """

    def list(
        self,
        *,
        device: Device | PrimaryKey = ...,
        limit: int = ...,
        offset: int = ...,
        ordering: str = ...,
        **params: Any,
    ) -> Iterator[DeviceInstruction]:
        """List device instructions, optionally filtered.

        Args:
            device: Filter to one device's instructions
            limit: Number of results to return per page
            offset: The initial index from which to return the results
            ordering: Order by a field; prefix with `-` for descending
            **params: Additional query parameters

        Returns:
            Iterator of DeviceInstruction instances

        Example:
            >>> for instruction in api.device_instructions.list(device=dpu):
            ...     print(instruction.name, instruction.state)
        """
        ...

    def get(self, pk: PrimaryKey) -> DeviceInstruction:
        """Get a specific device instruction by ID.

        Args:
            pk: The instruction ID (string or UUID)

        Returns:
            The DeviceInstruction instance

        Example:
            >>> instruction = api.device_instructions.get('instruction-id')
        """
        ...

    def update(
        self,
        *,
        device_instruction: DeviceInstruction | PrimaryKey,
        name: str = ...,
        run_again_on_rebuild: bool = ...,
    ) -> DeviceInstruction:
        """Update a device instruction.

        Args:
            device_instruction: The instruction to update (DeviceInstruction
                object or ID)
            name: New name for the instruction
            run_again_on_rebuild: Whether to run it again on rebuild

        Returns:
            The updated DeviceInstruction instance

        Example:
            >>> api.device_instructions.update(
            ...     device_instruction=instruction,
            ...     run_again_on_rebuild=True,
            ... )
        """
        ...

    def patch(
        self,
        pk: PrimaryKey,
        *,
        name: str = ...,
        run_again_on_rebuild: bool = ...,
    ) -> DeviceInstruction:
        """Update a device instruction's properties.

        Args:
            pk: The instruction ID (string or UUID)
            name: New name for the instruction
            run_again_on_rebuild: Whether to run it again on rebuild

        Returns:
            The updated DeviceInstruction instance

        Example:
            >>> api.device_instructions.patch('instruction-id', name='bring-up')
        """
        ...

    def delete(self, pk: PrimaryKey) -> None:
        """Delete a device instruction by ID.

        Args:
            pk: The instruction ID (string or UUID)

        Example:
            >>> api.device_instructions.delete('instruction-id')
        """
        ...
