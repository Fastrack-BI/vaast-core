import os
import sys
from dotenv import load_dotenv, find_dotenv


def main():
    # Locate .env by walking up from cwd.
    # Production: WorkingDirectory=/opt/vaast in systemd unit → finds /opt/vaast/.env
    # Development: run from vaast-build/ → finds vaast-build/.env
    env_file = find_dotenv(usecwd=True)
    if env_file:
        load_dotenv(env_file)

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vaast_core.settings')

    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
