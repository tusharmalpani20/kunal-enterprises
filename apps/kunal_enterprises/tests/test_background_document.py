import ast
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace
import unittest

from kunal_enterprises.integrations.background_document import without_document_notifications
from kunal_enterprises.integrations.voucher_contract import validate_sync_metadata


class BackgroundDocumentTests(unittest.TestCase):
    def test_restores_missing_existing_and_nested_flags(self):
        for initial in ({}, {'notify_update': True}, {'notify_update': False}, {'notify_update': None}):
            doc = SimpleNamespace(flags=dict(initial))
            with without_document_notifications(doc):
                self.assertIs(doc.flags['notify_update'], False)
                with without_document_notifications(doc):
                    self.assertIs(doc.flags['notify_update'], False)
                self.assertIs(doc.flags['notify_update'], False)
            self.assertEqual(doc.flags, initial)

    def test_validation_failure_propagates_and_restores_flags(self):
        doc = SimpleNamespace(flags={'other': 1})
        with self.assertRaisesRegex(ValueError, 'validation failed'):
            with without_document_notifications(doc):
                self.assertIs(doc.flags['notify_update'], False)
                raise ValueError('validation failed')
        self.assertEqual(doc.flags, {'other': 1})

    def test_missing_metadata_stays_blocked(self):
        with self.assertRaisesRegex(ValueError, 'metadata table is empty'):
            validate_sync_metadata({}, {'status': 'success'}, {'id': 1158}, 0, 'KUNAL ENTERPRISES')

    def test_reconciliation_log_persists_and_deduplicates_without_notifications(self):
        path = Path(__file__).parents[1] / 'kunal_enterprises/cron/reconciliation_engine.py'
        tree = ast.parse(path.read_text())
        function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == '_log_if_changed')
        writes = []
        notifications = []
        validations = []
        class Log:
            def __init__(self, values):
                self.values = values
                self.flags = {}
            def insert(self, **kwargs):
                validations.append(True)
                writes.append(self.values)
                if self.flags.get('notify_update', True):
                    notifications.append(True)
                return self
        env = dict(frappe=SimpleNamespace(get_doc=Log), now_datetime=lambda: 'now',
                   _append_change_sample=lambda *args: None,
                   without_document_notifications=without_document_notifications)
        exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), 'exec'), env)
        cache = {}
        stats = defaultdict(int)
        for _ in range(2):
            env['_log_if_changed']('order', 'voucher', 'Matched', 'OK', 'Matched', cache, stats)
        self.assertEqual(len(writes), 1)
        self.assertEqual(writes[0]['doctype'], 'Order Reconciliation Log')
        self.assertEqual(validations, [True])
        self.assertEqual(notifications, [])
        self.assertEqual(stats['logs_inserted'], 1)


if __name__ == '__main__':
    unittest.main()
