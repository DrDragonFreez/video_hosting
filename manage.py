#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys


def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(...) from exc

    # Автоматические миграции при запуске
    if len(sys.argv) > 1 and sys.argv[1] == 'runserver':
        import django
        django.setup()
        from django.core.management import call_command
        call_command('migrate')

    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()