"""Famille 1 : chambres froides CF-01 et CF-02 (FrigoNord, régulateur FN-R300)."""
import svg as S
from ref import FICHES, caracteristiques, code, codes_pour
from render import (COVER, FIG, H, H2, NOTE, OL, P, RAW, SIGN, TAB, TOC, UL, WARN, Doc)

FAM = "chambres_froides"
AVERT = ("Ce document est une aide technique. Il ne remplace ni les consignes de sécurité du site ni l'intervention "
         "d'un technicien habilité. Toute intervention sur le circuit frigorifique est réservée à un personnel "
         "habilité à la manipulation des fluides frigorigènes.")

PARAM = {  # paramètres FN-R300 (valeurs de la table de référence)
    "CF-01": dict(SP="+2,0 °C", dIF="2 K", AHt="+8 °C", ALt="-1 °C", AdL="30 min", AdF="60 min", dFy="0 (naturel)",
                  dFn="4 / 24 h", dFt="+5 °C", dFd="20 min", dFg="sans objet", FSt="sans objet", dOd="5 min"),
    "CF-02": dict(SP="-20,0 °C", dIF="2 K", AHt="-15 °C", ALt="-26 °C", AdL="30 min", AdF="60 min", dFy="1 (électrique)",
                  dFn="4 / 24 h", dFt="+10 °C", dFd="30 min", dFg="3 min", FSt="-5 °C", dOd="5 min"),
}
PARAM_LIB = [("SP", "Consigne de température d'ambiance"), ("dIF", "Différentiel de régulation"),
             ("AHt", "Seuil d'alarme haute (code HA)"), ("ALt", "Seuil d'alarme basse (code LA)"),
             ("AdL", "Temporisation des alarmes HA / LA"), ("AdF", "Temporisation HA / LA après dégivrage"),
             ("dFy", "Type de dégivrage"), ("dFn", "Nombre de dégivrages"), ("dFt", "Température de fin de dégivrage (S2)"),
             ("dFd", "Durée maximale de dégivrage"), ("dFg", "Temps d'égouttage"),
             ("FSt", "Reprise des ventilateurs après dégivrage (S2)"), ("dOd", "Temporisation de l'alarme porte (dA)")]

BORNES = [(1, "L alim."), (2, "N alim."), (3, "Compresseur"), (4, "Ventilateurs"), (5, "Dégivrage"), (6, "Alarme"),
          (7, "S1 ambiance"), (8, "S1 commun"), (9, "S2 évaporateur"), (10, "S2 commun"), (11, "Contact porte"),
          (12, "Bouton Ho"), (13, "Chaîne HP/BP")]


def codes_rows(eq):
    return [[c["code"], c["libelle"], c["cause"], c["action"], c["voyant"]] for c in codes_pour(eq)]


def tab_codes(num, eq):
    return TAB(num, f"Codes d'alarme du régulateur FN-R300 - {eq}", ["Code", "Libellé", "Cause probable", "Action recommandée", "Voyant"],
               codes_rows(eq), ["7%", "20%", "24%", "35%", "14%"])


def tab_params(num, eqs):
    hd = ["Paramètre", "Désignation"] + [f"Valeur {e}" for e in eqs]
    rows = [[k, lib] + [PARAM[e][k] for e in eqs] for k, lib in PARAM_LIB]
    return TAB(num, "Paramètres de régulation FN-R300", hd, rows)


def tab_revisions(rows):
    return TAB(None, "", ["Version", "Date", "Objet de la révision"], rows)


def maintenance_rows(eq):
    rows = [["Mensuel", "Contrôle visuel du givre de l'évaporateur, du joint et du cadre de porte ; relevé des températures ; essai du buzzer", "Technicien froid"],
            ["Trimestriel", "Nettoyage du condenseur (proc_nettoyage_condenseur_cf) ; contrôle des ventilateurs ; resserrage des bornes après consignation", "Technicien froid"],
            ["Semestriel", "Contrôle des sondes S1 et S2 par comparaison avec un thermomètre de référence (écart admis ±0,5 K)", "Technicien froid"],
            ["Annuel", "Contrôle d'étanchéité (proc_controle_etancheite_cf) et essai des pressostats HP et BP", "Personnel habilité fluides"]]
    if eq == "CF-02":
        rows.insert(1, ["Mensuel", "Essai du dispositif homme enfermé (bouton d'appel, alarme Ho, buzzer)", "Technicien froid + responsable"])
        rows.insert(3, ["Trimestriel", "Contrôle des résistances de dégivrage (intensité absorbée) et de la résistance de cadre de porte", "Technicien froid"])
    return rows


# ------------------------------------------------------------------ pages communes aux manuels
def p_presentation(eq, num):
    f = FICHES[eq]
    neg = eq == "CF-02"
    return [H("1. Présentation de l'installation"),
            P(f"La chambre froide **{eq}** ({f['Désignation'].lower()}) est installée au {f['Localisation']}. "
              f"Elle est constituée de l'enceinte {f['Enceinte']}, d'un groupe de condensation {f['Groupe de condensation']} "
              f"et d'un évaporateur {f['Évaporateur']}. La régulation est assurée par un régulateur électronique {f['Régulateur']}."),
            P("Le groupe de condensation, installé à l'extérieur, aspire les vapeurs de fluide frigorigène issues de l'évaporateur "
              "et les refoule vers le condenseur à air. Le liquide est ensuite détendu par le détendeur thermostatique avant de "
              "s'évaporer dans l'évaporateur ventilé, qui refroidit l'air de la chambre."),
            FIG(num, f"Vue d'ensemble de l'installation {eq}", S.vue_ensemble_cf(eq)),
            UL(["1 - groupe de condensation ; 2 - évaporateur ; 3 - régulateur FN-R300 ; 4 - porte et contact de porte ; 5 - sonde d'ambiance S1"
                + (" ; 6 - bouton d'appel homme enfermé" if neg else "")])]


def p_securite(eq):
    neg = eq == "CF-02"
    fl = "R452A" if neg else "R134a"
    items = ["Consigner électriquement le groupe et l'évaporateur avant toute intervention (séparation, condamnation, vérification d'absence de tension).",
             f"Le circuit contient du {fl} sous pression : toute ouverture du circuit, récupération ou charge de fluide est réservée au personnel habilité.",
             "Ne jamais réarmer un pressostat HP ou BP sans avoir identifié et supprimé la cause du déclenchement.",
             "Porter des gants adaptés : risque de brûlure par le froid au contact des tuyauteries d'aspiration et du fluide liquide.",
             "Les ventilateurs peuvent redémarrer automatiquement : attendre leur arrêt complet et consigner avant d'ouvrir le capot de l'évaporateur."]
    if neg:
        items += ["Travail en ambiance négative : limiter la durée d'exposition, porter les EPI grand froid, ne jamais travailler seul dans la chambre.",
                  "Vérifier avant chaque entrée le fonctionnement de la poignée intérieure de secours et du bouton d'appel (alarme Ho)."]
    return [H("2. Consignes de sécurité"), WARN("**Danger.** " + AVERT), UL(items),
            P("Les fiches de sécurité internes (fiche_securite_r134a, fiche_securite_r452a) rappellent la conduite à tenir en cas de fuite de fluide.")]


