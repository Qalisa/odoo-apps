# -*- coding: utf-8 -*-

from . import test_referentiel

# `test_referentiel` s'exécute aussi sans Odoo — c'est écrit dans son en-tête,
# et c'est utile : il n'a rien à faire du serveur. Importer inconditionnellement
# ici un module qui, lui, dépend d'Odoo casserait cette exécution autonome, en
# faisant échouer le paquet avant même d'arriver au fichier visé.
#
# La condition est explicite plutôt qu'un `except ImportError` : une faute de
# frappe dans le module ci-dessous doit se voir, pas disparaître.
import importlib.util

if importlib.util.find_spec('odoo') is not None:
    from . import test_poids_apres_comptabilisation
    from . import test_registre_concerne
    from . import test_prix_inscrit
    from . import test_date_entree_transfert
    from . import test_rectification_quantite
    from . import test_sortie_lot_qualifie
    from . import test_rectifier_une_sortie
    from . import test_detenu_ligne_non_enregistree
    from . import test_saisie_au_dela_de_la_demande
    from . import test_requalification_poids_arrondi
    from . import test_rachat_confirme
    from . import test_rachat_sans_prix
    from . import test_transfert_un_lot_parmi_plusieurs
    from . import test_rectifier_la_quantite_d_une_sortie
from . import test_article_suivi_par_lot
from . import test_requalification_depuis_l_ecran
from . import test_transfert_duplique
from . import test_transfert_lot_d_un_troisieme_comptoir
from . import test_annuler_une_piece
from . import test_lot_a_choisir
