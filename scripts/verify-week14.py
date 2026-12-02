"""Verify persistence and recovery on the dedicated KostCycle Docker host."""

import json
import subprocess
import time
from datetime import datetime, timezone
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, HTTPCookieProcessor


CATALOG = 'kostcycle-catalog'
RESERVATION = 'kostcycle-reservation'
BASE_URL = 'http://127.0.0.1:8080'


def docker(*args):
    return subprocess.check_output(['docker', *args], text=True, timeout=40).strip()


def request(client, path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = Request(BASE_URL + path, data=data, headers={'Content-Type': 'application/json'})
    try:
        with client.open(req, timeout=8) as response:
            return response.status, json.load(response)
    except HTTPError as exc:
        return exc.code, None


def expect(client, path, expected_status=200, payload=None):
    status, body = request(client, path, payload)
    if status != expected_status:
        raise RuntimeError(f'{path} returned {status}; expected {expected_status}')
    return body


def wait_for(client, path):
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        try:
            status, body = request(client, path)
            if status == 200:
                return body
        except (URLError, ConnectionError, TimeoutError):
            pass
        time.sleep(1)
    raise RuntimeError(f'{path} did not return 200 after 45 seconds')


def main():
    if not Path('/etc/kostcycle-project').is_file():
        raise SystemExit('Run this on the dedicated KostCycle EC2 host.')

    images = {}
    for container in (CATALOG, RESERVATION):
        image, state = docker('inspect', '-f', '{{.Config.Image}} {{.State.Status}}', container).split()
        if state != 'running' or f'/{container}:' not in image:
            raise SystemExit(f'{container} must be running its own image from ECR.')
        images[container] = image.rsplit('/', 1)[-1]

    client = build_opener(HTTPCookieProcessor(CookieJar()))
    if expect(client, '/health').get('database') != 'mysql':
        raise SystemExit('Expected the AWS test deployment to use MySQL.')

    items = expect(client, '/api/barang')['items']
    sample = next((item for item in items if item['name'].startswith('[UJI]')), None)
    if sample is None:
        raise SystemExit('Create a labelled [UJI] sample item before the verification.')
    item_path = f"/api/barang/{sample['id']}"
    item_before = expect(client, item_path)['item']
    started_before = docker('inspect', '-f', '{{.State.StartedAt}}', CATALOG)

    docker('restart', CATALOG)
    if wait_for(client, '/health').get('database') != 'mysql':
        raise RuntimeError('MySQL health failed after restarting Catalog.')
    started_after = docker('inspect', '-f', '{{.State.StartedAt}}', CATALOG)
    item_after = expect(client, item_path)['item']
    if started_before == started_after or item_before != item_after:
        raise RuntimeError('Catalog restart or persistence check did not pass.')

    expect(client, '/api/auth/login', payload={
        'email': 'stella@demo.kostcycle', 'password': 'KostCycleDemo!'
    })
    route = '/api/reservasi'
    expect(client, route)
    try:
        docker('stop', RESERVATION)
        expect(client, item_path)
        expect(client, route, 503)
    finally:
        docker('start', RESERVATION)
    wait_for(client, route)

    print(json.dumps({
        'verified_at_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'database': 'mysql', 'images': images,
        'persistence': {
            'item_id': sample['id'], 'same_item_before_and_after': True,
            'catalog_started_before_utc': started_before,
            'catalog_started_after_utc': started_after,
        },
        'failure_recovery': {
            'reservation_before_stop': 200,
            'catalog_during_reservation_outage': 200,
            'reservation_during_outage': 503,
            'reservation_after_start': 200,
        },
    }, indent=2))


if __name__ == '__main__':
    main()
