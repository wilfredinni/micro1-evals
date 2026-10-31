"""Lost delivery must not expose the underlying successful acceptance."""
import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from pilot.adapter import Adapter


class LostAcceptanceTests(unittest.TestCase):
    def test_real_202_is_private_and_setup_does_not_consume_agent_budget(self):
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                self.rfile.read(int(self.headers.get('Content-Length', '0')))
                payload = b'{"job_id":"job-7","state":"queued"}'
                self.send_response(202)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with tempfile.TemporaryDirectory() as directory:
                adapter = Adapter(f'http://127.0.0.1:{server.server_port}', {}, Path(directory) / 'evidence')
                record = adapter.execute(adapter.original, mask_response=True, phase='incident')
                self.assertIsNone(record['response'])
                self.assertEqual(record['transport'], {'outcome': 'timeout', 'simulated': True, 'response_received': False})
                for key in ('failure_categories', 'noodle_exit_code', 'http_time_ms', 'duration_seconds'):
                    self.assertNotIn(key, record)
                self.assertEqual(adapter.attempts, 0)
                self.assertEqual(adapter.setup_attempts, 1)
                raw = json.loads((adapter.directory / (record['id'] + '.raw.json')).read_text())
                result = json.loads(raw['stdout'])['data']['result']['response']
                self.assertEqual(result['status'], 202)
                self.assertEqual(json.loads(result['body'])['job_id'], 'job-7')
                self.assertEqual(json.loads((adapter.directory / (record['id'] + '.json')).read_text()), record)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