def p_carac(eq, num):
    return [H("3. Caractéristiques techniques"),
            P(f"Le tableau {num} regroupe les caractéristiques de l'installation {eq}. Les valeurs de réglage peuvent être consultées et modifiées dans le menu paramètres du régulateur (voir notice FN-R300)."),
            TAB(num, f"Caractéristiques de l'installation {eq}", ["Caractéristique", "Valeur"], caracteristiques(eq), ["32%", "68%"])]


def p_panel(eq, num, titre="4. Régulateur FN-R300 : face avant"):
    temp = "2.1" if eq == "CF-01" else "-20"
    return [H(titre),
            FIG(num, f"Face avant du régulateur FN-R300 ({eq}) en fonctionnement normal",
                S.panel_fnr300(temp, {"COMP": True, "FAN": True}, eq=eq), maxh="95mm"),
            P("L'afficheur à 7 segments indique en permanence la température d'ambiance mesurée par la sonde S1. "
              "En cas d'alarme, le code d'alarme s'affiche en alternance avec la température."),
            TAB(None, "", ["Voyant", "Couleur", "Allumé fixe", "Clignotant"],
                [["COMP", "vert", "compresseur en marche", "temporisation anti-court-cycle en cours"],
                 ["FAN", "vert", "ventilateurs de l'évaporateur en marche", "ventilateurs en attente (après dégivrage ou porte ouverte)"],
                 ["DEF", "orange", "dégivrage en cours (code dEF)", "égouttage en cours"],
                 ["ALARM", "rouge", "défaut (E1, E2, HP, LP)", "alarme de température, porte ou coupure (HA, LA, dA, Ho, PF)"]])]


def p_mes(eq):
    sp = PARAM[eq]["SP"]
    return [H("5. Mise en service"),
            OL(["Vérifier la fermeture correcte de la porte et le libre passage de l'air autour de l'évaporateur.",
                "Vérifier le raccordement des sondes S1 (ambiance) et S2 (évaporateur) sur le bornier du régulateur.",
                "Mettre l'installation sous tension : l'afficheur effectue un test des segments puis affiche la température.",
                f"Contrôler la consigne SP ({sp}) et les paramètres du tableau de réglage.",
                "Le compresseur démarre après la temporisation anti-court-cycle (voyant COMP clignotant puis fixe).",
                "Pendant la descente en température, les alarmes HA sont inhibées jusqu'au premier passage sous la consigne.",
                "Ne charger les produits qu'une fois la consigne atteinte et stabilisée.",
                "Consigner la mise en service dans l'historique de l'équipement."]),
            NOTE("Lors de la première mise en service ou après une intervention sur le circuit, le contrôle des pressions et de la surchauffe est réalisé par le personnel habilité.")]


def p_reglages(eq, num):
    seuils = FICHES[eq]["Seuils d'alarme"]
    return [H("6. Réglages de la régulation"),
            P(f"La régulation est de type tout ou rien : avec une consigne de {PARAM[eq]['SP']} et un différentiel de {PARAM[eq]['dIF']}, "
              f"le compresseur s'arrête à la consigne et redémarre lorsque la température dépasse la consigne augmentée du différentiel. "
              f"Seuils d'alarme : {seuils}."),
            tab_params(num, [eq]),
            NOTE("Toute modification de paramètre est tracée dans l'historique de l'équipement avec l'ancienne et la nouvelle valeur.")]


def p_codes(eq, num):
    return [H("10. Codes d'alarme"),
            P("Le tableau ci-dessous liste les codes que peut afficher le régulateur de cette installation. Le code s'affiche en alternance avec la température ; le buzzer peut être acquitté par un appui sur une touche, mais le code reste affiché tant que la cause persiste."),
            tab_codes(num, eq)]


def p_ha(eq, titre):
    c = code(FAM, "HA")
    seuil = PARAM[eq]["AHt"]
    return [H(titre),
            P(f"L'alarme **HA** signale que la température d'ambiance mesurée par la sonde S1 dépasse le seuil AHt ({seuil}) "
              f"au-delà de la temporisation AdL (30 min), ou AdF (60 min) à la suite d'un dégivrage."),
            P(f"Signalisation : {c['voyant']}. L'afficheur alterne « HA » et la température mesurée."),
            H2("Causes probables"),
            UL(["Porte mal fermée ou ouverte trop longtemps (vérifier également l'alarme dA).",
                "Chargement important de produits non pré-refroidis.",
                "Évaporateur pris en glace : dégivrage insuffisant, sonde S2 mal positionnée.",
                "Ventilateurs de l'évaporateur arrêtés.",
                "Manque de fluide frigorigène ou défaut du groupe de condensation (voir aussi HP et LP)."]),
            H2("Conduite à tenir"),
            OL(["Vérifier la fermeture de la porte et l'état du joint.",
                "Contrôler visuellement le givre sur l'évaporateur et la rotation des ventilateurs.",
                "Relever la température maximale atteinte et appliquer la procédure qualité du site pour les produits.",
                "Si l'alarme persiste ou se répète, préparer un ticket à destination d'un technicien froid en joignant les relevés."]),
            NOTE("Ne pas confondre avec d'autres équipements du site affichant un code identique : le sens de HA dépend du régulateur. Sur un FN-R300, HA concerne toujours la température d'ambiance de la chambre.")]


def p_circuit(eq, num, titre="12. Schéma frigorifique"):
    return [H(titre), FIG(num, f"Schéma frigorifique simplifié de {eq}", S.circuit_frigo(eq)),
            UL(["1 compresseur ; 2 pressostat HP ; 3 condenseur à air ; 4 réservoir de liquide ; 5 filtre déshydrateur ; 6 voyant liquide",
                "7 électrovanne liquide ; 8 détendeur thermostatique ; 9 évaporateur ; 10 sonde S1 ; 11 sonde S2 ; 12 pressostat BP"
                + (" ; 13 résistances de dégivrage" if eq == "CF-02" else "")]),
            P("Le schéma détaillé est disponible dans le document « Schéma frigorifique » de l'installation.")]


def p_maintenance(eq, num, titre="13. Maintenance préventive"):
    return [H(titre), P("Les opérations ci-dessous constituent le programme minimal. Chaque intervention est enregistrée dans l'historique de l'équipement (identifiant INT-...)."),
            TAB(num, f"Programme de maintenance préventive {eq}", ["Périodicité", "Opération", "Intervenant"], maintenance_rows(eq), ["14%", "62%", "24%"])]


def logigramme_alarme(neg):
    etapes = [("Relever le code affiché et la température", "box")]
    if neg:
        etapes += [("Code Ho ?", "q"), ("PRIORITÉ ABSOLUE : ouvrir la porte,\nporter assistance, prévenir le responsable", "stop")]
    etapes += [("Code HP ou LP ?", "q"), ("Compresseur arrêté : ne pas réarmer sans cause.\nAppeler un technicien habilité", "stop"),
               ("Code HA, LA ou dA ?", "q"), ("Vérifier porte, givre, ventilateurs ;\nprocédure qualité pour les produits", "box"),
               ("Code E1 ou E2 ?", "q"), ("Contrôler la sonde (proc_remplacement_sonde_fnr300)", "box"),
               ("Consigner dans l'historique ; ticket si l'alarme persiste", "box")]
    return S.logigramme(etapes)


