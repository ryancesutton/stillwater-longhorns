"""Remove only the inventoried Stillwater/Linrei VM deployments.

Default is read-only preview. --execute requires root. SSH, Tailscale, ry,
base OS/packages, Docker engine and local/GitHub repositories are preserved.
Not an OS rebuild or secure disk erasure. Database volume deletion is permanent.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess

PATHS = {
    'smaug': (
        '/etc/systemd/system/longhorns-mcp.socket',
        '/etc/systemd/system/longhorns-mcp@.service',
        '/run/longhorns-mcp.sock',
        '/opt/longhorns',
        '/home/ry/.config/systemd/user/linrei-review.service',
        '/home/ry/apps/linrei-website',
        '/home/ry/longhorns-setup',
        '/var/lib/longhorns-app',
        '/var/lib/longhorns-mcp',
    ),
    'rivendell': ('/etc/longhorns-db', '/home/ry/longhorns-db-setup'),
}
CONTAINER = 'longhorns-mysql'
VOLUME = 'longhorns_mysql_data'


def run(args, *, check=True):
    result = subprocess.run(args, capture_output=True, text=True, timeout=60)
    if check and result.returncode:
        # Don't dump service/container configuration or other possibly sensitive output.
        raise RuntimeError('Command failed: ' + args[0] + '. Stop and inspect state.')
    return result


def remove_project_path(host, path):
    if str(path) not in PATHS[host]:
        raise RuntimeError('Path outside explicit cleanup manifest.')
    if path.is_mount():
        raise RuntimeError('Refusing to recursively remove a mount point.')
    if path.is_symlink():
        path.unlink()  # Remove link only; never recurse into its target.
    elif path.is_dir():
        if not shutil.rmtree.avoids_symlink_attacks:
            raise RuntimeError('Safe directory removal unavailable on this platform.')
        shutil.rmtree(path)
    elif path.exists():
        path.unlink()


def check_rivendell():
    run(['docker', 'info', '--format', '{{.ServerVersion}}'])
    ids = run(['docker', 'container', 'ls', '-aq', '--filter', 'name=^/longhorns-mysql$']).stdout.strip()
    if ids:
        data = json.loads(run(['docker', 'container', 'inspect', CONTAINER]).stdout)[0]
        if (data.get('Config', {}).get('Labels') or {}).get('project') != 'stillwater-longhorns':
            raise RuntimeError('Container label mismatch; refusing deletion.')
        if not any(mount.get('Name') == VOLUME and mount.get('Destination') == '/var/lib/mysql'
                   for mount in data.get('Mounts', [])):
            raise RuntimeError('Expected DB volume not attached; inspect before deletion.')
    volumes = run(['docker', 'volume', 'ls', '--format', '{{.Name}}']).stdout.splitlines()
    has_volume = VOLUME in volumes
    if has_volume:
        users = run(['docker', 'container', 'ls', '-a', '--filter', f'volume={VOLUME}',
                     '--format', '{{.Names}}']).stdout.splitlines()
        if any(name != CONTAINER for name in users):
            raise RuntimeError('Another container uses this volume; refusing deletion.')
    return bool(ids), has_volume


def ry_systemctl(*arguments, check=True):
    import pwd
    uid = pwd.getpwnam('ry').pw_uid
    return run(['runuser', '-u', 'ry', '--', 'env', f'XDG_RUNTIME_DIR=/run/user/{uid}',
                f'DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/{uid}/bus',
                'systemctl', '--user', *arguments], check=check)


def reset_smaug():
    import pwd
    # Stop endpoints before deleting files or identities.
    socket_state = run(['systemctl', 'show', '--property=LoadState', '--value',
                        'longhorns-mcp.socket']).stdout.strip()
    if socket_state != 'not-found':
        run(['systemctl', 'disable', '--now', 'longhorns-mcp.socket'])
    run(['systemctl', 'stop', 'longhorns-mcp@*.service'])
    site = Path('/home/ry/.config/systemd/user/linrei-review.service')
    if site.exists() or site.is_symlink():
        ry_systemctl('disable', '--now', 'linrei-review.service')
    # Do not kill unknown processes automatically when retiring a service identity.
    for account in ('longhorns_app', 'longhorns_mcp'):
        try:
            identity = pwd.getpwnam(account)
        except KeyError:
            continue
        if identity.pw_uid == 0:
            raise RuntimeError('Unexpected privileged service identity; stop.')
        if run(['pgrep', '-u', str(identity.pw_uid)], check=False).returncode != 1:
            raise RuntimeError('Service identity still has processes; inspect before account removal.')
    for name in PATHS['smaug']:
        remove_project_path('smaug', Path(name))
    run(['systemctl', 'daemon-reload'])
    ry_systemctl('daemon-reload')
    for account in ('longhorns_app', 'longhorns_mcp'):
        if run(['getent', 'passwd', account], check=False).returncode == 0:
            run(['userdel', account])  # Never use recursive home deletion.
        if run(['getent', 'group', account], check=False).returncode == 0:
            run(['groupdel', account])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute', action='store_true', help='Permanently remove the named deployments/data')
    args = parser.parse_args()
    host = socket.gethostname().split('.')[0]
    if host not in PATHS:
        raise RuntimeError('This cleanup is restricted to Smaug and Rivendell.')
    print(f'Target: {host}; mode: {"DELETE PROJECT STATE" if args.execute else "PREVIEW ONLY"}', flush=True)
    for name in PATHS[host]:
        print('Remove:', name)
    if host == 'rivendell':
        print('Permanently remove DB container and volume:', CONTAINER, VOLUME)
    else:
        print('Stop/remove MCP and static-site services; retire longhorns_app/longhorns_mcp.')
    print('Preserve SSH, Tailscale, ry, base OS/packages, Docker engine and all local/GitHub repositories.', flush=True)
    if not args.execute:
        return
    if os.geteuid() != 0:
        raise RuntimeError('Execute through sudo in your terminal; do not share passwords.')
    # All deletion destinations are fixed in PATHS, never supplied on the command line.
    for name in PATHS[host]:
        if Path(name).is_mount():
            raise RuntimeError('Manifest contains a mount point; stop and inspect.')
    if host == 'rivendell':
        has_container, has_volume = check_rivendell()
        if has_container:
            run(['docker', 'container', 'rm', '-f', CONTAINER])
        if has_volume:
            run(['docker', 'volume', 'rm', VOLUME])
        for name in PATHS[host]:
            remove_project_path(host, Path(name))
    else:
        reset_smaug()
    run(['systemctl', 'is-active', 'ssh.service'])
    run(['systemctl', 'is-active', 'tailscaled.service'])
    print('PASS: named deployment/data removed; SSH and Tailscale services remain active.', flush=True)
    print('Existing package/image caches and system journals remain; this is not a fresh OS image or secure erasure.')


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, OSError, subprocess.SubprocessError, ValueError, KeyError) as error:
        print('Cleanup stopped; inspect current state before continuing.', flush=True)
        if isinstance(error, RuntimeError):
            print(str(error), flush=True)
        raise SystemExit(1) from None
