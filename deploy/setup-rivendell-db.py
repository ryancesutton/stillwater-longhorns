"""One-time Rivendell MySQL setup. Run with sudo after review.

Creates fresh deployment credentials, persistent DB, schema and restricted accounts.
No credentials are printed, passed in argv, copied to Smaug or sent to a model.
Refuses existing project state. Failure requires inspection, not blind retries.
"""
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import time

PAYLOAD = Path(__file__).resolve().parent
STATE = Path('/etc/longhorns-db')
CONTAINER = 'longhorns-mysql'
VOLUME = 'longhorns_mysql_data'
IMAGE = 'mysql:8.4.13'


def docker(*args, data=None, timeout=60):
    return subprocess.run(['docker', *args], input=data, text=True,
                          capture_output=True, timeout=timeout)


def require(result, label):
    if result.returncode:
        raise RuntimeError(label + ' failed; raw output suppressed. Stop and inspect; do not rerun.')
    return result.stdout


def admin(sql):
    # The admin password is read inside the container; SQL travels on stdin.
    command = '''umask 077
config=$(mktemp)
trap 'rm -f "$config"' EXIT
printf '[client]\\nuser=root\\npassword=%s\\nprotocol=socket\\n' "$(cat /run/secrets/mysql-root-password)" > "$config"
mysql --defaults-extra-file="$config" --batch --database=stillwater
'''
    return docker('exec', '-i', CONTAINER, 'sh', '-eu', '-c', command, data=sql)


def runtime_query(user, password, sql):
    config = f'[client]\nuser={user}\npassword={password}\nprotocol=tcp\nhost=127.0.0.1\n'
    command = '''umask 077
config=$(mktemp)
trap 'rm -f "$config"' EXIT
cat > "$config"
mysql --defaults-extra-file="$config" --batch --database=stillwater --execute="$1"
'''
    return docker('exec', '-i', CONTAINER, 'sh', '-eu', '-c', command, 'sh', sql, data=config)