# ------------------------------------------------------------------ documents
def manuel_cf01():
    eq = "CF-01"
    pages = [
        [COVER("Manuel d'utilisation et de maintenance - FrigoNord CFP-30 / GC-P35", [("Régulateur", "FrigoNord FN-R300"), ("Site", FICHES[eq]["Localisation"])])],
        [TOC(), NOTE("**Avertissement.** " + AVERT)],
        p_presentation(eq, "3.1"),
        p_securite(eq),
        p_carac(eq, "5.1"),
        p_panel(eq, "6.1"),
        p_mes(eq),
        p_reglages(eq, "8.1"),
        [H("7. Dégivrage naturel"),
         P("La chambre CF-01 fonctionne à température positive : le dégivrage est **naturel**, c'est-à-dire obtenu par arrêt du compresseur, les ventilateurs restant en marche pour faire circuler l'air de la chambre sur l'évaporateur."),
         TAB(None, "", ["Paramètre", "Valeur"], [["Nombre de dégivrages", "4 par 24 h"], ["Durée maximale (dFd)", "20 min"],
                                                ["Fin de dégivrage (dFt, sonde S2)", "+5 °C"], ["Temporisation des alarmes après dégivrage (AdF)", "60 min"]]),
         P("Pendant le dégivrage, l'afficheur indique « dEF » et le voyant DEF orange est allumé fixe. Il s'agit d'une information et non d'une alarme."),
         P("Si la sonde S2 est en défaut (E2), le dégivrage se termine sur la durée maximale de 20 min."),
         NOTE("Un givrage persistant malgré des dégivrages réguliers doit faire rechercher un défaut d'étanchéité de la porte ou un apport d'humidité anormal.")],
        [H("8. Porte et alarme dA"),
         P("Un contact de porte informe le régulateur de l'ouverture de la porte. Porte ouverte, les ventilateurs de l'évaporateur sont arrêtés pour limiter l'entrée d'air chaud et humide."),
         P("Si la porte reste ouverte plus de 5 min (paramètre dOd), l'alarme **dA** est déclenchée : afficheur « dA », voyant ALARM rouge clignotant."),
         UL(["Fermer la porte et vérifier qu'aucun obstacle n'empêche sa fermeture complète.", "Contrôler le réglage du contact de porte si l'alarme apparaît porte fermée.",
             "Vérifier l'état du joint : un joint écrasé provoque givrage et alarmes HA répétées."])],
        [H("9. Conduite à tenir en cas d'alarme"),
         FIG("11.1", "Logigramme de conduite à tenir (chaque question renvoie à l'action placée dessous en cas de réponse positive)", logigramme_alarme(False), maxh="175mm")],
        p_codes(eq, "12.1"),
        p_ha(eq, "11. Alarme HA : température d'ambiance haute"),
        p_circuit(eq, "14.1"),
        p_maintenance(eq, "15.1"),
        [H("14. Historique des révisions du document"),
         tab_revisions([["v1.0", "2022-03", "Création à la mise en service"], ["v1.1", "2023-04", "Ajout du programme de maintenance préventive"],
                        ["v1.2", "2024-05", "Mise à jour du tableau des codes d'alarme et de la conduite à tenir"]]),
         P("Document établi par FrigoNord (marque fictive) pour la plateforme Atlas Frais (site fictif).")],
    ]
    return Doc("manuel_cf01", "Manuel d'utilisation et de maintenance - chambre froide positive CF-01 (FrigoNord CFP-30)", "v1.2 (2024-05)", eq, "frigonord", pages)


