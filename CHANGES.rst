Version 0.3.0
-------------

Released unreleased

-   Replace syslog-ng and supervisord with container logs.
-   Mount the postfix config read-only and work on a copy.
-   Remove dead code from postfix.
-   Enforce MTA-STS on outbound mail with postfix-tlspol.
-   Watch taramonit's alerting with gatus.

Version 0.2.0
-------------

Released 2026-05-19

-   Add Postfix relay service.
-   Add Certbot service.
-   Add Unbound service.
-   Replace RELAY_HOST with RELAY_SOCKETMAP.

Version 0.1.0
-------------

Released 2026-03-27

-   Initial release.
