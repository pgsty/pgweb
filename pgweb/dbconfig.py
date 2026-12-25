"""Shared PostgreSQL connection parameters for Django and maintenance tools.

The web application is the source of truth for the PGSQL.CC database target.
Standalone tools call connect_pgweb instead of carrying a second DSN in an
ignored ini file.
"""

import os


def connection_params(application_name=None):
    """Return the active Django database parameters for psycopg2."""

    from django.db import connection

    params = connection.get_connection_params()
    params.setdefault('connect_timeout', 5)
    if application_name:
        params['application_name'] = application_name
    return params


def connect_pgweb(application_name=None):
    """Open a connection using the active Django configuration."""

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pgweb.settings')
    from django.apps import apps

    if not apps.ready:
        import django
        django.setup()

    import psycopg2
    return psycopg2.connect(**connection_params(application_name))