def manuel_cf02():
    eq = "CF-02"
    c_ho = code(FAM, "Ho")
    pages = [
        [COVER("Manuel d'utilisation et de maintenance - FrigoNord CFN-20 / GC-N60", [("Régulateur", "FrigoNord FN-R300"), ("Site", FICHES[eq]["Localisation"])])],
        [TOC(), NOTE("**Avertissement.** " + AVERT)],
        p_presentation(eq, "3.1"),
        p_securite(eq),
        [H("2 bis. Dispositif homme enfermé"),
         P("La chambre CF-02 est équipée d'une poignée intérieure de secours permettant d'ouvrir la porte de l'intérieur et d'un bouton d'appel relié au régulateur. L'appui sur le bouton déclenche l'alarme **Ho**."),
         FIG("5.1", "Emplacement du bouton d'appel et de la poignée de secours", S.plan_homme_enferme()),
         WARN("**Alarme Ho.** " + c_ho["action"])],
        p_carac(eq, "6.1"),
        p_panel(eq, "7.1", "4. Régulateur FN-R300 : face avant"),
        p_mes(eq),
        p_reglages(eq, "9.1"),
        [H("7. Dégivrage électrique : paramètres"),
         P("L'évaporateur EVN-3V est dégivré par trois résistances électriques de 1,2 kW. Les paramètres en vigueur sont ceux de la procédure proc_degivrage_cf02_v2 (version 2.0, 2025-04)."),
         TAB("10.1", "Paramètres de dégivrage CF-02 (en vigueur)", ["Paramètre", "Code", "Valeur"],
             [["Nombre de dégivrages", "dFn", "4 par 24 h"], ["Température de fin de dégivrage (S2)", "dFt", "+10 °C"],
              ["Durée maximale", "dFd", "30 min"], ["Égouttage", "dFg", "3 min"], ["Reprise des ventilateurs (S2)", "FSt", "-5 °C"],
              ["Temporisation alarmes après dégivrage", "AdF", "60 min"]]),
         P("Le dégivrage se termine dès que S2 atteint +10 °C, ou au plus tard au bout de 30 min. Suit une phase d'égouttage de 3 min, compresseur et ventilateurs arrêtés, puis le froid reprend ; les ventilateurs ne redémarrent que lorsque S2 est redescendue à -5 °C, afin de ne pas projeter de gouttelettes dans la chambre.")],
        [H("8. Déroulement d'un dégivrage"),
         FIG("11.1", "Chronogramme d'un dégivrage électrique de CF-02", S.chrono_degivrage(10, 30)),
         P("Pendant le dégivrage, l'afficheur indique « dEF » et le voyant DEF orange est allumé fixe ; pendant l'égouttage le voyant DEF clignote. Il ne s'agit pas d'une alarme."),
         NOTE("Si la sonde S2 est en défaut (E2), la fin de dégivrage se fait uniquement sur la durée maximale de 30 min.")],
        [H("9. Résistance de cadre de porte et soupape d'équilibrage"),
         P("En froid négatif, l'humidité de l'air peut geler sur le cadre de porte et bloquer l'ouverture. Une résistance chauffante de cadre de porte, alimentée en permanence, évite ce phénomène."),
         P("La soupape d'équilibrage compense la dépression qui se crée après la fermeture de la porte (refroidissement de l'air entré). Une soupape givrée rend la porte difficile à ouvrir et peut écraser le joint."),
         UL(["Contrôler mensuellement l'absence de glace sur le cadre et la soupape.", "Un cadre de porte givré indique une résistance défectueuse : consigner et contrôler sa continuité.",
             "Ne jamais forcer une porte bloquée par la glace : utiliser la procédure de déblocage du site."])],
        p_codes(eq, "13.1"),
        p_ha(eq, "11. Alarme HA : température d'ambiance haute"),
        [H("12. Alarme Ho : homme enfermé"),
         WARN("**Priorité absolue.** L'alarme Ho signifie qu'une personne a actionné le bouton d'appel à l'intérieur de la chambre."),
         OL(["Se rendre immédiatement à la chambre CF-02 et ouvrir la porte.", "Porter assistance à la personne et prévenir le responsable et, si nécessaire, les secours.",
             "Réarmer l'alarme uniquement après vérification sur place, par appui long sur SET.", "Consigner l'événement dans l'historique."]),
         P(f"Signalisation : {c_ho['voyant']}."),
         P("Un essai mensuel du bouton d'appel est réalisé conformément à la consigne fiche_securite_homme_enferme_cf02.")],
        p_circuit(eq, "16.1", "13. Schéma frigorifique"),
        p_maintenance(eq, "17.1", "14. Maintenance préventive"),
        [H("15. Diagnostic du givrage de l'évaporateur"),
         FIG("18.1", "Aspect d'un évaporateur pris en glace", S.evaporateur_givre()),
         UL(["Givre uniforme et fin : normal entre deux dégivrages.", "Givre épais en partie haute : fin de dégivrage trop précoce, sonde S2 mal positionnée ou résistance hors service.",
             "Glace dans le bac de récupération : résistance de bac ou d'écoulement défaillante.", "Givrage rapide après dégivrage : porte mal fermée, joint défectueux, apport d'humidité."]),
         P("Un givrage récurrent provoque des alarmes HA répétées. Il doit faire l'objet d'un ticket si les contrôles ci-dessus ne permettent pas d'en trouver la cause.")],
        [H("16. Pièces de rechange"),
         TAB("19.1", "Pièces de rechange courantes CF-02 (références FrigoNord fictives)", ["Référence", "Désignation", "Quantité conseillée"],
             [["FN-S10K-15", "Sonde NTC 10 kΩ, câble 1,5 m (S1 ou S2)", "2"], ["FN-RD-1200", "Résistance de dégivrage 1,2 kW", "1"],
              ["FN-RCP-20", "Résistance de cadre de porte CFN-20", "1"], ["FN-JP-150", "Joint de porte panneaux 150 mm", "1"],
              ["FN-VE-300", "Moto-ventilateur évaporateur EVN-3V", "1"], ["FN-FD-08", "Filtre déshydrateur", "1"],
              ["FN-R300", "Régulateur électronique", "1"]])],
        [H("17. Historique des révisions du document"),
         tab_revisions([["v1.0", "2021-09", "Création à la mise en service"], ["v2.0", "2023-06", "Ajout du chapitre dégivrage (paramètres de la procédure v1.0)"],
                        ["v2.1", "2025-04", "Paramètres de dégivrage alignés sur la procédure proc_degivrage_cf02_v2 (+10 °C / 30 min)"]])],
    ]
    return Doc("manuel_cf02", "Manuel d'utilisation et de maintenance - chambre froide négative CF-02 (FrigoNord CFN-20)", "v2.1 (2025-04)", eq, "frigonord", pages)


def manuel_regulateur():
    eqs = ["CF-01", "CF-02"]
    pages = [
        [COVER("Notice technique du régulateur électronique pour chambres froides", [("Profils", "positif (CF-01) / négatif (CF-02)")])],
        [TOC(), NOTE("Cette notice décrit le régulateur FN-R300 tel qu'installé sur les chambres CF-01 et CF-02 du site Atlas Frais.")],
        [H("1. Présentation"),
         P("Le FN-R300 est un régulateur électronique pour chambres froides à une sonde d'ambiance (S1) et une sonde d'évaporateur (S2). Il commande le compresseur, les ventilateurs de l'évaporateur et le dégivrage, et gère les alarmes de température, de porte, de pression et de sécurité des personnes."),
         UL(["Alimentation 230 V ; 3 relais de puissance (compresseur, ventilateurs, dégivrage) et 1 relais d'alarme.", "2 entrées de sonde NTC 10 kΩ à 25 °C.",
             "3 entrées numériques : contact de porte, bouton homme enfermé, chaîne de sécurité HP/BP.", "Journal des 50 dernières alarmes avec date et durée.",
             "Mémorisation de la température maximale lors d'une coupure d'alimentation (alarme PF)."])],
        [H("2. Face avant et voyants"),
         FIG("4.1", "Face avant du FN-R300", S.panel_fnr300("-20", {"COMP": True, "FAN": True}, eq="CF-02"), maxh="85mm"),
         TAB("4.1", "Signification des voyants", ["Voyant", "Couleur", "Fixe", "Clignotant"],
             [["COMP", "vert", "compresseur en marche", "anti-court-cycle"], ["FAN", "vert", "ventilateurs en marche", "ventilateurs en attente"],
              ["DEF", "orange", "dégivrage (dEF)", "égouttage"], ["ALARM", "rouge", "défaut E1, E2, HP, LP", "HA, LA, dA, Ho, PF"]])],
        [H("3. Bornier de raccordement"),
         FIG("5.1", "Bornier du FN-R300", S.bornier(BORNES, "Bornier FN-R300 (vue de dessous)")),
         TAB(None, "", ["Bornes", "Fonction"], [["1-2", "Alimentation 230 V"], ["3 / 4 / 5", "Sorties compresseur / ventilateurs / dégivrage"], ["6", "Relais d'alarme (report)"],
                                               ["7-8", "Sonde d'ambiance S1"], ["9-10", "Sonde évaporateur S2"], ["11", "Contact de porte"], ["12", "Bouton homme enfermé (CF-02)"], ["13", "Chaîne de sécurité HP/BP"]])],
        [H("4. Navigation dans les menus"),
         UL(["Appui court sur SET : affichage de la consigne SP ; ▲/▼ pour modifier ; SET pour valider.", "Appui long (3 s) sur SET : accès au menu des paramètres (code d'accès technicien).",
             "Appui long (3 s) sur DEF : déclenchement manuel d'un dégivrage.", "Appui simultané ▲ + ▼ : affichage de la température S2.",
             "Appui sur une touche quelconque : acquittement du buzzer (le code reste affiché tant que la cause persiste).", "Sans action pendant 30 s, l'afficheur revient à la température."]),
         P("L'accès au menu des paramètres est protégé par un code technicien communiqué uniquement au personnel de maintenance habilité.")],
        [H("5. Profils positif et négatif"),
         P("Deux jeux de paramètres d'usine sont disponibles. Le profil positif (dégivrage naturel) équipe CF-01 ; le profil négatif (dégivrage électrique, alarme homme enfermé active) équipe CF-02."),
         TAB(None, "", ["Fonction", "Profil positif (CF-01)", "Profil négatif (CF-02)"],
             [["Dégivrage", "naturel (arrêt compresseur)", "électrique (résistances)"], ["Égouttage", "sans objet", "3 min"], ["Reprise ventilateurs", "immédiate", "S2 <= -5 °C"],
              ["Entrée homme enfermé", "inactive", "active (alarme Ho)"], ["Résistance de cadre de porte", "non", "oui (permanente)"]])],
        [H("6. Paramètres"), tab_params("8.1", eqs)],
        [H("7. Modes de dégivrage"),
         P("**Dégivrage naturel (dFy = 0).** Le compresseur est arrêté ; les ventilateurs continuent de souffler l'air de la chambre sur l'évaporateur. Fin sur S2 = dFt ou sur durée dFd."),
         P("**Dégivrage électrique (dFy = 1).** Le compresseur et les ventilateurs sont arrêtés et les résistances alimentées. Fin sur S2 = dFt ou sur durée dFd, puis égouttage dFg et reprise des ventilateurs lorsque S2 <= FSt."),
         P("En cas de défaut de la sonde S2 (E2), la fin de dégivrage se fait sur la seule durée dFd."),
         NOTE("Le dégivrage est signalé par le code dEF et le voyant DEF orange : il s'agit d'une information de fonctionnement normal.")],
        [H("8. Codes d'alarme"),
         TAB("10.1", "Liste complète des codes du FN-R300", ["Code", "Libellé", "Cause probable", "Action recommandée", "Voyant"],
             [[c["code"], c["libelle"], c["cause"], c["action"], c["voyant"]] for c in codes_pour("CF-01") + [code(FAM, "Ho")]], ["7%", "20%", "24%", "35%", "14%"])],
        [H("9. Réarmement et journal d'alarmes"),
         UL(["HA, LA, dA, E1, E2 : disparition automatique du code lorsque la cause disparaît.", "HP, LP : réarmement manuel du pressostat, uniquement après identification de la cause.",
             "Ho : réarmement par appui long sur SET après vérification sur place.", "PF : affichage de la durée de coupure et de la température maximale atteinte, acquittement par SET."]),
         P("Le journal d'alarmes (menu LOG) conserve les 50 derniers événements : code, date, heure, durée et température. Il doit être consulté avant tout diagnostic.")],
        [H("10. Caractéristique des sondes NTC"),
         TAB("12.1", "Résistance d'une sonde NTC 10 kΩ en fonction de la température (valeurs typiques)", ["Température (°C)", "Résistance (kΩ)"],
             [["-40", "≈ 248"], ["-30", "≈ 135"], ["-20", "≈ 77,5"], ["-10", "≈ 46,3"], ["0", "≈ 28,7"], ["+10", "≈ 18,4"], ["+25", "10,0"]]),
         NOTE("Valeurs calculées par le modèle R = R25 · exp[B (1/T − 1/T25)] avec R25 = 10 kΩ et B = 3435 K ; l'écart avec la courbe réelle de la sonde peut atteindre quelques kΩ aux basses températures. Une sonde coupée (résistance infinie) ou en court-circuit (≈ 0 Ω) provoque l'alarme E1 (S1) ou E2 (S2).")],
    ]
    return Doc("manuel_regulateur_fnr300", "Régulateur FrigoNord FN-R300 - notice technique", "v3.0 (2024-01)", "CF-01 ; CF-02", "frigonord", pages)


