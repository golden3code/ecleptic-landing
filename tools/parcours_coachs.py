"""Parcours du site coachs. Les illustrations ne sont chargées qu’une fois disponibles."""
from pathlib import Path
import site_coachs as C
import outils_coachs

F = C.HOME + "fonctionnalites/"
# Ces quatre fonctions n'ont pas de tuile sur l'accueil. Leur introduction
# reste indépendante de la légende de la capture.
INTRO_FONCTIONS = {
    **C.FEATURES_BY_NAME,
    "sport-map": "Réglages de visibilité de la fiche sur la carte",
    "appli": "Séance reçue et réglages de partage côté élève",
    "equipe": "Gestion des sièges et accès de l’équipe",
    "integrations": "Choix des droits de lecture, sans identifiant affiché",
}
# Intitulé, promesse, exemple, trois étapes, condition, guide, légende, texte alternatif.
FONCTIONS = {
    "programmes": ("Programmes", "Une semaine à réutiliser, une séance pour chacun.",
        "Léa dispose de 30 minutes ce soir. Tu gardes la semaine type et raccourcis uniquement sa séance du mardi.",
        ("Compose ta séance en précisant séries, charges et repos.", "Copie ta semaine et ajuste les charges à l’élève.", "Relis le jour et le destinataire avant l’envoi."),
        "L’enregistrement en bibliothèque conserve un modèle. L’élève le reçoit quand tu lui envoies la séance.",
        "creer-programme-personnalise-client", "La séance « Haut du corps A »",
        "Quatre séries de développé couché avec les répétitions, la charge, le RPE et le temps de repos"),
    "suivi": ("Suivi des élèves", "Prépare ta séance avec la semaine de ton élève.",
        "Léa a partagé sa nuit de 4 h 10. Tu lui demandes comment elle se sent et vous décidez ensemble de décaler la séance.",
        ("Ouvre la fiche de ton élève.", "Rapproche ses séances de son ressenti et des nuits partagées.", "Discutez de ce qui reste faisable cette semaine."),
        "Ton élève choisit ce qu’il partage et peut retirer son accord. Une mesure isolée ne donne pas la cause de sa fatigue.",
        "suivre-client-a-distance", "Les données partagées par Paul",
        "La fiche de Paul regroupe ses mesures corporelles et les courbes de sommeil, d’alimentation et d’entraînement"),
    "paiements": ("Paiements et factures", "Du pack réservé à la facture réglée.",
        "Pour un pack de 200 € payé en ligne, les frais de service sont de 2 €. Les frais Stripe s’ajoutent à ce montant.",
        ("Choisis le pack et vérifie le montant avec ton élève.", "Propose le règlement en ligne après avoir relié Stripe.", "Vérifie le statut du paiement et retrouve la facture."),
        C.FEES_FAQ[1], "facture-coach-sportif", "L’achat d’un pack de 10 séances",
        "La conversation avec Léa confirme le paiement de 450 € et l’envoi de la facture F2026-019"),
    "nutrition": ("Nutrition", "Une recette que ton élève peut refaire.",
        "Léa déjeune au bureau jeudi. Vous retenez une recette qu’elle peut préparer la veille et emporter froide.",
        ("Repère les contraintes de la semaine.", "Choisis des recettes et compose un plan.", "Fais le point sur les repas que ton élève a partagés."),
        "Reste dans le cadre de tes qualifications. Ton élève choisit s’il partage son journal alimentaire.",
        "coach-sportif-nutrition-droit", "Le plan alimentaire « Prise de muscle · 4 repas »",
        "Les repas sont répartis sur la semaine avec des vignettes pour les recettes"),
    "agenda": ("Agenda et réservation", "Ouvre les créneaux que tu peux assurer.",
        "Tu réserves le mardi soir au suivi à distance. Tu proposes un premier rendez-vous en salle jeudi à 18 h.",
        ("Définis tes disponibilités.", "Indique le format et la durée de la séance.", "Vérifie la demande avant de confirmer le rendez-vous."),
        "Pour que tes visiteurs trouvent les créneaux, vérifie la réservation sur ta page publique.",
        "seance-essai-coach-sportif", "Les demandes de réservation dans l’agenda",
        "Les demandes en attente apparaissent en rouge parmi les créneaux de la semaine"),
    "messagerie": ("Messagerie", "Garde la discussion près de la séance.",
        "« Je dois partir à 19 h. On fait plus court ? » Tu réponds à Léa puis tu modifies la durée prévue dans son programme.",
        ("Ouvre la conversation de l’élève.", "Précise ensemble le changement souhaité.", "Confirme la nouvelle heure dans le fil."),
        "L’accès d’un assistant aux messages demande un accord spécifique de l’élève majeur, révocable.",
        "fideliser-clients-coaching-sportif", "Un message programmé pour Karim",
        "Le message prévu pour mardi matin propose d’avancer la séance de jeudi d’une heure"),
    "bilans": ("Bilans et questionnaires", "Pose les bonnes questions avant le prochain cycle.",
        "Sur trois séances prévues, deux ont eu lieu. Au bilan, Léa explique que le mercredi est devenu impossible.",
        ("Prépare tes questions sur le cycle écoulé.", "Demande à l’élève de répondre dans l’appli.", "Reprenez les réponses ensemble et déplacez la séance."),
        "Demande uniquement les informations utiles au suivi. Explique à l’élève à quoi elles servent.",
        "bilan-mensuel-client-coaching", "Le bilan de la semaine de Karim",
        "Les réponses au questionnaire indiquent son objectif, ses disponibilités et son niveau d’énergie"),
    "page-publique": ("Page publique", "Présente tes séances avant le premier appel.",
        "Une personne cherche un cours individuel. Elle voit où tu travailles, ce que comprend la séance et comment te joindre.",
        ("Présente ton approche et tes spécialités.", "Détaille tes formules et tes lieux de pratique.", "Relis ta page comme un visiteur avant de la partager."),
        "Choisis les informations professionnelles que tu souhaites rendre visibles.",
        "site-internet-coach-sportif", "Les réglages de la page publique dans la console",
        "Dans « Ma marque », le coach choisit sa présentation, ses spécialités et les formules à afficher"),
    "sport-map": ("Sport Map", "Rends tes séances visibles près de ta salle.",
        "À Nantes, une personne repère ton profil sur la carte et consulte la formule d’essai avant de te contacter.",
        ("Choisis ta zone de pratique.", "Vérifie ta fiche et ses spécialités.", "Réponds aux demandes qui correspondent à tes disponibilités."),
        "L’affichage dépend de tes réglages de visibilité. Aucune demande de séance n’est garantie.",
        "trouver-des-clients-coach-sportif", "Les réglages de Sport Map",
        "Le coach choisit sa visibilité, son emplacement et ses spécialités avec un aperçu de sa fiche"),
    "appli": ("Appli de l’élève", "Ta séance suit ton élève à la salle.",
        "Léa consulte ses séries sur son téléphone. Après la séance, elle retrouve les muscles sollicités et décide de partager sa nuit.",
        ("Invite ton élève dans l’appli gratuite.", "Envoie-lui la séance depuis la console.", "Vérifiez ensemble les réglages de partage."),
        "La saisie de la nuit fonctionne sans bracelet. Les phases de sommeil demandent une montre qui les mesure.",
        "fiche-client-coach-sportif", "L’appli de l’élève en version web",
        "Trois écrans montrent la séance du jour, le détail des séries et les réglages de partage avec le coach"),
    "equipe": ("Équipe et studios", "Attribue un accès à chaque coach du studio.",
        "Deux coachs se partagent les créneaux du jeudi. Chacun utilise son propre accès pour préparer ses séances.",
        ("Recense les coachs qui interviennent.", "Prévois un siège ou un abonnement par coach.", "Vérifie les accès de chacun quand l’équipe change."),
        C.TEAM_FAQ[1], "coach-independant-en-salle", "Les membres du studio et l’invitation en attente",
        "L’équipe utilise 3 sièges sur 50 pour les coachs et 1 sur 6 pour les assistants. Chaque membre a un statut"),
    "integrations": ("Intégrations", "Relie tes réservations à tes outils.",
        "Une nouvelle réservation déclenche une mise à jour de ton tableur via Zapier. Tu limites les informations lues aux réservations.",
        ("Ouvre Connexions et API dans les réglages.", "Choisis les droits nécessaires à ton outil.", "Teste une réservation fictive et vérifie le résultat."),
        "L’API est disponible pendant l’essai. Elle ne permet pas de modifier une vente ou de déplacer de l’argent.",
        "rgpd-donnees-sante-coach-sportif", "Les autorisations de l’assistant IA",
        "Le coach règle les droits de lecture et d’écriture de Claude pour chaque domaine, dont le sport, la nutrition et l’agenda"),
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


def capture(slug, legende, alt):
    src = f"/assets/coachs/captures/{slug}.webp"
    if (Path(__file__).resolve().parents[1] / src[1:]).is_file():
        return f"""<a href="{src}"><figure class="ecran" data-capture="{slug}">
<img loading="lazy" width="2880" height="1800" src="{src}" alt="{alt}">
<figcaption>{legende} · Données fictives · Agrandir</figcaption></figure></a>"""
    return f'<figure class="ecran reserve" data-capture="{slug}"><figcaption><span class="label">Capture à venir</span>{legende}</figcaption></figure>'


def fonctions(founders=False):
    lead = "De la première réservation au bilan du mois, choisis ce que tu veux faire avec ton élève."
    yield F, "Fonctionnalités pour coach sportif", lead, intro("Fonctions", "", "Les fonctions de ta console", lead) + index(
        (F + key + "/", row[0], row[1]) for key, row in FONCTIONS.items())
    for slug, (title, hook, example, actions, condition, guide, legende, alt) in FONCTIONS.items():
        next_step = {"programmes": "suivi", "paiements": "agenda", "suivi": "bilans"}.get(slug, "programmes")
        related = f'<a class="link" href="{F}{next_step}/">{FONCTIONS[next_step][0]} →</a>'
        if slug == "integrations":
            related = '<a class="link" href="/api-coachs.html">Documentation de l’API →</a>'
        body = intro("Fonctions", F, f'{title}<br><em>{hook}</em>', INTRO_FONCTIONS[slug])
        body += f"""<section class="wrap parcours">{capture(slug, legende, alt)}{steps(actions)}
{C.cta("fonction", accueil=True, founders=founders)}
<div class="split"><div><p class="label">Exemple fictif</p><h2>{title}</h2><p>{example}</p></div>
<div><p class="label">À vérifier</p><p>{condition}</p><a class="link" href="{C.HOME}{guide}.html">Lire le guide associé →</a></div></div>
<div class="suite">{related}<a class="link" href="{C.PRICING}">Tarifs et conditions →</a></div></section>"""
        yield F + slug + "/", title + " pour coach sportif", hook + " " + actions[0], body


def pages(founders=False):
    yield from fonctions(founders)
    yield from assistants()
    yield from metiers()
    yield from outils_coachs.pages(intro, index)
    yield changement()


IA = C.HOME + "ia/"
ASSISTANTS = {
    "Claude": ("Ajoute le connecteur depuis ta console.",
        "Avec un compte gratuit, Claude permet un seul connecteur personnalisé. En équipe, vérifie les droits de ton organisation.",
        "Dans Assistants IA, choisis Ajouter à Claude. Vérifie l’adresse proposée, puis connecte-toi à Ecleptic.",
        "Prépare trois semaines de programme pour une course Hyrox. Garde la première semaine dans ma bibliothèque.",
        "https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp"),
    "ChatGPT": ("Autorise un serveur MCP personnalisé.",
        "Sur le web, OpenAI documente la prise en charge complète pour Business, Enterprise et Edu. Vérifie ton abonnement et les autorisations de l’espace.",
        "Copie l’adresse dans Assistants IA. Ajoute le serveur MCP dans ChatGPT avec OAuth et connecte-toi à Ecleptic.",
        "Prépare deux recettes froides à emporter pour le déjeuner. Montre-moi les ingrédients avant de les enregistrer.",
        "https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt"),
    "Gemini": ("Vérifie d’abord ton pays et ton compte.",
        "Google réserve les applications personnalisées aux personnes majeures aux États-Unis, en anglais, avec un compte personnel et l’historique activé.",
        "Depuis un ordinateur, copie l’adresse dans Assistants IA. Crée une application personnalisée dans Gemini, puis relie ton compte Ecleptic.",
        "Trouve trois créneaux libres jeudi pour un bilan de 30 minutes. Attends mon choix avant de créer le rendez-vous.",
        "https://support.google.com/gemini/answer/17209137"),
}


def assistants():
    description = "Le connecteur est inclus dès l’essai. Tu utilises ton propre compte chez le fournisseur. Les accès dépendent de son offre et de ton pays."
    droits = index_droits()
    yield IA, "Assistants IA pour coach sportif", description, (
        intro("Ton IA", "", "Ecleptic Coach se relie à<br><em>Claude, ChatGPT ou Gemini.</em>", description)
        + index((IA + name.lower() + "/", name, data[1]) for name, data in ASSISTANTS.items()) + C.raccourcis_ia() + droits)
    for name, (hook, condition, setup, prompt, source) in ASSISTANTS.items():
        slug = name.lower()
        body = intro("Ton IA", IA, f'Ecleptic Coach se relie à <em>{name}</em>', condition)
        body += f"""<section class="wrap parcours"><div class="split">
<div><p class="label">Connexion</p><h2>{hook}</h2><p>{setup}</p><p>Adresse du connecteur <code>https://mcp.ecleptic.health</code></p>
<a class="link" href="{source}" rel="noreferrer">Conditions de {name} →</a></div>
<div><img width="54" height="54" src="/assets/coachs/{slug}.svg" alt=""><p class="lead">« {prompt} »</p><p class="note">Exemple fictif. {description}</p>
<a class="link" href="/assistant-ia-coachs.html#{slug}">Connexion pas à pas →</a></div></div></section>"""
        if slug == "claude":
            body += C.raccourcis_ia()
        yield IA + slug + "/", "Relier " + name + " à ta console de coach", hook + " " + condition, body + droits


def index_droits():
    return f"""<section class="wrap parcours"><h2>Tu choisis ce que ton IA peut faire.</h2>
{steps(("Par domaine, choisis Coupé, Lecture ou Lecture et écriture. Les finances restent en lecture seule.",
        "L’élève majeur peut refuser ou retirer l’accord distinct pour ses données de santé et ses messages. Sans cet accord, travaille sur un modèle générique.",
        "Le modèle est enregistré en bibliothèque dès ton accord. Pour l’envoyer, relis le destinataire et le contenu. Confirme dans les 15 minutes ou laisse expirer."))}
<div class="split"><div><h2>Retrouve chaque écriture.</h2>
<p>Dans Réglages › Assistants IA, consulte l’action, l’objet, la date et l’assistant. Tu peux annuler une création pendant 30 jours et couper la connexion à tout moment.</p></div>
<div><p class="label">Limites partagées</p><p>Tes assistants se partagent 60 appels par minute et 5 000 par jour. Par jour, la limite est de 200 écritures, 30 messages aux élèves et 50 changements d’agenda.</p>
<p>L’assistant ne peut ni encaisser ni rembourser un paiement.</p><a class="link" href="/assistant-ia-coachs.html">Tous les droits et limites →</a></div></div>
<div class="suite"><a class="link" href="{C.HOME}#demo">Adapter la séance de Léo →</a><a class="link" href="{F}integrations/">Autres intégrations →</a></div></section>"""


POUR = C.HOME + "pour/"
METIERS = {
    "independants": ("Coach indépendant", "Passe du cours d’essai au premier pack.",
        "Entre deux séances en salle, vérifie la réservation de jeudi, propose ton pack et retrouve le règlement dans tes factures.",
        "Je facture déjà ailleurs. Dois-je tout déplacer ?",
        "Tu peux commencer par l’agenda. Les frais de service s’appliquent aux paiements que tu encaisses dans Ecleptic.",
        ("agenda", "paiements"), "coach-independant-en-salle"),
    "en-ligne": ("Coach en ligne", "Suis les séances même quand tu n’es pas là.",
        "Le vendredi, demande à Léo quelles séances il a pu terminer. Relis son bilan avant d’ajuster le programme de lundi.",
        "Mon élève ne porte pas de montre. Que puis-je suivre ?",
        "Partez des séances réalisées et du ressenti. L’élève peut saisir sa nuit et choisit les informations qu’il partage.",
        ("suivi", "bilans"), "coaching-sportif-en-ligne-comment-faire"),
    "salles-et-studios": ("Salles et studios", "Organise les passages de relais.",
        "La coach du matin prépare une séance type. Avant la relève, précisez qui confirme la réservation du soir et qui suit le bilan.",
        "Studio donne-t-il accès à toute mon équipe ?", C.TEAM_FAQ[1],
        ("equipe", "agenda"), "packs-abonnement-seance-coach-sportif"),
    "preparation-physique": ("Préparateur physique", "Adapte la semaine au calendrier des matchs.",
        "Le match passe du samedi au vendredi. Duplique la semaine, replace les séances et valide les changements avec chaque athlète.",
        "Un score peut-il décider de l’entraînement ?",
        "Garde la décision avec l’athlète. Confronte son ressenti, la charge prévue et ce qu’il a choisi de partager avant de modifier la séance.",
        ("programmes", "suivi"), "tests-physiques-nouveau-client"),
    "ecoles": ("Écoles de coaching", "Fais travailler une promotion sur un cas fictif.",
        "Projette la séance de Léo. Chaque stagiaire justifie sa variante, puis le groupe vérifie le destinataire et discute du partage.",
        "Faut-il ouvrir le dossier d’un vrai élève ?",
        "La démo de 30 secondes fonctionne sans compte. Utilise ses données fictives et ne projette aucun dossier personnel.",
        ("programmes", "bilans"), "bilan-forme-premier-rendez-vous"),
}


def metiers():
    lead = "En salle, à distance ou en formation, pars d’une journée de travail et retrouve les fonctions utiles."
    yield POUR, "Le coaching sportif par métier", lead, intro("Métiers", "", "Comment travailles-tu ?", lead) + index(
        (POUR + slug + "/", data[0], data[1]) for slug, data in METIERS.items())
    for slug, (name, hook, case, q, answer, tasks, guide) in METIERS.items():
        body = intro("Métiers", POUR, f"{name}<br><em>{hook}</em>", case)
        body += index((F + k + "/", *FONCTIONS[k][:2]) for k in tasks)
        body += f"""<section class="wrap parcours"><div class="split"><h2>{q}</h2><div><p>{answer}</p>
<a class="link" href="/coachs/{guide}.html">Lire le guide →</a></div></div>
<div class="suite"><a class="link" href="{C.HOME}#demo">Essayer avec Léo →</a><a class="link" href="{C.DEMO}">Réserver une démo →</a></div></section>"""
        yield POUR + slug + "/", "Logiciel de coaching · " + name, case, body
    desc = "Choisis une tâche à voir ensemble pendant 25 minutes. Prépare tes questions et garde les dossiers de tes élèves confidentiels."
    yield C.DEMO, "Réserver une démo de 25 minutes", desc, (
        intro("Démo", "", "Découvre la console<br><em>en 25 minutes.</em>", desc,
              f'<div class="cta"><a class="btn filled" rel="noreferrer" href="{C.CALENDRIER}">Choisir mon créneau ↗</a></div>')
        + index(((C.HOME + "#demo", "30 secondes avec Léo", "Adapte la séance d’un élève fictif sans rendez-vous."),
                 (C.PRICING, "Préparer mon essai", "Consulte les conditions et les frais selon ton effectif."))))
    desc = "Retrouve les dernières sorties d’Ecleptic et ce qu’elles changent dans le suivi de tes élèves."
    yield C.HOME + "nouveautes/", "Nouveautés de la console et de l’appli", desc, (
        intro("Journal", "", "Les nouveautés", desc)
        + index(((F + "appli/", "17 décembre 2026 · L’appli élève", "Ecleptic est disponible sur l’App Store et Google Play. Ton élève retrouve sa séance sur son téléphone."),)))


# Une tâche par famille. Les guides programmés entrent dans la liste à leur sortie.
FAMILLES = (
    ("facture|packs-|contrat-|cgv-|reglementation-vente|assurance-", "paiements", "Du règlement à la facture", "From payment to invoice"),
    ("tarif|combien-gagne|tva|bic-ou-bnc|auto-entrepreneur", "outils", "Calcule ce qu’il te reste", "Estimate your income"),
    ("questionnaire|bilan-|tests-physiques", "bilans", "Prépare le prochain bilan", "Prepare a check-in"),
    ("nutrition", "nutrition", "Prépare une semaine de repas", "Plan a week of meals"),
    ("programme", "programmes", "Construis une semaine de séances", "Build a training week"),
    ("fideliser|visio", "messagerie", "Garde le contact entre les séances", "Stay in touch between sessions"),
    ("suivre|distance|en-ligne|rgpd|fiche-client|etat-de-forme", "suivi", "Décide avec ton élève quoi partager", "Agree on what to share"),
    ("instagram|site-internet|avis-recommandations", "page-publique", "Présente tes formules", "Show your services"),
    ("trouver-des-clients|google-fiche", "sport-map", "Rends ta salle visible", "Put your gym on the map"),
    ("seance-", "agenda", "Ouvre tes créneaux", "Open booking slots"),
    ("entreprise|en-salle", "equipe", "Organise les accès de ton équipe", "Plan team access"),
    ("logiciel|application|trainerize|hexfit", "comparatifs", "Compare les consoles", "Compare platforms"),
    ("", "pour/independants", "Prépare ta première séance", "Prepare your first session"),
)


def famille(slug):
    import re
    for motif, key, fr, en in FAMILLES:
        if re.search(motif, slug):
            path = (F if key in FONCTIONS else C.HOME) + key + "/"
            return path, fr, en


def ressources():
    for path, title, _, body in pages():
        yield path, title, body
    for slug in ("", "tarifs", "guides", "comparatifs"):
        title = {"": "Ecleptic Coach", "tarifs": "Tarifs", "guides": "Guides", "comparatifs": "Comparatif"}[slug]
        yield C.HOME + (slug + "/" if slug else ""), title, ""


def depot_csv(cle, aide):
    """Un même dépôt pour les trois choix, avec un fichier et un aperçu par catégorie."""
    limites = {
        "contacts": "2 Mo max. · 500 contacts",
        "programmes": "2 Mo max. · 500 lignes + en-têtes",
        "profil": "2 Mo max. · 1 ligne + en-têtes",
    }
    contacts = cle == "contacts"
    modele = ' href="/assets/coachs/exemple-contacts.csv"' if contacts else ""

    def identifiant(nom):
        return f' id="{nom}-csv"' if contacts else ""

    return f"""<p class="consigne-csv">{aide}</p>
<label class="zone-csv"{identifiant("zone")}>
<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 15V3m-5 5 5-5 5 5M4 14v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4"/></svg>
Dépose ou choisis un fichier CSV
<input type="file"{identifiant("fichier")} accept=".csv,text/csv">
<span>{limites[cle]}</span></label>
<div class="actions-csv exemples-csv">
<button type="button" class="essayer"{identifiant("exemple")}>Essayer un exemple</button>
<a{modele} download>Télécharger l’exemple ↓</a></div>"""


def fiche_csv(cle, aide, champs):
    """Les champs choisis servent à une fiche de travail locale, jamais à l’import des contacts."""
    profil = cle == "profil"
    indication = ("Associe au moins une colonne à un champ de ton profil." if profil else
                  "Associe au moins une colonne à Programme, Séance ou Exercice.")
    erreur = ('<p class="erreur-profil" role="alert" hidden>Garde uniquement les en-têtes et la ligne de ton profil.</p>'
              if profil else "")
    libelles = "".join(f'<label>{nom}<select data-champ="{champ}"></select></label>'
                       for champ, nom in champs)
    return f"""<div id="{cle}-csv" class="fiche-csv" hidden>
{depot_csv(cle, aide)}
<p role="status"></p>{erreur}
<div class="lecture-csv" hidden>
<p class="indication" hidden>{indication}</p>
<details><summary>Vérifier les colonnes</summary><div class="colonnes-csv">{libelles}</div></details>
<p class="bilan" aria-live="polite">Lignes retenues <strong></strong></p>
<p class="ecarts" hidden>Lignes à vérifier <span></span></p>
<div class="resultat" hidden>
<label>Texte à reprendre dans ta console<textarea readonly rows="8" spellcheck="false"></textarea></label>
<button type="button" class="btn enregistrer">Enregistrer la fiche (.txt)</button>
</div>
<button type="button" class="link effacer">Effacer cet aperçu</button>
</div></div>"""


def changement():
    from comparateur_coachs import MARQUES, logo
    marques = "".join(logo(marque) for marque in MARQUES)
    desc = "Exporte tes données en CSV. Prépare tes contacts à importer et crée des fiches pour tes programmes et ton profil."
    contacts = depot_csv("contacts", "Noms, e-mails et téléphones uniquement. Retire les notes et les données de santé.")
    programmes = fiche_csv("programmes", "Une ligne par exercice ou séance, sans nom d’élève ni donnée de santé.", (
        ("programme", "Programme"), ("objectif", "Objectif"), ("semaine", "Semaine"), ("jour", "Jour"),
        ("seance", "Séance"), ("sport", "Sport"), ("exercice", "Exercice"), ("series", "Séries"),
        ("repetitions", "Répétitions"), ("charge", "Charge"), ("duree", "Durée"), ("repos", "Repos"),
        ("tempo", "Tempo"), ("consignes", "Consignes")))
    profil = fiche_csv("profil", "Garde ton profil professionnel, sans identifiants de connexion ni justificatifs.", (
        ("prenom", "Prénom"), ("nom", "Nom"), ("affichage", "Nom affiché"), ("titre", "Titre professionnel"),
        ("bio", "Bio"), ("presentation", "Présentation"), ("methode", "Méthode"), ("public", "Public accompagné"),
        ("specialites", "Spécialités"), ("langues", "Langues"), ("ville", "Ville"), ("code", "Code postal"),
        ("site", "Site web"), ("instagram", "Instagram"), ("youtube", "YouTube"), ("tiktok", "TikTok")))
    corps = f"""<section class="wrap passage transfert">
<nav aria-label="Fil d’Ariane"><a href="{C.HOME}">Coachs</a> / Changer de console</nav>
<div class="arrivee center">
<div class="embleme"><img src="{C.LOGO}" alt="Ecleptic Coach" width="264" height="264"></div>
<h1>Tu choisirais encore<br><em>le même logiciel ?</em></h1>
<p>Exporte tes données en CSV depuis ton ancien logiciel.</p>
<div class="choix-import">
<a class="btn filled" href="#depot">Choisir mes données ↓</a>
<div class="bande-marques">
<div class="defilement" aria-hidden="true"><div>{marques}</div><div>{marques}</div></div>
</div></div></div>
<div id="depot"><h2 id="titre-depot">Que veux-tu récupérer ?</h2>
<div id="choix-csv" role="group" aria-labelledby="titre-depot" hidden>
<button type="button" aria-pressed="true" aria-controls="contacts-csv">Contacts</button>
<button type="button" aria-pressed="false" aria-controls="programmes-csv">Programmes</button>
<button type="button" aria-pressed="false" aria-controls="profil-csv">Profil du coach</button>
</div>
<div id="contacts-csv">
<div id="local-csv" hidden>
{contacts}
<p role="status" id="etat-csv"></p>
<div id="lecture-csv" class="lecture-csv" hidden>
<label><input type="checkbox" id="entetes-csv"> La première ligne contient les noms des colonnes</label>
<div id="colonnes-csv" class="colonnes-csv"></div>
<h3 id="bilan-csv" aria-live="polite"></h3>
<p id="ecarts-csv"></p>
<div id="apercu-csv"></div>
<details id="exceptions-csv"><summary>Lignes à vérifier</summary><ul></ul></details>
<div id="sauvegarde-csv" hidden>
<p>Enregistre les contacts retenus puis sélectionne ce fichier dans la console à l’inscription.</p>
<button type="button" class="btn" id="exporter-csv">Enregistrer les contacts (.csv)</button>
</div>
<button type="button" class="link effacer" id="effacer-csv">Effacer cet aperçu</button>
</div></div></div>
{programmes}
{profil}
<noscript>Active JavaScript pour vérifier le fichier dans ton navigateur.</noscript>
<p class="note">Tes fichiers restent sur ton appareil. Rien n’est envoyé automatiquement.</p>
<div class="actions-csv suite-csv"><a class="btn filled" id="compte-csv" data-essai="import" target="_blank" rel="noopener noreferrer" href="{C.TRIAL}">Créer ma console ↗</a>
<a href="{C.DEMO}">Réserver une démo de 25 min →</a></div>
<div id="reprise-csv" hidden>
<label><input type="checkbox" id="accord-csv"> Je confirme que je peux transmettre les coordonnées sélectionnées à mon compte Ecleptic.</label>
<button type="button" class="btn" id="transmettre-csv" disabled>Transmettre les contacts pour vérification</button></div>
<p id="suivi-csv" role="status"></p>
<details class="suite-import">
<summary>Dans ta nouvelle console</summary>
<p>Confirme que tu peux enregistrer tes contacts comme prospects, puis choisis qui inviter. Recopie tes programmes et ton profil à partir des fiches enregistrées.</p>
<p>Si les 42 contacts sont acceptés, tu obtiens 42 prospects. En France, l’essai permet de suivre 5 élèves actifs, puis 10 après vérification de ta carte professionnelle.</p>
<p>La console vérifie les places disponibles, les doublons et les désinscriptions. Les paiements et les historiques restent sur ton ancien logiciel.</p>
</details></div></section>"""
    return C.CHANGER, "Changer de console avec un fichier CSV", desc, corps
