import copy
from datetime import datetime,timedelta,timezone
import unittest
from unittest.mock import MagicMock,patch
from types import SimpleNamespace
import sys
from psycopg2 import sql
from kunal_enterprises.integrations.recovery_approval import create_approval,validate_approval
from kunal_enterprises.integrations.voucher_contract import RecoveryCompletionRequired
from kunal_enterprises.integrations import voucher_mirror as mirror


class SnapshotApprovalTests(unittest.TestCase):
    def setUp(self):
        self.now=datetime.now(timezone.utc)
        self.config={'Company Name':'Company','Period From':'2026-04-01','Period To':'2027-03-31','Last AlterID Transaction':'10','Last Voucher Inventory AlterID':'10'}
        self.latest={'id':1158,'status':'success'}
        self.completed={'id':1158,'finished_at':self.now}
        self.headers=[{'guid':'g','alterid':20,'type_guid':'type'}]
        self.inventory=[{'guid':'g','item_guid':'i','godown_guid':'warehouse','quantity':2,'tracking_number':''}]
        self.args=['Company',self.config,self.latest,self.completed,0,1158,['type'],self.headers,self.inventory]
        self.approval=create_approval(*self.args,now=self.now)

    def test_matching_snapshot_can_retry_without_consuming_approval(self):
        original=copy.deepcopy(self.approval)
        for _ in range(2):self.assertEqual(validate_approval(self.approval,*self.args,now=self.now),20)
        self.assertEqual(self.approval,original)

    def test_changed_quantity_with_same_counts_and_maximum_rejected(self):
        args=copy.deepcopy(self.args);args[-1][0]['quantity']=3
        with self.assertRaisesRegex(ValueError,'changed'):validate_approval(self.approval,*args,now=self.now)

    def test_changed_header_metadata_receipt_settings_and_company_rejected(self):
        for index,new in [(0,'Other'),(1,self.config|{'Period From':'2026-05-01'}),(2,{'id':1159,'status':'success'}),(3,self.completed|{'id':1159}),(4,1159),(5,1159),(6,['different-type']),(7,[self.headers[0]|{'order_number':'changed'}])]:
            args=copy.deepcopy(self.args);args[index]=new
            with self.assertRaises(ValueError):validate_approval(self.approval,*args,now=self.now)

    def test_expired_future_or_unbounded_approval_rejected(self):
        for approval in [self.approval|{'expires_at':self.now.isoformat()},self.approval|{'approved_at':(self.now+timedelta(seconds=1)).isoformat()},self.approval|{'expires_at':(self.now+timedelta(days=2)).isoformat()}]:
            with self.assertRaises(ValueError):validate_approval(approval,*self.args,now=self.now)

    def test_altered_claimed_marker_or_identity_rejected(self):
        for fields in [{'header_checkpoint':21},{'company':'Other'},{'assurance':'verified'},{'fingerprint':'bad'},{'id':''}]:
            with self.assertRaises(ValueError):validate_approval(self.approval|fields,*self.args,now=self.now)

    def read(self,approval=None,config=None,latest=None,completed=None,failure=0,types=None):
        config=self.config if config is None else config;latest=self.latest if latest is None else latest;completed=self.completed if completed is None else completed
        fetch=MagicMock(side_effect=[[{'name':k,'value':v} for k,v in config.items()],[latest],[completed],[{'id':failure}]])
        fake=SimpleNamespace(_fetch_all=fetch,_table=lambda name:sql.Identifier('public',name),_table_columns=lambda *args:{'order_details','order_number'})
        # Import utility package before replacing just its clock; no site/db connection.
        import frappe.utils
        with patch.dict(sys.modules,{'kunal_enterprises.integrations.tally_postgres':fake}),patch('frappe.utils.now_datetime',return_value=self.now),patch.object(mirror,'_read_voucher_rows',return_value=(copy.deepcopy(self.headers),copy.deepcopy(self.inventory))):
            return mirror.read_mirror(MagicMock(),'Company',recovery_after_run_id=1158,snapshot_approval=approval,fulfillment_type_guids=['type'] if types is None else types)

    def test_reader_no_approval_keeps_quarantine(self):
        with self.assertRaises(RecoveryCompletionRequired):self.read()

    def test_reader_records_operator_assurance_without_faking_loader_receipt(self):
        state,rows=self.read(self.approval)
        self.assertEqual(state['source_assurance'],'operator_assumed_complete')
        self.assertEqual(state['loader_run_id'],1158)
        self.assertEqual(state['operator_approval']['id'],self.approval['id'])
        self.assertEqual(rows[0]['alterid'],20)

    def test_reader_keeps_wrong_company_new_failure_and_inventory_guards(self):
        for changes in [dict(config=self.config|{'Company Name':'Wrong'}),dict(failure=1159),dict(latest={'id':1159,'status':'failure'}),dict(config=self.config|{'Last Voucher Inventory AlterID':'9'})]:
            with self.assertRaises(ValueError):self.read(self.approval,**changes)

    def test_normal_new_completion_ignores_old_approval_and_uses_normal_marker(self):
        state,rows=self.read(self.approval,config=self.config|{'Last AlterID Transaction':'20','Last Voucher Inventory AlterID':'20'},latest={'id':1159,'status':'success'},completed=self.completed|{'id':1159})
        self.assertNotIn('source_assurance',state)
        self.assertEqual(state['loader_run_id'],1159)

    def test_new_completion_still_rejects_headers_above_real_marker(self):
        with self.assertRaisesRegex(ValueError,'newer than'):self.read(self.approval,latest={'id':1159,'status':'success'},completed=self.completed|{'id':1159})


if __name__=='__main__':unittest.main()