def codes_alarme():
    rows = [[c["code"], c["libelle"], c["equipements"], c["cause"], c["action"]] for c in __import__("ref").CODES[FAM]]
    pages = [
        [H("Aide-mémoire des codes d'alarme FN-R300"),
         TAB("1.1", "Codes d'alarme du régulateur FN-R300 (chambres froides CF-01 et CF-02)", ["Code", "Libellé", "Équip.", "Cause probable", "Action recommandée"], rows, ["7%", "19%", "10%", "24%", "40%"])],
        [H("Voyants associés"),
         TAB("2.1", "Voyant et état associés à chaque code", ["Code", "Voyant"], [[c["code"], c["voyant"]] for c in __import__("ref").CODES[FAM]]),
         WARN("**Rappel.** Ne jamais réarmer un pressostat HP ou BP sans cause identifiée. En cas d'alarme Ho, ouvrir immédiatement la porte de CF-02."),
         P("Le code LP signale le déclenchement du pressostat basse pression, noté BP sur les schémas."),
         P("Cet aide-mémoire concerne uniquement les régulateurs FN-R300 des chambres froides. D'autres équipements du site utilisent des codes semblables avec un sens différent.")],
    ]
    return Doc("codes_alarme_fnr300", "Aide-mémoire des codes d'alarme FN-R300", "v3.0 (2024-01)", "CF-01 ; CF-02", "frigonord", pages)


def schema_frigo(eq, version):
    return Doc(f"schema_frigorifique_{eq.lower().replace('-', '')}", f"Schéma frigorifique {eq}", version, eq, "frigonord", [[
        H(f"Schéma frigorifique - {eq}"),
        FIG("1.1", f"Schéma frigorifique de {eq} avec repères", S.circuit_frigo(eq)),
        TAB(None, "", ["Repère", "Composant", "Repère", "Composant"],
            [["1", "Compresseur", "7", "Électrovanne liquide"], ["2", f"Pressostat HP ({'25' if eq == 'CF-02' else '16'} bar rel., réarmement manuel)", "8", "Détendeur thermostatique"],
             ["3", "Condenseur à air", "9", "Évaporateur"], ["4", "Réservoir de liquide", "10", "Sonde d'ambiance S1"], ["5", "Filtre déshydrateur", "11", "Sonde évaporateur S2"],
             ["6", "Voyant liquide", "12", f"Pressostat BP ({'0,3' if eq == 'CF-02' else '0,5'} bar rel.)"]]
            + ([["13", "Résistances de dégivrage 3 x 1,2 kW", "", ""]] if eq == "CF-02" else [])),
        P(f"Fluide : {FICHES[eq]['Fluide frigorigène']}. Schéma redessiné par l'équipe maintenance à partir du dossier de mise en service.")]])


def schema_electrique_cf02():
    return Doc("schema_electrique_cf02", "Schéma électrique CF-02 (puissance et commande)", "v1.0 (2021-09)", "CF-02", "frigonord", [
        [H("Schéma électrique CF-02 - circuit de puissance"),
         FIG("1.1", "Circuit de puissance de CF-02", S.schema_unifilaire("Puissance 400/230 V", [
             ("Q1", ["Disjoncteur", "Contacteur KM1"], "Compresseur"), ("Q2", ["Disjoncteur", "Contacteur KM2"], "Ventil. évap. x3"),
             ("Q3", ["Disjoncteur", "Contacteur KM3"], "Résist. 3x1,2 kW"), ("Q4", ["Disjoncteur"], "Résist. cadre"), ("Q5", ["Disjoncteur"], "Ventil. condens.")])),
         P("KM1 est commandé par la sortie compresseur du FN-R300 (borne 3), KM2 par la sortie ventilateurs (borne 4), KM3 par la sortie dégivrage (borne 5). La résistance de cadre de porte est alimentée en permanence.")],
        [H("Schéma électrique CF-02 - circuit de commande"),
         FIG("2.1", "Circuit de commande de CF-02", S.schema_unifilaire("Commande : entrées et sorties du FN-R300", [
             ("B7-8", ["Sonde S1"], "FN-R300 entrée S1"), ("B9-10", ["Sonde S2"], "FN-R300 entrée S2"), ("B11", ["Contact porte"], "Entrée porte"),
             ("B12", ["Bouton appel"], "Entrée Ho"), ("B13", ["Pressostat HP", "Pressostat BP"], "Chaîne sécurité"), ("B6", ["Relais alarme"], "Buzzer / report")], rails=("Bornier", "Commun"))),
         P("Repères de bornes identiques à ceux de la notice FN-R300 (figure 5.1). Les sondes S1 et S2 sont raccordées directement au régulateur, jamais au circuit 230 V. Toute intervention se fait après consignation.")]], scan=True)


