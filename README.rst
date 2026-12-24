TaraMX
======

.. image:: https://github.com/taradix/taramx/actions/workflows/test.yml/badge.svg
   :target: https://github.com/taradix/taramx/actions/workflows/test.yml
   :alt: Test

Public SMTP gateway.

Overview
--------

TaraMX is a lightweight public SMTP relay gateway designed to sit on a
VPS with a static IPv4 and IPv6 address. It handles:

- **Inbound SMTP**: Receives mail from the internet on port 25 and
  relays it to a downstream mail server.
- **Outbound SMTP**: Accepts authenticated relay on port 587 and
  delivers to the internet.
- **IP Reputation**: Owns the PTR records and stable IP addresses,
  ensuring deliverability is not affected by the private server's
  dynamic IP.
- **TLS Termination**: Manages Let's Encrypt certificates for
  STARTTLS on port 25 and port 587.

Services
--------

- **postfix** — Relay MTA (no virtual domains, no content filtering)
- **certbot** — Let's Encrypt TLS certificate management
- **unbound** — Local DNSSEC-validating DNS resolver
- **gatus** — Pages on Telegram when tarapulse can't alert, from outside
  its server (production only)

Setup
-----

Copy ``.env.example`` to ``.env`` and fill in the values:

.. code-block:: text

    cp .env.example .env

Issue the first certificate. On a new host, before taramux, which joins this
project's network so it can't deploy first, publish port 80 while nothing
else listens on it:

.. code-block:: text

    docker compose run --rm -p 80:80 certbot certbot certonly --standalone \
        --non-interactive --agree-tos --deploy-hook /deploy-hook.sh -d mx.taram.ca

Once `taramux <https://github.com/taradix/taramux>`_ runs, it owns port 80 and
forwards ``mx.taram.ca``'s challenge to certbot instead:

.. code-block:: text

    docker compose run --rm --use-aliases certbot certbot certonly --standalone \
        --non-interactive --agree-tos --deploy-hook /deploy-hook.sh -d mx.taram.ca

Deploy:

.. code-block:: text

    make deploy

The certbot service then renews the certificate on its own, through taramux.
To check that renewal works:

.. code-block:: text

    docker compose exec certbot certbot renew --standalone --dry-run

Connectivity
------------

TaraMX communicates with the downstream mail server over the
internet using SMTP with TLS encryption:

- **Inbound**: TaraMX relays incoming mail to the downstream server
  via SMTP with STARTTLS. Set ``RELAY_HOST`` to its hostname or IP.
- **Outbound**: The downstream server authenticates to TaraMX on
  port 587 using SASL credentials (``SUBMISSION_USER`` /
  ``SUBMISSION_PASS``) over TLS.

DNS Configuration
-----------------

Ensure the following DNS records are configured:

- **MX record**: ``taram.ca MX 10 mx.taram.ca``
- **A record**: ``mx.taram.ca A <IPv4>``
- **AAAA record**: ``mx.taram.ca AAAA <IPv6>``
- **PTR records**: Reverse DNS for both IPv4 and IPv6 addresses
- **SPF record**: ``v=spf1 ip4:<IPv4> ip6:<IPv6> -all``
