"""Integration tests for the postfix service."""

import smtplib

from pytest_xdocker.docker import docker


def test_postfix_smtp(postfix_service, env_vars):
    """The postfix service should greet SMTP clients as SERVER_HOSTNAME."""
    with smtplib.SMTP(postfix_service.ip, 25, timeout=10) as smtp:
        code, message = smtp.ehlo()

    assert code == 250
    assert message.startswith(env_vars["SERVER_HOSTNAME"].encode())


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
