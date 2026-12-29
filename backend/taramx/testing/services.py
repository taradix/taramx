"""Service fixtures."""

import pytest
from pytest_xdocker.network import get_open_subnet


@pytest.fixture(scope="session")
def compose_env(compose_project_name):
    """Environment variables for the services."""
    subnet = get_open_subnet(network=f"{compose_project_name}_default")
    return {
        "COMPOSE_PROJECT_NAME": compose_project_name,
        "SERVER_HOSTNAME": "test.local",
        "CERT_SELF_SIGNED": "1",
        "CERT_RELOAD_INTERVAL": "1",
        "RELAY_SOCKETMAP": "127.0.0.1:10028",
        "RELAY_HOST": "127.0.0.1",
        # Production's unbound config, forwarding to public resolvers, since
        # resolving from the root servers fails intermittently from CI.
        "UNBOUND_CONF": "unbound.test.conf",
        # A subnet of their own, so the tests don't clash with other stacks.
        "IPV4_NETWORK": str(subnet.network_address).rsplit(".", 1)[0],
    }


@pytest.fixture(scope="session")
def certbot_service(compose_server):
    """Certbot service fixture, with a self-signed dev cert."""
    server = compose_server("Ready")
    with server.run("certbot") as service:
        yield service


@pytest.fixture(scope="session")
def postfix_service(compose_server):
    """Postfix service fixture, with unbound as its resolver."""
    server = compose_server("starting the Postfix mail system")
    with server.run("postfix") as service:
        yield service
