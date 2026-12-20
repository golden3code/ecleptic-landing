"""Parcours du site coachs. Les illustrations ne sont chargées qu’une fois disponibles."""
from pathlib import Path
import site_coachs as C

F = C.HOME + "fonctionnalites/"
# Intitulé, promesse, exemple, trois étapes, condition, guide, écran à illustrer.
FONCTIONS = {
    "programmes": ("Programmes", "Une semaine à réutiliser, une séance pour chacun.",
        "Léa dispose de 30 minutes ce soir. Tu gardes la semaine type et raccourcis uniquement sa séance du mardi.",
        ("Compose ta séance en précisant séries, charges et repos.", "Copie ta semaine et ajuste les charges à l’élève.", "Relis le jour et le destinataire avant l’envoi."),
        "L’enregistrement en bibliothèque conserve un modèle. L’élève le reçoit quand tu lui envoies la séance.",
        "creer-programme-personnalise-client", "Éditeur de séance avec séries, charges et repos"),
    "suivi": ("Suivi des élèves", "Prépare ta séance avec la semaine de ton élève.",
        "Léa a partagé sa nuit de 4 h 10. Tu lui demandes comment elle se sent et vous décidez ensemble de décaler la séance.",
        ("Ouvre la fiche de ton élève.", "Rapproche ses séances de son ressenti et des nuits partagées.", "Discutez de ce qui reste faisable cette semaine."),
        "Ton élève choisit ce qu’il partage et peut retirer son accord. Une mesure isolée ne donne pas la cause de sa fatigue.",
        "suivre-client-a-distance", "Fiche élève et évolution des données partagées"),
    "paiements": ("Paiements et factures", "Du pack réservé à la facture réglée.",
        "Pour un pack de 200 € payé en ligne, les frais de service sont de 2 €. Les frais Stripe s’ajoutent à ce montant.",
        ("Choisis le pack et vérifie le montant avec ton élève.", "Propose le règlement en ligne après avoir relié Stripe.", "Vérifie le statut du paiement et retrouve la facture."),
        C.FEES_FAQ[1], "facture-coach-sportif", "Paiement d’un pack et facture associée"),
    "nutrition": ("Nutrition", "Une recette que ton élève peut refaire.",
        "Léa déjeune au bureau jeudi. Vous retenez une recette qu’elle peut préparer la veille et emporter froide.",
        ("Repère les contraintes de la semaine.", "Choisis des recettes et compose un plan.", "Fais le point sur les repas que ton élève a partagés."),
        "Reste dans le cadre de tes qualifications. Ton élève choisit s’il partage son journal alimentaire.",
        "coach-sportif-nutrition-droit", "Plan alimentaire et aperçu d’une recette"),
    "agenda": ("Agenda et réservation", "Ouvre les créneaux que tu peux assurer.",
        "Tu réserves le mardi soir au suivi à distance. Tu proposes un premier rendez-vous en salle jeudi à 18 h.",
        ("Définis tes disponibilités.", "Indique le format et la durée de la séance.", "Vérifie la demande avant de confirmer le rendez-vous."),
        "Pour que tes visiteurs trouvent les créneaux, vérifie la réservation sur ta page publique.",
        "seance-essai-coach-sportif", "Agenda hebdomadaire et demande de réservation"),
    "messagerie": ("Messagerie", "Garde la discussion près de la séance.",
        "« Je dois partir à 19 h. On fait plus court ? » Tu réponds à Léa puis tu modifies la durée prévue dans son programme.",
        ("Ouvre la conversation de l’élève.", "Précise ensemble le changement souhaité.", "Confirme la nouvelle heure dans le fil."),
        "L’accès d’un assistant aux messages demande un accord spécifique de l’élève majeur, révocable.",
        "fideliser-clients-coaching-sportif", "Conversation sur un changement de séance"),
    "bilans": ("Bilans et questionnaires", "Pose les bonnes questions avant le prochain cycle.",
        "Sur trois séances prévues, deux ont eu lieu. Au bilan, Léa explique que le mercredi est devenu impossible.",
        ("Prépare tes questions sur le cycle écoulé.", "Demande à l’élève de répondre dans l’appli.", "Reprenez les réponses ensemble et déplacez la séance."),
        "Demande uniquement les informations utiles au suivi. Explique à l’élève à quoi elles servent.",
        "bilan-mensuel-client-coaching", "Questionnaire de fin de semaine et réponses"),
    "page-publique": ("Page publique", "Présente tes séances avant le premier appel.",
        "Une personne cherche un cours individuel. Elle voit où tu travailles, ce que comprend la séance et comment te joindre.",
        ("Présente ton approche et tes spécialités.", "Détaille tes formules et tes lieux de pratique.", "Relis ta page comme un visiteur avant de la partager."),
        "Choisis les informations professionnelles que tu souhaites rendre visibles.",
        "site-internet-coach-sportif", "Aperçu de la page publique et de ses formules"),
    "sport-map": ("Sport Map", "Rends tes séances visibles près de ta salle.",
        "À Nantes, une personne repère ton profil sur la carte et consulte la formule d’essai avant de te contacter.",
        ("Choisis ta zone de pratique.", "Vérifie ta fiche et ses spécialités.", "Réponds aux demandes qui correspondent à tes disponibilités."),
        "L’affichage dépend de tes réglages de visibilité. Aucune demande de séance n’est garantie.",
        "trouver-des-clients-coach-sportif", "Réglages de visibilité de la fiche sur la carte"),
    "appli": ("Appli de l’élève", "Ta séance suit ton élève à la salle.",
        "Léa consulte ses séries sur son téléphone. Après la séance, elle retrouve les muscles sollicités et décide de partager sa nuit.",
        ("Invite ton élève dans l’appli gratuite.", "Envoie-lui la séance depuis la console.", "Vérifiez ensemble les réglages de partage."),
        "La saisie de la nuit fonctionne sans bracelet. Les phases de sommeil demandent une montre qui les mesure.",
        "fiche-client-coach-sportif", "Séance reçue et réglages de partage côté élève"),
    "equipe": ("Équipe et studios", "Attribue un accès à chaque coach du studio.",
        "Deux coachs se partagent les créneaux du jeudi. Chacun utilise son propre accès pour préparer ses séances.",
        ("Recense les coachs qui interviennent.", "Prévois un siège ou un abonnement par coach.", "Vérifie les accès de chacun quand l’équipe change."),
        C.TEAM_FAQ[1], "coach-independant-en-salle", "Gestion des sièges et accès de l’équipe"),
    "integrations": ("Intégrations", "Relie tes réservations à tes outils.",
        "Une nouvelle réservation déclenche une mise à jour de ton tableur via Zapier. Tu limites les informations lues aux réservations.",
        ("Ouvre Connexions et API dans les réglages.", "Choisis les droits nécessaires à ton outil.", "Teste une réservation fictive et vérifie le résultat."),
        "L’API est disponible pendant l’essai. Elle ne permet pas de modifier une vente ou de déplacer de l’argent.",
        "rgpd-donnees-sante-coach-sportif", "Choix des droits de lecture, sans identifiant affiché"),
}


