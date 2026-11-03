import json
from pathlib import Path
import tempfile
import unittest

from pilot.review import prepare_review


class PartialReviewTests(unittest.TestCase):
    def test_interruption_keeps_partial_evidence_and_empty_preflight_attempt(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            batch = base / 'batch'
            batch.mkdir()
            attempts = [{'id': 'partial', 'termination': {'status': 'budget_exhausted'}},
                        {'id': 'preflight', 'termination': {'status': 'infrastructure_error'}}]
            (batch / 'results.json').write_text(json.dumps({'attempts': attempts}))
            evidence = batch / 'partial/session/evidence'
            evidence.mkdir(parents=True)
            record = {'id': 'test-001', 'request': {'method': 'GET'}, 'response': {'status': 200}}
            (evidence / 'test-001.json').write_text(json.dumps(record))
            (evidence / 'test-001.raw.json').write_text(json.dumps({'private': 'not public'}))
            (evidence.parent / 'submission.json').write_text('null')
            (evidence.parent / 'task.json').write_text(json.dumps({'contract': {'scope': 'public'}}))
            output = base / 'review'
            result = prepare_review(batch, output)
            self.assertEqual(result['attempts'], 2)
            reviews = json.loads((output / 'review-pending.json').read_text())['attempts']
            self.assertEqual(reviews[0]['evidence'], [record])
            self.assertEqual(reviews[1]['evidence'], [])
            self.assertTrue(all(r['score'] is None and r['submission'] is None for r in reviews))
            self.assertTrue(all(r['criteria']['contract_application']['score'] is None for r in reviews))
            page = (output / 'index.html').read_text()
            self.assertIn('No se recibió una entrega aceptada', page)
            self.assertIn('budget_exhausted', page)
            self.assertIn('infrastructure_error', page)
            self.assertNotIn('not public', page)
            self.assertEqual((evidence.parent / 'submission.json').read_text(), 'null')
