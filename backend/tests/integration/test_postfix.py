"""Integration tests for the postfix service."""

import smtplib
import ssl

from hamcrest import equal_to, is_not
from pytest_xdocker.docker import docker
from pytest_xdocker.retry import retry


def test_postfix_smtp(postfix_service, compose_env):
    """The postfix service should greet SMTP clients as SERVER_HOSTNAME."""
    with smtplib.SMTP(postfix_service.ip, 25, timeout=10) as smtp:
        code, message = smtp.ehlo()

    assert code == 250
    assert message.startswith(compose_env["SERVER_HOSTNAME"].encode())


def test_postfix_submission_starttls(postfix_service):
    """The postfix service should offer STARTTLS on the submission port."""
    with smtplib.SMTP(postfix_service.ip, 587, timeout=10) as smtp:
        smtp.ehlo()
        assert smtp.has_extn("starttls")
        code, _ = smtp.starttls()

    assert code == 220


def test_postfix_refuses_external_relay(postfix_service):
    """The postfix service should refuse to relay mail from an unauthenticated client to an external domain."""
    with smtplib.SMTP(postfix_service.ip, 25, timeout=10) as smtp:
        smtp.ehlo()
        smtp.mail("sender@example.com")
        code, _ = smtp.rcpt("victim@example.net")

    assert code >= 400


def test_postfix_resolves_through_unbound(postfix_service):
    """The postfix service should resolve names through unbound, which answers localhost itself."""
    result = docker.exec_(postfix_service.name).with_command("dig", "+short", "+time=5", "localhost").execute()

    assert result.strip() == "127.0.0.1"


def _served_cert(ip):
    with smtplib.SMTP(ip, 587, timeout=10) as smtp:
        smtp.starttls(context=ssl._create_unverified_context())  # noqa: S323
        return smtp.sock.getpeercert(binary_form=True)


def test_postfix_reloads_on_cert_change(postfix_service, certbot_service):
    """postfix should pick up a rotated certificate without a Docker-socket signal."""
    before = _served_cert(postfix_service.ip)

    # Overwrite the served certificate directly on the shared volume, bypassing
    # the deploy-hook, so only the in-container watcher can trigger the reload.
    rotate = (
        "openssl req -x509 -newkey rsa:2048 -nodes -days 1 "
        "-subj /CN=rotated.test.local "
        "-keyout /etc/letsencrypt/live/privkey.pem "
        "-out /etc/letsencrypt/live/fullchain.pem"
    )
    docker.exec_(certbot_service.name).with_command("sh", "-c", rotate).execute()

    retry(_served_cert, postfix_service.ip).until(is_not(equal_to(before)))