def intro(section, path, title, lead, actions=""):
    trail = f'<a href="{path}">{section}</a>' if path else section
    return f"""<div class="wrap passage"><nav aria-label="Fil d’Ariane"><a href="{C.HOME}">Coachs</a> / {trail}</nav>
<div class="center"><h1>{title}</h1><p class="lead">{lead}</p>{actions}</div></div>"""


def index(items):
    return '<ul class="wrap routes">' + "".join(
        f'<li><a href="{url}"><strong>{title}</strong><span>{desc}</span><b aria-hidden="true">→</b></a></li>'
        for url, title, desc in items) + '</ul>'


def steps(items):
    return '<ol class="etapes">' + "".join(f'<li>{step}</li>' for step in items) + '</ol>'


def capture(slug, alt):
    src = f"/assets/coachs/captures/{slug}.webp"
    if (Path(__file__).resolve().parents[1] / src[1:]).is_file():
        return f'<figure class="ecran"><a href="{src}"><img loading="lazy" src="{src}" alt="{alt}"></a><figcaption>{alt} · Données fictives · Agrandir</figcaption></figure>'
    return f'<figure class="ecran reserve" data-capture="{slug}"><figcaption><span class="label">Capture à venir</span>{alt}</figcaption></figure>'


def fonctions():
    lead = "De la première réservation au bilan du mois, choisis ce que tu veux faire avec ton élève."
    yield F, "Fonctionnalités pour coach sportif", lead, intro("Fonctions", "", "Les fonctions de ta console", lead) + index(
        (F + key + "/", row[0], row[1]) for key, row in FONCTIONS.items())
    for slug, (title, hook, example, actions, condition, guide, screen) in FONCTIONS.items():
        next_step = {"programmes": "suivi", "paiements": "agenda", "suivi": "bilans"}.get(slug, "programmes")
        related = f'<a class="link" href="{F}{next_step}/">{FONCTIONS[next_step][0]} →</a>'
        if slug == "integrations":
            related = '<a class="link" href="/api-coachs.html">Documentation de l’API →</a>'
        body = intro("Fonctions", F, f'{title}<br><em>{hook}</em>', C.FEATURES_BY_NAME.get(slug, screen), C.cta("fonction"))
        body += f"""<section class="wrap parcours">{capture(slug, screen)}{steps(actions)}
<div class="split"><div><p class="label">Exemple fictif</p><h2>{title}</h2><p>{example}</p></div>
<div><p class="label">À vérifier</p><p>{condition}</p><a class="link" href="{C.HOME}{guide}.html">Lire le guide associé →</a></div></div>
<div class="suite">{related}<a class="link" href="{C.PRICING}">Tarifs et conditions →</a></div></section>"""
        yield F + slug + "/", title + " pour coach sportif", hook + " " + actions[0], body


def pages():
    yield from fonctions()
