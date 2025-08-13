from database.neon_connector import NeonConnector
import os


def create_study_connector():
    """
    Factory function to create and return the study database connector.

    Currently returns NeonConnector instance.
    You can extend this to return different connectors if needed.
    """
    db_provider = os.environ.get("DB_PROVIDER", "Unknown")
    connector = NeonConnector()
    connector.provider_name = db_provider
    return connector
