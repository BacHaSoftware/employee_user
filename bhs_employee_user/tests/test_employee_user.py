from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestEmployeeUser(TransactionCase):
    def test_employee_without_work_email_does_not_create_user(self):
        employee = self.env['hr.employee'].create({'name': 'Market Employee Without Email'})
        self.assertFalse(employee.user_id)

    def test_employee_creation_creates_matching_user(self):
        employee = self.env['hr.employee'].create({
            'name': 'Market Employee User',
            'work_email': 'market.employee.user@example.com',
        })
        self.assertTrue(employee.user_id)
        self.assertEqual(employee.user_id.login, employee.work_email)
        self.assertEqual(employee.user_id.partner_id, employee.work_contact_id)

    def test_existing_login_rejects_employee(self):
        self.env['res.users'].create({
            'name': 'Existing Market User',
            'login': 'market.duplicate@example.com',
        })
        with self.assertRaises(ValidationError):
            self.env['hr.employee'].create({
                'name': 'Duplicate Market Employee',
                'work_email': 'market.duplicate@example.com',
            })

    def test_create_employee_from_applicant_creates_matching_user(self):
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Market Recruitment Candidate',
            'email_from': 'market.recruitment.candidate@example.com',
        })
        action = applicant.create_employee_from_applicant()
        employee = self.env['hr.employee'].browse(action['res_id'])
        self.assertEqual(employee.work_email, applicant.email_from)
        self.assertEqual(employee.user_id.login, applicant.email_from)
        self.assertIn(applicant, employee.applicant_ids)