def main():
    if os.geteuid() != 0:
        raise RuntimeError('Run with sudo after reviewing this script.')
    if socket.gethostname().split('.')[0] != 'rivendell':
        raise RuntimeError('This installer is for Rivendell only.')
    for name in ('schema-draft.sql', 'mcp-views.sql', 'import-grants.sql'):
        if not (PAYLOAD / name).is_file():
            raise RuntimeError('Missing reviewed SQL payload.')
    if STATE.exists() or STATE.is_symlink():
        raise RuntimeError('Credential/config directory exists; inspect without rerunning.')
    require(docker('info', '--format', '{{.ServerVersion}}'), 'Docker availability')
    if docker('container', 'inspect', CONTAINER).returncode == 0:
        raise RuntimeError('Project container already exists; inspect first.')
    if docker('volume', 'inspect', VOLUME).returncode == 0:
        raise RuntimeError('Project volume already exists; inspect first.')
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 3307))
    print('Preflight passed; pulling the selected MySQL 8.4 image.', flush=True)
    require(docker('pull', IMAGE, timeout=300), 'MySQL image pull')
    metadata = json.loads(require(docker('image', 'inspect', IMAGE), 'Image inspection'))[0]
    image_id = metadata['Id']

    STATE.mkdir(mode=0o700)
    passwords = {}
    for role in ('root', 'mcp', 'import'):
        passwords[role] = secrets.token_hex(32)
        fd = os.open(STATE / f'mysql-{role}-password', os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'w') as file:
            file.write(passwords[role])
    (STATE / 'image-reference.json').write_text(json.dumps({
        'requested_tag': IMAGE, 'image_id': image_id,
        'repo_digests': metadata.get('RepoDigests', []),
    }, indent=2) + '\n')
    require(docker('volume', 'create', VOLUME), 'Persistent volume creation')
    require(docker('run', '-d', '--name', CONTAINER,
                   '--label', 'project=stillwater-longhorns',
                   '--restart', 'unless-stopped', '--memory', '1g', '--memory-swap', '1g',
                   '--pids-limit', '256', '--log-opt', 'max-size=5m', '--log-opt', 'max-file=2',
                   '--publish', '127.0.0.1:3307:3306',
                   '--mount', f'type=volume,source={VOLUME},target=/var/lib/mysql',
                   '--mount', f'type=bind,source={STATE / "mysql-root-password"},target=/run/secrets/mysql-root-password,readonly',
                   '--env', 'MYSQL_ROOT_PASSWORD_FILE=/run/secrets/mysql-root-password',
                   '--env', 'MYSQL_DATABASE=stillwater', image_id,
                   '--mysqlx=OFF', '--innodb-buffer-pool-size=128M'), 'Database start')
    print('Waiting for authenticated MySQL readiness (up to two minutes).', flush=True)
    for _ in range(60):
        ready = admin('SELECT 1;')
        if ready.returncode == 0:
            break
        time.sleep(2)
    else:
        raise RuntimeError('Database readiness failed; state preserved for inspection.')
    version = require(admin('SELECT VERSION();'), 'Version check').strip().splitlines()[-1]
    if not version.startswith('8.4.'):
        raise RuntimeError('Unexpected MySQL version; stop before schema setup.')
    require(admin((PAYLOAD / 'schema-draft.sql').read_text()), 'Schema setup')
    sql = (
        "CREATE USER 'stillwater_view_owner'@'localhost' ACCOUNT LOCK;\n"
        f"CREATE USER 'stillwater_mcp'@'%' IDENTIFIED BY '{passwords['mcp']}' WITH MAX_USER_CONNECTIONS 4;\n"
        f"CREATE USER 'stillwater_import'@'%' IDENTIFIED BY '{passwords['import']}' WITH MAX_USER_CONNECTIONS 2;\n"
        + (PAYLOAD / 'mcp-views.sql').read_text() + '\n'
        + (PAYLOAD / 'import-grants.sql').read_text()
    )
    require(admin(sql), 'Account/view/grant setup')
    print('PASS: MySQL 8.4 initialized with schema, locked view owner and separate runtime accounts.', flush=True)
    for view in ('briefing_teams', 'briefing_games', 'briefing_team_game_stats'):
        require(runtime_query('stillwater_mcp', passwords['mcp'], f'SELECT * FROM {view} LIMIT 1;'), 'Approved view read')
    print('PASS: MCP identity reads all three approved views (empty dataset).', flush=True)
    denied = (
        'SELECT * FROM teams LIMIT 1;',
        'SELECT * FROM ingestion_runs LIMIT 1;',
        'SELECT * FROM private_security_fixture;',
        'UPDATE games SET home_points=0 WHERE game_id=0;',
        'DELETE FROM teams WHERE team_id=0;',
        'CREATE TABLE forbidden_mcp_fixture (id INT);',
    )
    for sql in denied:
        result = runtime_query('stillwater_mcp', passwords['mcp'], sql)
        if result.returncode == 0 or 'ERROR 1142' not in result.stderr:
            raise RuntimeError('MCP denial check failed; inspect permissions.')
    print('PASS: six MCP base/private read, write and DDL attempts denied with MySQL error 1142.', flush=True)
    for table in ('teams', 'games', 'team_game_stats', 'ingestion_runs'):
        require(runtime_query('stillwater_import', passwords['import'], f'SELECT * FROM {table} LIMIT 1;'), 'Import read')
    for sql in ('SELECT * FROM private_security_fixture;', 'DELETE FROM teams WHERE team_id=0;',
                'CREATE TABLE forbidden_import_fixture (id INT);'):
        result = runtime_query('stillwater_import', passwords['import'], sql)
        if result.returncode == 0 or 'ERROR 1142' not in result.stderr:
            raise RuntimeError('Import denial check failed; inspect permissions.')
    print('PASS: importer authenticates/reads four tables; private read, DELETE and DDL denied.', flush=True)
    inspect = json.loads(require(docker('inspect', CONTAINER), 'Container verification'))[0]
    assert inspect['HostConfig']['PortBindings']['3306/tcp'] == [{'HostIp': '127.0.0.1', 'HostPort': '3307'}]
    print('PASS: published DB port is bound only to Rivendell loopback, port 3307.', flush=True)
    print('Fresh deployment credentials stored root-only in /etc/longhorns-db; no values displayed.')
    print('Data is not yet imported. Cross-VM access, backups and MCP credential delivery remain pending.')


if __name__ == '__main__':
    try:
        main()
    except RuntimeError as error:
        # These messages are developer-owned labels, never raw SQL/server output.
        print(str(error), flush=True)
        raise SystemExit(1) from None
    except (OSError, subprocess.SubprocessError, AssertionError, ValueError, KeyError):
        # Exceptions may contain SQL/request details: never print raw content.
        print('Setup stopped. Inspect state before retrying; no automatic cleanup or credential deletion.', flush=True)
        raise SystemExit(1) from None
