from __future__ import annotations

from app.core.config import Settings
from app.providers.mock import MockProvider
from app.providers.skeleton import ProviderSkeleton


def build_provider(settings: Settings):
    if settings.provider_mode.lower() == "skeleton":
        return ProviderSkeleton(settings.provider_base_url, settings.provider_api_key)
    return MockProvider()
