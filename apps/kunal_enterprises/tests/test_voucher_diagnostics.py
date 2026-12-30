import ast
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import MagicMock, patch


class VoucherDiagnosticTests(unittest.TestCase):
    def diagnostic(self, gate):
        source = Path(__file__).parents[1] / 'kunal_enterprises/integrations/tally_postgres.py'
        if not source.exists():
            source = Path(__file__).with_name('tally_postgres.py')
        tree = ast.parse(source.read_text())
        fn = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'diagnose_vouchers')
        connection = object()
        @contextmanager
        def connect():
            yield connection
        frappe = SimpleNamespace(conf={'tally_source_company': 'KUNAL ENTERPRISES', 'tally_postgres_recovery_after_run_id': gate}, get_all=MagicMock(return_value=[]))
        env = {'frappe': frappe, '_connect': connect}
        exec(compile(ast.Module(body=[fn], type_ignores=[]), str(source), 'exec'), env)
        return env['diagnose_vouchers'], connection, frappe

    def test_forwards_same_recovery_gate_as_production(self):
        diagnose, connection, frappe = self.diagnostic(1158)
        reader = MagicMock(return_value=({'receipt': 1159}, []))
        with patch.dict(sys.modules, {
            'kunal_enterprises.integrations.voucher_mirror': SimpleNamespace(read_mirror=reader),
            'kunal_enterprises.integrations.voucher_snapshot': SimpleNamespace(configured_types=lambda: {'type'}),
        }):
            result = diagnose()
        reader.assert_called_once_with(connection, 'KUNAL ENTERPRISES', recovery_after_run_id=1158, snapshot_approval=None, fulfillment_type_guids=["type"])
        self.assertEqual(result['eligible_vouchers'], 0)
        self.assertEqual(result['source'], {'receipt': 1159})

    def test_propagates_recovery_rejection_without_reading_frappe_vouchers(self):
        diagnose, connection, frappe = self.diagnostic(1158)
        reader = MagicMock(side_effect=ValueError('New completed import required'))
        with patch.dict(sys.modules, {
            'kunal_enterprises.integrations.voucher_mirror': SimpleNamespace(read_mirror=reader),
            'kunal_enterprises.integrations.voucher_snapshot': SimpleNamespace(configured_types=lambda: {'type'}),
        }):
            with self.assertRaisesRegex(ValueError, 'New completed import required'):
                diagnose()
        frappe.get_all.assert_not_called()

    def test_unconfigured_gate_keeps_normal_preview(self):
        diagnose, connection, frappe = self.diagnostic(None)
        reader = MagicMock(return_value=({}, []))
        with patch.dict(sys.modules, {
            'kunal_enterprises.integrations.voucher_mirror': SimpleNamespace(read_mirror=reader),
            'kunal_enterprises.integrations.voucher_snapshot': SimpleNamespace(configured_types=lambda: set()),
        }):
            diagnose()
        reader.assert_called_once_with(connection, 'KUNAL ENTERPRISES', recovery_after_run_id=0, snapshot_approval=None, fulfillment_type_guids=[])


if __name__ == '__main__':
    unittest.main()
