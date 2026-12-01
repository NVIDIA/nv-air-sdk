# SPDX-FileCopyrightText: Copyright (c) 2025-2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: MIT

"""
API endpoint modules.

Each module contains a resource model (e.g. `Simulation`, `Node`) and
its corresponding endpoint API class (e.g. `SimulationEndpointAPI`).
Access these through :class:`~air_sdk.AirApi` properties rather than
importing directly.
"""

__all__ = [
    'Checkpoint',
    'CheckpointEndpointAPI',
    'Device',
    'DeviceEndpointAPI',
    'DeviceInstruction',
    'DeviceInstructionEndpointAPI',
    'CloudInit',
    'CloudInitEndpointAPI',
    'Fleet',
    'FleetEndpointAPI',
    'History',
    'HistoryEndpointAPI',
    'Image',
    'ImageEndpointAPI',
    'ImagePublishAccessRecord',
    'ImagePublishAccessRecordEndpointAPI',
    'ImageShareEndpointAPI',
    'Node',
    'NodeEndpointAPI',
    'NodeInstructionEndpointAPI',
    'NodeInstructionsEndpointApi',  # BC alias for v2
    'ServiceEndpointAPI',
    'ServiceAPI',  # BC alias for v1
    'ServiceEndpointApi',  # BC alias for v2
    'Simulation',
    'SimulationEndpointAPI',
    'InterfaceEndpointAPI',
    'Link',
    'LinkEndpointAPI',
    'PluginImageManifestEndpointAPI',
    'ManifestEndpointAPI',  # BC alias for PluginImageManifestEndpointAPI
    'SimulationApi',  # BC alias for v1
    'SimulationEndpointApi',  # BC alias for v2
    'SimulationNodeApi',  # BC alias for v1
    'SystemEndpointAPI',
    'ImageApi',  # BC alias for v1
    'ImageEndpointApi',  # BC alias for v2
    'MarketplaceDemoEndpointAPI',
    'MarketplaceDemoApi',  # BC alias for v1
    'MarketplaceDemoEndpointApi',  # BC alias for v2
    'MarketplaceDemoAccessRequest',
    'MarketplaceDemoAccessRequestEndpointAPI',
    'MarketplaceDemoPublishAccessRecord',
    'MarketplaceDemoPublishAccessRecordEndpointAPI',
    'MarketplaceDemoTagEndpointAPI',
    'InterfaceApi',  # BC alias for v1
    'InterfaceEndpointApi',  # BC alias for v2
    'LinkApi',  # BC alias for v1
    'LinkEndpointApi',  # BC alias for v2
    'SimulationInterfaceApi',  # BC alias for v1
    'SSHKeyEndpointAPI',
    'Training',
    'TrainingEndpointAPI',
    'TrainingNGCData',
    'UserConfig',
    'UserConfigEndpointAPI',
    'UserConfigAPI',  # BC alias for v1
    'UserConfigEndpointApi',  # BC alias for v2
    'Worker',
    'WorkerClientCertificate',
    'WorkerEndpointAPI',
    'WorkerClientCertificateEndpointAPI',
    'Fleet',
    'History',
    'Image',
    'ImageShare',
    'PluginImageManifest',
    'Manifest',  # BC alias for PluginImageManifest
    'Node',
    'NodeInstruction',
    'Service',
    'Simulation',
    'SSHKey',
    'System',
    'ZTPScript',
    'ZTPScriptEndpointAPI',
    'ZTPTemplate',
    'ZTPTemplateEndpointAPI',
    'Interface',
    'mixins',
    'MarketplaceDemo',
    'MarketplaceDemoTag',
    'Organization',
    'OrganizationEndpointAPI',
    'OSImageManifest',
    'OSImageManifestEndpointAPI',
    'OSTemplate',
    'OSTemplateEndpointAPI',
    'PlatformInformation',
    'PlatformInformationEndpointAPI',
    'ResourceBudget',
    'ResourceBudgetEndpointAPI',
]