def proc_degivrage(version_num):
    v1 = version_num == 1
    fin, duree = (15, 45) if v1 else (10, 30)
    version = "v1.0 (2023-06)" if v1 else "v2.0 (2025-04)"
    p1 = [H(f"Procédure de réglage du dégivrage - CF-02"),
          TAB(None, "", ["Rubrique", "Contenu"], [["Objet", "Régler les paramètres de dégivrage électrique du régulateur FN-R300 de la chambre froide négative CF-02"],
                                                  ["Domaine", "Chambre froide CF-02 uniquement"], ["Intervenant", "Technicien froid"], ["Version", version]]),
          H2("Sécurité"),
          UL(["Travail en ambiance négative : EPI grand froid, ne pas rester seul dans la chambre.", "Le réglage se fait depuis la face avant ; aucune intervention sur le circuit frigorifique n'est nécessaire.",
              "Vérifier le fonctionnement du bouton d'appel homme enfermé avant d'entrer."])]
    if not v1:
        p1.insert(2, NOTE("**Cette version annule et remplace la version 1.0 (2023-06).** Motif : la fin de dégivrage à +15 °C et la durée de 45 min entraînaient une remontée de température de la chambre et une consommation excessive, sans amélioration du dégivrage."))
    p2 = [H("Étapes de réglage"),
          OL(["Accéder au menu des paramètres (appui long sur SET, code technicien).", f"Régler dFn (nombre de dégivrages) à 4 par 24 h.",
              f"Régler dFt (température de fin de dégivrage, sonde S2) à **+{fin} °C**.", f"Régler dFd (durée maximale) à **{duree} min**.",
              "Régler dFg (égouttage) à 3 min." + ("" if v1 else " Régler FSt (reprise des ventilateurs) à -5 °C."), "Valider et quitter le menu."]),
          FIG("2.1", f"Chronogramme du dégivrage (fin à +{fin} °C, durée maximale {duree} min)", S.chrono_degivrage(fin, duree), maxh="90mm")]
    if v1:
        p3 = [H("Contrôle après réglage"),
              OL(["Lancer un dégivrage manuel (appui long sur DEF).", "Vérifier l'allumage du voyant DEF orange et l'affichage dEF.",
                  f"Vérifier la fin du dégivrage à S2 = +{fin} °C ou au bout de {duree} min.", "Contrôler visuellement que l'évaporateur est entièrement dégivré.",
                  "Noter les valeurs réglées dans l'historique de CF-02."]),
              SIGN()]
    else:
        p3 = [H("Récapitulatif des paramètres et contrôle"),
              TAB("3.1", "Paramètres de dégivrage CF-02 en vigueur", ["Code", "Paramètre", "Valeur"],
                  [["dFn", "Nombre de dégivrages", "4 / 24 h"], ["dFt", "Fin de dégivrage (S2)", "+10 °C"], ["dFd", "Durée maximale", "30 min"],
                   ["dFg", "Égouttage", "3 min"], ["FSt", "Reprise des ventilateurs (S2)", "-5 °C"]]),
              OL(["Lancer un dégivrage manuel et vérifier la fin à S2 = +10 °C ou au bout de 30 min.", "Contrôler l'absence de givre résiduel sur l'évaporateur.",
                  "Enregistrer la modification dans l'historique de CF-02 (ancienne et nouvelle valeur)."]),
              SIGN()]
    return Doc(f"proc_degivrage_cf02_v{version_num}", f"Procédure de réglage du dégivrage CF-02 (v{version_num})", version, "CF-02", "interne", [p1, p2, p3], scan=v1)


def proc_etancheite():
    return Doc("proc_controle_etancheite_cf", "Procédure de contrôle d'étanchéité des circuits frigorifiques", "v1.1 (2024-09)", "CF-01 ; CF-02", "interne", [
        [H("Contrôle d'étanchéité des circuits frigorifiques"),
         WARN("**Réservé au personnel habilité** à la manipulation des fluides frigorigènes, équipé d'un détecteur de fuite adapté au fluide."),
         TAB(None, "", ["Rubrique", "Contenu"], [["Objet", "Rechercher les fuites de fluide frigorigène sur les circuits de CF-01 (R134a) et CF-02 (R452A)"],
                                                 ["Périodicité", "Annuelle au minimum, et selon la réglementation applicable (à vérifier) ; après toute alarme LP"],
                                                 ["Matériel", "Détecteur électronique étalonné, solution moussante, manomètres"]]),
         P("Une alarme LP (pressostat basse pression) répétée, un voyant liquide présentant des bulles ou une baisse de performance doivent déclencher un contrôle d'étanchéité sans attendre l'échéance.")],
        [H("Points de contrôle"),
         TAB("2.1", "Points de contrôle d'étanchéité", ["Zone", "Point de contrôle", "CF-01 (R134a)", "CF-02 (R452A)"],
             [["Groupe", "Raccords flare et brasures du compresseur", "oui", "oui"], ["Groupe", "Vannes de service et bouchons", "oui", "oui"],
              ["Groupe", "Filtre déshydrateur et voyant liquide", "oui", "oui"], ["Groupe", "Pressostats HP et BP (raccords capillaires)", "oui", "oui"],
              ["Liaisons", "Traversées de paroi et supports", "oui", "oui"], ["Évaporateur", "Détendeur, distributeur, coudes de l'évaporateur", "oui", "oui"],
              ["Évaporateur", "Zone des résistances de dégivrage", "non", "oui"]]),
         P("Passer le détecteur lentement (environ 2 cm/s) à moins de 5 mm des points à contrôler, en commençant par le haut des installations.")],
        [H("Enregistrement du résultat"),
         UL(["Consigner le contrôle dans l'historique de l'équipement : identifiant INT-CF01-AAAA-NNN ou INT-CF02-AAAA-NNN, date, intervenant (pseudonyme), résultat.",
             "En cas de fuite : réparation par le personnel habilité, nouveau contrôle après réparation, quantité de fluide ajoutée.",
             "Ne jamais compléter la charge sans avoir trouvé et réparé la fuite."]),
         NOTE("Le R452A est un mélange zéotrope : un complément de charge se fait obligatoirement en phase liquide."),
         SIGN()]])


