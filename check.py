"""Verify a local process or one explicit public example URL. Python 3.10+."""
import json
import os
import subprocess
import sys
import time
import uuid
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

def check(url):
    with urlopen(url + '/checks/ready', timeout=20) as r:
        assert r.status == 200 and r.read() == b'harbor-ready'
    with urlopen(url + '/tides/pier', timeout=20) as r:
        payload = json.load(r)
        assert r.status == 200 and r.headers.get_content_type() == 'application/json'
        assert 'no-store' in r.headers['Cache-Control']
        assert payload['levelCm'] == 42 and payload['station'] == 'pier'
        assert uuid.UUID(payload['startup']).version == 4
    try:
        urlopen(url + '/tides/missing', timeout=20)
    except HTTPError as err:
        assert err.code == 404 and err.read() == b'Unknown station'
    else:
        raise AssertionError('Unexpected station matched')
    return payload['startup']

def local():
    cmd = ['java', '-XX:ActiveProcessorCount=2', '-cp', 'target/classes:target/dependency/*', 'HarborKt']
    for value in ('0', '65536', 'bad'):
        r = subprocess.run(cmd, env=dict(os.environ, PORT=value), capture_output=True, timeout=15)
        assert r.returncode != 0 and b'PORT must be' in r.stderr
    markers = []
    for port in ('18137', '18138'):
        proc = subprocess.Popen(cmd, env=dict(os.environ, PORT=port))
        url = 'http://127.0.0.1:' + port
        try:
            for _ in range(150):
                if proc.poll() is not None:
                    raise RuntimeError('Ktor exited during startup')
                try:
                    with urlopen(url + '/checks/ready', timeout=2):
                        break
                except URLError:
                    time.sleep(.1)
            markers.append(check(url))
            assert proc.poll() is None
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
                    raise
    assert markers[0] != markers[1]
    print('PASS invalid ports, two non-default listeners, readiness, JSON, missing station, new startup markers')

if __name__ == '__main__':
    if len(sys.argv) == 1:
        local()
    else:
        print(check(sys.argv[1].rstrip('/')))
