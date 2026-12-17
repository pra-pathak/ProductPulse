from threading import Thread
from urllib.request import urlopen

from worker.runner import Health, HTTPServer


def test_worker():
    with HTTPServer(("127.0.0.1", 0), Health) as server:
        thread = Thread(target=server.handle_request, daemon=True)
        thread.start()
        with urlopen(
            f"http://127.0.0.1:{server.server_port}/health/live", timeout=3
        ) as response:
            assert response.read() == b'{"status":"ok"}'
        thread.join(3)
