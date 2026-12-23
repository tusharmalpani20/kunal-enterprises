from unittest import TestCase
from unittest.mock import patch

from kunal_enterprises.integrations import order_intake_schema as schema


class TestOrderIntakeScheduler(TestCase):
	def test_migration_accepts_importable_registered_job(self):
		with patch.object(schema, "frappe") as frappe:
			frappe.db.exists.return_value = "order_intake_ai.tick"
			schema.verify_ai_job_import()
			schema.verify_ai_job_registration()
		frappe.get_attr.assert_called_once_with(schema.ORDER_INTAKE_AI_JOB)
		frappe.db.exists.assert_called_once_with("Scheduled Job Type", {"method": schema.ORDER_INTAKE_AI_JOB})

	def test_migration_fails_if_ai_dependencies_are_missing(self):
		missing_dependency = ModuleNotFoundError("No module named 'pydantic_ai'")
		with patch.object(schema, "frappe") as frappe:
			frappe.get_attr.side_effect = missing_dependency
			with self.assertRaisesRegex(RuntimeError, "bench setup requirements") as error:
				schema.verify_ai_job_import()
		self.assertIs(error.exception.__cause__, missing_dependency)

	def test_migration_fails_if_importable_job_was_not_registered(self):
		with patch.object(schema, "frappe") as frappe:
			frappe.db.exists.return_value = None
			with self.assertRaisesRegex(RuntimeError, "did not register the scheduled job"):
				schema.verify_ai_job_registration()
