"""Service fixtures."""

import os
from functools import partial

import pytest
from pytest_xdocker.compose import ComposeServer, PullPolicy
from pytest_xdocker.network import get_open_subnet


@pytest.fixture(scope="session")
def env_vars(compose_project_name):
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
def env_file(env_vars, request):
    """Environment file containing `env_vars`.

    Cached for troubleshooting purposes.
    """
    env_file = request.config.cache.makedir("taramx") / "env"
    with env_file.open("w") as f:
        for k, v in env_vars.items():
            f.write(f"{k}={v}\n")

    return env_file


@pytest.fixture(scope="session")
def compose_server(env_file, process, request):
    """Compose server built from source, or for the prebuilt images tagged IMAGE_TAG."""
    image_tag = os.environ.get("IMAGE_TAG")
    return partial(
        ComposeServer,
        env_file=env_file,
        compose_files=[request.config.rootpath.parent / "compose.yml"],
        build=not image_tag,
        pull=PullPolicy.MISSING if image_tag else None,
        process=process,
    )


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