from air_sdk.bc.cloud_init import CloudInit, CloudInitEndpointAPI
from air_sdk.endpoints import mixins
from air_sdk.endpoints.checkpoints import Checkpoint, CheckpointEndpointAPI
from air_sdk.endpoints.device_instructions import (
    DeviceInstruction,
    DeviceInstructionEndpointAPI,
)
from air_sdk.endpoints.devices import Device, DeviceEndpointAPI
from air_sdk.endpoints.fleets import Fleet, FleetEndpointAPI
from air_sdk.endpoints.history import History, HistoryEndpointAPI
from air_sdk.endpoints.image_publish_access_records import (
    ImagePublishAccessRecord,
    ImagePublishAccessRecordEndpointAPI,
)
from air_sdk.endpoints.images import (
    Image,
    ImageEndpointAPI,
    ImageShare,
    ImageShareEndpointAPI,
)
from air_sdk.endpoints.interfaces import Interface, InterfaceEndpointAPI
from air_sdk.endpoints.links import Link, LinkEndpointAPI
from air_sdk.endpoints.marketplace_demo_access_requests import (
    MarketplaceDemoAccessRequest,
    MarketplaceDemoAccessRequestEndpointAPI,
)
from air_sdk.endpoints.marketplace_demo_publish_access_records import (
    MarketplaceDemoPublishAccessRecord,
    MarketplaceDemoPublishAccessRecordEndpointAPI,
)
from air_sdk.endpoints.marketplace_demo_tags import (
    MarketplaceDemoTag,
    MarketplaceDemoTagEndpointAPI,
)
from air_sdk.endpoints.marketplace_demos import (
    MarketplaceDemo,
    MarketplaceDemoEndpointAPI,
)
from air_sdk.endpoints.node_instructions import (
    NodeInstruction,
    NodeInstructionEndpointAPI,
)
from air_sdk.endpoints.nodes import Node, NodeEndpointAPI
from air_sdk.endpoints.organizations import (
    Organization,
    OrganizationEndpointAPI,
)
from air_sdk.endpoints.os_image_manifests import (
    OSImageManifest,
    OSImageManifestEndpointAPI,
)
from air_sdk.endpoints.os_templates import OSTemplate, OSTemplateEndpointAPI
from air_sdk.endpoints.platform_information import (
    PlatformInformation,
    PlatformInformationEndpointAPI,
)
from air_sdk.endpoints.plugin_image_manifests import (
    PluginImageManifest,
    PluginImageManifestEndpointAPI,
)
from air_sdk.endpoints.services import Service, ServiceEndpointAPI
from air_sdk.endpoints.simulations import Simulation, SimulationEndpointAPI
from air_sdk.endpoints.ssh_keys import SSHKey, SSHKeyEndpointAPI
from air_sdk.endpoints.systems import System, SystemEndpointAPI
from air_sdk.endpoints.trainings import Training, TrainingEndpointAPI, TrainingNGCData
from air_sdk.endpoints.user_configs import UserConfig, UserConfigEndpointAPI
from air_sdk.endpoints.workers import (
    Worker,
    WorkerClientCertificate,
    WorkerClientCertificateEndpointAPI,
    WorkerEndpointAPI,
)
from air_sdk.endpoints.ztp_scripts import ZTPScript, ZTPScriptEndpointAPI
from air_sdk.endpoints.ztp_templates import ZTPTemplate, ZTPTemplateEndpointAPI

# Backward compatibility aliases
ServiceAPI = ServiceEndpointAPI  # v1
ServiceEndpointApi = ServiceEndpointAPI  # v2
SimulationApi = SimulationEndpointAPI  # v1
SimulationEndpointApi = SimulationEndpointAPI  # v2
SimulationNodeApi = NodeEndpointAPI  # v1
ImageApi = ImageEndpointAPI  # v1
ImageEndpointApi = ImageEndpointAPI  # v2
MarketplaceDemoApi = MarketplaceDemoEndpointAPI  # v1
MarketplaceDemoEndpointApi = MarketplaceDemoEndpointAPI  # v2
InterfaceApi = InterfaceEndpointAPI  # v1
InterfaceEndpointApi = InterfaceEndpointAPI  # v2
SimulationInterfaceApi = InterfaceEndpointAPI  # v1
LinkApi = LinkEndpointAPI  # v1
LinkEndpointApi = LinkEndpointAPI  # v2
NodeInstructionsEndpointApi = NodeInstructionEndpointAPI  # V2
UserConfigAPI = UserConfigEndpointAPI  # v1
UserConfigEndpointApi = UserConfigEndpointAPI  # v2
ResourceBudget = Organization  # alias
ResourceBudgetEndpointAPI = OrganizationEndpointAPI  # alias
Manifest = PluginImageManifest  # alias
ManifestEndpointAPI = PluginImageManifestEndpointAPI  # alias