def proc_condenseur():
    return Doc("proc_nettoyage_condenseur_cf", "Procédure de nettoyage des condenseurs à air", "v1.0 (2024-02)", "CF-01 ; CF-02", "interne", [
        [H("Nettoyage des condenseurs à air (GC-P35 et GC-N60)"),
         WARN("**Consigner électriquement** le groupe de condensation avant toute intervention. Le ventilateur peut démarrer sans préavis."),
         FIG("1.1", "Condenseur à air : zone d'ailettes et sens de nettoyage", S.condenseur()),
         P("Un condenseur encrassé augmente la pression de condensation et provoque le déclenchement du pressostat HP (alarme HP), en particulier par forte chaleur.")],
        [H("Étapes"),
         OL(["Consigner le groupe (séparer, condamner, vérifier l'absence de tension).", "Retirer les feuilles et débris à la main.",
             "Souffler à l'air comprimé basse pression ou brosser doucement dans le sens des ailettes, de l'intérieur vers l'extérieur.",
             "Ne pas utiliser de nettoyeur haute pression : risque de déformation des ailettes.", "Redresser les ailettes écrasées avec un peigne adapté.",
             "Déconsigner, remettre en service et vérifier la rotation du ventilateur."]),
         P("**Lien avec l'alarme HP.** Après un déclenchement HP, le pressostat est réarmé manuellement **uniquement après avoir identifié la cause** : le plus souvent un condenseur encrassé (le nettoyer) ou un ventilateur en défaut (le contrôler). Si l'alarme réapparaît, faire intervenir un technicien habilité."),
         SIGN()]])


def proc_sonde():
    return Doc("proc_remplacement_sonde_fnr300", "Procédure de contrôle et remplacement des sondes S1/S2 (FN-R300)", "v1.0 (2024-03)", "CF-01 ; CF-02", "interne", [
        [H("Contrôle et remplacement des sondes S1 et S2"),
         TAB(None, "", ["Alarme", "Sonde", "Conséquence"], [["E1", "S1 ambiance", "Régulation en mode secours : cycle fixe 15 min marche / 15 min arrêt"],
                                                           ["E2", "S2 évaporateur", "Fin de dégivrage uniquement sur durée maximale"]]),
         P("Les alarmes E1 et E2 sont signalées par le voyant ALARM rouge fixe. Elles concernent exclusivement les sondes de température du régulateur FN-R300 des chambres froides."),
         NOTE("En mode secours (E1), la température n'est plus régulée précisément : surveiller la chambre avec un thermomètre indépendant jusqu'au remplacement.")],
        [H("Contrôle de la sonde"),
         FIG("2.1", "Bornier FN-R300 : raccordement des sondes S1 (bornes 7-8) et S2 (bornes 9-10)", S.bornier(BORNES[6:10], "Entrées sondes FN-R300"), maxh="60mm"),
         TAB("2.1", "Valeurs de contrôle d'une sonde NTC 10 kΩ (B = 3435 K, cf. tableau 12.1 de manuel_regulateur_fnr300)", ["Température de la sonde", "Résistance attendue"],
             [["-20 °C", "≈ 77,5 kΩ"], ["0 °C (eau + glace)", "≈ 28,7 kΩ"], ["+25 °C", "10,0 kΩ"], ["Sonde coupée", "infinie"], ["Court-circuit", "≈ 0 Ω"]]),
         OL(["Consigner le régulateur.", "Déconnecter la sonde du bornier.", "Mesurer la résistance et la comparer au tableau 2.1 (mesure à 0 °C dans un mélange eau-glace)."])],
        [H("Remplacement et essai"),
         OL(["Remplacer la sonde par une sonde NTC 10 kΩ (référence FN-S10K-15).", "Positionner S1 dans le flux d'air de reprise, à l'écart de la porte ; positionner S2 dans les ailettes de l'évaporateur, à l'endroit où le givre disparaît en dernier.",
             "Rebrancher, déconsigner et vérifier la disparition du code E1 ou E2.", "Comparer la température affichée à un thermomètre de référence (écart admis ±0,5 K).", "Enregistrer l'intervention dans l'historique."]),
         SIGN()]])


def fiche_fluide(fl, eq):
    zeo = fl == "R452A"
    return Doc(f"fiche_securite_{fl.lower()}", f"Fiche de sécurité interne - fluide {fl} ({eq})", "v1.0 (2024-01)", eq, "interne", [
        [H(f"Fiche de sécurité interne - {fl}"),
         NOTE("Fiche interne de synthèse. Elle ne remplace pas la fiche de données de sécurité (FDS) du fournisseur, qui fait foi et doit être disponible sur site."),
         TAB("1.1", f"Dangers principaux et mesures - {fl}", ["Danger", "Description", "Mesure"],
             [["Asphyxie", "Gaz plus lourd que l'air : en cas de fuite importante dans un local fermé ou en point bas, il remplace l'oxygène", "Ventiler, évacuer le local, ne pas descendre en fosse"],
              ["Brûlure par le froid", "Le liquide qui s'évapore provoque des gelures au contact de la peau et des yeux", "Gants et lunettes de protection"],
              ["Décomposition thermique", "Au contact d'une flamme ou d'une surface très chaude, formation de produits toxiques et corrosifs", "Pas de flamme ni de travaux par point chaud sans récupération préalable du fluide"],
              ["Pression", "Bouteilles et circuits sous pression", "Stocker les bouteilles debout, à l'abri de la chaleur, robinet protégé"]]),
         P(f"Classe de sécurité indiquée par le fournisseur : à vérifier sur la FDS. Équipement concerné : {eq}." + (" Mélange zéotrope : charge en phase liquide uniquement." if zeo else ""))],
        [H("Conduite à tenir"),
         H2("En cas de fuite"), OL(["Évacuer et ventiler le local.", "Prévenir le responsable de maintenance.", "Ne pas tenter de colmater une fuite sous pression ; faire intervenir le personnel habilité."]),
         H2("Premiers secours"), UL(["Inhalation : sortir la victime à l'air libre et alerter les secours.", "Contact avec la peau ou les yeux : rincer abondamment à l'eau tiède, ne pas frotter, consulter un médecin.",
                                     "Se référer à la FDS du fournisseur pour toute information complémentaire."]),
         H2("Stockage des bouteilles"), UL(["Local ventilé, à l'écart des sources de chaleur.", "Bouteilles arrimées, chapeau de protection en place.", "Bouteilles de récupération clairement identifiées."])]])


def fiche_homme_enferme():
    return Doc("fiche_securite_homme_enferme_cf02", "Consigne de sécurité - dispositif homme enfermé CF-02", "v1.0 (2023-01)", "CF-02", "interne", [[
        H("Consigne de sécurité - homme enfermé (CF-02)"),
        WARN("**Alarme Ho : priorité absolue.** Ouvrir immédiatement la porte de la chambre CF-02 et porter assistance."),
        FIG("1.1", "Emplacement du bouton d'appel et de la poignée de secours intérieure", S.plan_homme_enferme(), maxh="75mm"),
        OL(["À l'alarme Ho (voyant ALARM rouge clignotant, buzzer continu), se rendre immédiatement à CF-02.", "Ouvrir la porte, porter assistance, prévenir le responsable et si nécessaire les secours.",
            "Réarmer l'alarme sur le FN-R300 uniquement après vérification sur place (appui long sur SET).", "Consigner l'événement dans l'historique de CF-02."]),
        H2("Essai mensuel"),
        P("Chaque mois, un technicien froid accompagné d'une seconde personne actionne le bouton d'appel depuis l'intérieur, vérifie le déclenchement de l'alarme Ho et du buzzer, puis teste la poignée de secours. Le résultat est enregistré dans l'historique.")]])


