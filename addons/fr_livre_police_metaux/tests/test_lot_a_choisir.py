# -*- coding: utf-8 -*-
"""Odoo ne choisit pas le lot d'un article qui réunit des objets différents.

Rencontré en exploitation : cinq écus vendus en « Argent (gr) » sont sortis du
registre sous les numéros d'une gourmette et d'un lot d'onces, parce qu'Odoo
réserve le lot le plus ancien et que personne n'avait à le désigner.
"""

from odoo import fields
from odoo.exceptions import UserError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestLotAChoisir(TransactionCase):

    def test_la_livraison_attend_que_le_comptoir_designe_le_lot(self):
        argent = self.env['product.template'].create({
            'name': "Argent d'essai (gr)",
            'type': 'consu', 'is_storable': True, 'tracking': 'lot',
            'metal_nature': self.env.ref(
                'fr_numismatics_metals.metal_nature_argent').id,
            'metal_fineness': 800.0, 'metal_quantity_mode': 'gram',
            'police_lot_a_choisir': True,
        }).product_variant_id
        reprise = self.env['livre.police.reprise'].create({
            'company_id': self.env.company.id,
            'date_arrete': fields.Date.context_today(self.env['res.company']),
            'libelle': "Reprise d'essai",
            'ligne_ids': [
                (0, 0, {'product_id': argent.id, 'quantite': 200.0,
                        'description': "1 gourmette"}),
                (0, 0, {'product_id': argent.id, 'quantite': 200.0,
                        'description': "Écus de 5 francs"}),
            ],
        })
        reprise.action_inscrire()
        ecus = reprise.inscription_ids.sorted(
            'numero_ordre')[-1]._lot_du_registre()
        vente = self.env['sale.order'].create({
            'partner_id': self.env['res.partner'].create(
                {'name': "Client d'essai", 'is_company': True}).id,
            'order_line': [(0, 0, {'product_id': argent.id,
                                   'product_uom_qty': 125, 'price_unit': 1.0,
                                   'tax_id': [(5, 0, 0)]})],
        })
        vente.with_context(bypass_confirm_popup=True).action_confirm()
        bon = vente.picking_ids
        mouvement = bon.move_ids

        # Ni la confirmation, ni « Vérifier la disponibilité », ni la tâche
        # planifiée ne désignent un lot.
        bon.action_assign()
        self.env['procurement.group'].run_scheduler()
        self.assertFalse(mouvement.move_line_ids)
        self.assertTrue(bon.police_lots_a_choisir)
        self.assertFalse(bon.show_check_availability)

        # La quantité saisie sur la ligne non plus, et le bon ne part pas.
        mouvement.quantity = 125
        self.assertFalse(mouvement.move_line_ids.lot_id)
        with self.assertRaises(UserError):
            bon.button_validate()
        mouvement.move_line_ids.unlink()

        # Sur demande, l'automatisme revient.
        bon.action_police_proposer_lots()
        self.assertTrue(mouvement.move_line_ids.lot_id)
        self.assertEqual(mouvement.quantity, 125)
        bon.do_unreserve()

        self.env['stock.move.line'].create({
            'move_id': mouvement.id, 'picking_id': bon.id,
            'product_id': argent.id, 'quantity': 125, 'lot_id': ecus.id,
            'location_id': bon.location_id.id,
            'location_dest_id': bon.location_dest_id.id,
        })
        mouvement.picked = True
        bon.button_validate()
        self.assertEqual(bon.state, 'done')
        self.assertEqual(mouvement.move_line_ids.lot_id, ecus)
