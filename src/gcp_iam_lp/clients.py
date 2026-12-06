"""Client factories. Google libraries are imported lazily."""

from typing import Any


def asset_client() -> Any:
    from google.cloud import asset_v1

    return asset_v1.AssetServiceClient()


def iam_client() -> Any:
    from google.cloud import iam_admin_v1

    return iam_admin_v1.IAMClient()


def recommender_client() -> Any:
    from google.cloud import recommender_v1

    return recommender_v1.RecommenderClient()