def historique(eq, rows, pages_split, intro):
    hd = ["Intervention", "Date", "Intervenant", "Code", "Constat", "Action", "Durée", "Ticket"]
    w = ["14%", "9%", "10%", "6%", "25%", "24%", "6%", "6%"]
    pages, i = [], 0
    for k, n in enumerate(pages_split):
        blocs = []
        if n == 0:
            pages.append(blocs)
            continue
        if k == 0:
            blocs += [H(f"Historique des interventions - {eq}"), P(intro)]
            blocs += [TAB("1.1", f"Interventions sur {eq} (2025-2026)", hd, rows[i:i + n], w)]
        else:
            blocs += [H2("Suite du tableau 1.1"), TAB(None, "", hd, rows[i:i + n], w)]
        i += n
        pages.append(blocs)
    return pages


def historique_cf01():
    rows = [["INT-CF01-2025-001", "2025-01-14", "Technicien F1", "-", "Maintenance préventive annuelle", "Contrôle d'étanchéité conforme, essai des pressostats, nettoyage condenseur", "3 h", "-"],
            ["INT-CF01-2025-002", "2025-06-03", "Technicien F2", "HA", "Alarme HA à +9,8 °C : porte restée entrouverte (palette)", "Porte refermée, joint contrôlé, produits évalués selon procédure qualité", "1 h", "-"],
            ["INT-CF01-2025-003", "2025-09-22", "Technicien F1", "E1", "Sonde S1 coupée (résistance infinie), mode secours actif", "Sonde S1 remplacée (FN-S10K-15), écart 0,2 K avec la référence", "1,5 h", "-"],
            ["INT-CF01-2026-001", "2026-02-10", "Technicien F2", "HP", "Déclenchement HP : condenseur très encrassé (feuilles)", "Nettoyage condenseur selon procédure, réarmement HP après contrôle du ventilateur", "2 h", "-"],
            ["INT-CF01-2026-002", "2026-07-18", "Technicien F1", "HA", "Alarme HA à +10,6 °C après chargement de produits chauds", "Aucun défaut technique ; rappel de la consigne de pré-refroidissement", "0,5 h", "-"],
            ["INT-CF01-2026-003", "2026-10-05", "Technicien F2", "-", "Maintenance préventive", "Contrôles mensuels et trimestriels conformes", "2 h", "-"]]
    pages = historique("CF-01", rows, [4, 2], "Extrait du registre de maintenance (données fictives, identiques à celles du service de maintenance accessible via MCP). Aucun ticket n'est ouvert sur CF-01 à la date d'édition.")
    pages[1] += [P("**Synthèse.** 6 interventions ; alarmes HA liées à l'exploitation (porte, chargement), pas de défaut récurrent du groupe. Aucun ticket ouvert.")]
    return Doc("historique_cf01", "Historique des interventions CF-01 (2025-2026)", "v2026-11", "CF-01", "interne", pages)


def historique_cf02():
    rows = [["INT-CF02-2025-001", "2025-02-11", "Technicien F1", "-", "Maintenance préventive annuelle", "Contrôles conformes, résistances de dégivrage 5,2 A chacune", "3 h", "-"],
            ["INT-CF02-2025-002", "2025-04-15", "Technicien F2", "-", "Application de la procédure de dégivrage v2.0", "dFt +15 -> +10 °C ; dFd 45 -> 30 min ; FSt réglé à -5 °C", "1 h", "-"],
            ["INT-CF02-2025-003", "2025-08-07", "Technicien F1", "LP", "Déclenchement LP, bulles au voyant liquide", "Fuite sur raccord flare détectée et réparée par personnel habilité, contrôle conforme", "4 h", "-"],
            ["INT-CF02-2025-004", "2025-11-20", "Technicien F2", "Ho", "Essai mensuel du dispositif homme enfermé", "Alarme Ho et buzzer conformes, poignée de secours fonctionnelle", "0,5 h", "-"],
            ["INT-CF02-2026-001", "2026-03-02", "Technicien F1", "HA", "Alarme HA à -14 °C, évaporateur pris en glace", "Dégivrage manuel, contrôle position S2, joint de porte vérifié", "2 h", "-"],
            ["INT-CF02-2026-002", "2026-09-14", "Technicien F2", "HA", "Alarmes HA répétées (3 en 10 jours), givrage récurrent", "Ouverture d'un ticket pour investigation", "1 h", "TCK-2026-0012"],
            ["INT-CF02-2026-003", "2026-11-03", "Technicien F1", "dEF", "Dégivrage anormalement long (fin sur durée 30 min), pas d'alarme E2", "Mesure S2 conforme ; résistance n°2 suspectée, investigation en cours", "1,5 h", "TCK-2026-0012"]]
    pages = historique("CF-02", rows, [3, 3, 1], "Extrait du registre de maintenance (données fictives, identiques au service de maintenance MCP).")
    pages[2] += [H2("Tickets ouverts"),
                 TAB(None, "", ["Ticket", "Titre", "Statut", "Priorité"], [["TCK-2026-0012", "Givrage récurrent de l'évaporateur après dégivrage", "ouvert", "haute"]]),
                 P("**Synthèse.** Le givrage récurrent constaté depuis mars 2026 fait l'objet du ticket TCK-2026-0012. Hypothèses en cours : résistance de dégivrage défaillante, position de la sonde S2.")]
    return Doc("historique_cf02", "Historique des interventions CF-02 (2025-2026)", "v2026-11", "CF-02", "interne", pages)


def documents():
    return [manuel_cf01(), manuel_cf02(), manuel_regulateur(), codes_alarme(), schema_frigo("CF-01", "v1.0 (2022-03)"),
            schema_frigo("CF-02", "v1.0 (2021-09)"), schema_electrique_cf02(), proc_degivrage(1), proc_degivrage(2), proc_etancheite(),
            proc_condenseur(), proc_sonde(), fiche_fluide("R134a", "CF-01"), fiche_fluide("R452A", "CF-02"), fiche_homme_enferme(),
            historique_cf01(), historique_cf02()]


PHOTOS = {
    "photo_afficheur_cf01_ha": dict(panel=lambda: S.panel_fnr300("HA", {"COMP": True, "FAN": True, "ALARM": True}, blink=("ALARM",), eq="CF-01"), angle=-3, flou=0.7),
    "photo_afficheur_cf02_def": dict(panel=lambda: S.panel_fnr300("dEF", {"DEF": True}, eq="CF-02"), angle=2.5, flou=0.8),
    # illustration (aucune photo libre trouvée) : évaporateur givré mis en scène
    "photo_evaporateur_givre": dict(panel=lambda: S.evaporateur_scene(), angle=-1.5, flou=1.1, plein_cadre=True),
}
