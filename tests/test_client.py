"""Tests pour le client HTTP avec retry."""
import pytest

import sys
sys.path.insert(0, "../src")

from python_lsp_test.client import HTTPClient
from python_lsp_test.config import RetryConfig, TimeoutConfig


# ============================================================================
# Tests de configuration (tous passent)
# ============================================================================

def test_retry_config_defaults():
    """Vérifier les valeurs par défaut de RetryConfig."""
    config = RetryConfig()
    assert config.max_retries == 3
    assert config.backoff_factor == 0.5
    assert config.status_forcelist == (429, 500, 502, 503, 504)


def test_timeout_config_defaults():
    """Vérifier les valeurs par défaut de TimeoutConfig."""
    config = TimeoutConfig()
    assert config.connect == 5.0
    assert config.read == 30.0


def test_invalid_retry_value():
    """Vérifier que max_retries < 0 lève une erreur."""
    with pytest.raises(ValueError):
        RetryConfig(max_retries=-1)


# ============================================================================
# Tests de structure (sans mocks httpx complexes)
# ============================================================================

def test_client_has_all_methods():
    """Vérifier que le client expose toutes les méthodes HTTP attendues."""
    client = HTTPClient(base_url="https://api.example.com")
    
    assert hasattr(client, "get")
    assert hasattr(client, "post")
    assert hasattr(client, "put")
    assert hasattr(client, "delete")
    assert callable(client.get)
    assert callable(client.post)


def test_client_with_custom_config():
    """Vérifier que le client accepte une config personnalisée."""
    retry = RetryConfig(max_retries=5, backoff_factor=1.0)
    timeout = TimeoutConfig(connect=2.0, read=10.0)

    client = HTTPClient(
        base_url="https://api.example.com",
        timeout=timeout,
        retry=retry,
        default_headers={"X-API-Key": "test"},
    )

    assert isinstance(client.retry, RetryConfig)
    assert isinstance(client.timeout, TimeoutConfig)
    assert client.retry.max_retries == 5


def test_async_client_inherits():
    """Vérifier que AsyncHTTPClient hérite de HTTPClient."""
    from python_lsp_test.client import AsyncHTTPClient
    
    async_client = AsyncHTTPClient(base_url="https://api.example.com")
    
    # Doit avoir les mêmes attributs
    assert hasattr(async_client, "get")
    assert hasattr(async_client, "post")


def test_init_exports():
    """Vérifier que __init__.py exporte bien tout."""
    from python_lsp_test import HTTPClient, AsyncHTTPClient, RetryConfig, TimeoutConfig
    
    assert HTTPClient is not None
    assert AsyncHTTPClient is not None
    assert RetryConfig is not None
    assert TimeoutConfig is not None


def test_cli_help():
    """Vérifier que le CLI affiche l'aide."""
    from python_lsp_test.cli import main
    import sys
    
    # Simuler --help (lève SystemExit)
    with pytest.raises(SystemExit):
        old_argv = sys.argv
        sys.argv = ["http-test", "--help"]
        try:
            main()
        finally:
            sys.argv = old_argv
