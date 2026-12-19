from odoo import Command, fields
from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged('post_install', '-at_install')
class TestReport2091SD(AccountTestInvoicingCommon):

    def test_annulation_retire_la_tmp(self):
        """Un rachat annulé ne laisse pas de TMP dans l'aide à la saisie.

        La contre-pièce porte la même taxe que le rachat : elle s'ajoutait au
        total au lieu de s'en retrancher, et un rachat annulé puis ressaisi
        comptait trois fois.
        """
        tmp_group = self.env['account.tax.group'].create({'name': "TMP"})
        tfop_group = self.env['account.tax.group'].create({'name': "TFOP"})
        icp = self.env['ir.config_parameter'].sudo()
        icp.set_param('fr_numismatics_reports.tax_group_tmp_id', tmp_group.id)
        icp.set_param('fr_numismatics_reports.tax_group_tfop_id', tfop_group.id)
        tmp = self.env['account.tax'].create({
            'name': "11.5% TMP", 'amount': 0, 'type_tax_use': 'sale',
            'tax_group_id': tmp_group.id,
        })
        jour = fields.Date.from_string('2026-11-03')
        rachat = self.env['account.move'].create({
            'move_type': 'out_refund',
            'partner_id': self.partner_a.id,
            'invoice_date': jour,
            'invoice_line_ids': [Command.create({
                'product_id': self.product_a.id, 'quantity': 1,
                'price_unit': 4722.0, 'tax_ids': [Command.set(tmp.ids)],
            })],
        })
        rachat.action_post()
        wizard = self.env['account.taxes.cerfa_report.wizard'].create({
            'company_ids': [Command.set(self.env.company.ids)],
            'main_company_id': self.env.company.id,
            'start_date': '2026-11-01', 'end_date': '2026-11-30',
        })

        def total_tmp():
            # Le rapport lit la base en SQL : ce que l'ORM garde en mémoire
            # doit y être écrit d'abord.
            self.env.flush_all()
            valeurs = self.env['report.fr_numismatics_reports.report_2091_sd'] \
                ._get_report_values(wizard.ids)
            lots = valeurs['results']['companies'][self.env.company.id]['batches']
            return sum(lot['total_tmp'] for lot in lots)

        self.assertEqual(total_tmp(), 4722.0)
        rachat._reverse_moves([{'invoice_date': jour, 'date': jour}],
                              cancel=True)
        self.assertEqual(total_tmp(), 0.0)
