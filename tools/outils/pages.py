# -*- coding: utf-8 -*-
"""Calculateurs gratuits (FR /outils/, EN /en/tools/), rédigés le 06/12/2026.

Règles :
- Chaque calcul reprend les règles de l'app, publiées sur /methode/ et vérifiées dans le code
  (lib/waterGoal.ts, lib/coach/toolsRules.ts, méthode des cibles) : voir l'en-tête de
  assets/outils.js, qui fait le calcul dans le navigateur. Changer une règle ici = la changer là.
- Aucune valeur saisie n'est envoyée ; PostHog reçoit seulement « tool_use » (outil, langue).
- Corps : liens internes en chemins français (localisés au build), pas de tiret cadratin,
  garde-fous santé (médecin, pas de posologie), sources vérifiées (DOI résolus le 06/12/2026).
- Références FRIEND : Kaminsky et al. 2015, tableau des centiles sur tapis, lu sur PMC4919021
  le 06/12/2026 (aussi recopié dans assets/outils.js).
"""

DATE = "2026-12-06"

# Registre FRIEND (tapis) : centiles 10, 25, 50, 75, 90 par tranche d'âge (20-29 … 70-79).
FRIEND = {
    "male": [[32.1, 40.1, 48.0, 55.2, 61.8], [30.2, 35.9, 42.4, 49.2, 56.5], [26.8, 31.9, 37.8, 45.0, 52.1],
             [22.8, 27.1, 32.6, 39.7, 45.6], [19.8, 23.7, 28.2, 34.5, 40.3], [17.1, 20.4, 24.4, 30.4, 36.6]],
    "female": [[23.9, 30.5, 37.6, 44.7, 51.3], [20.9, 25.3, 30.2, 36.1, 41.4], [18.8, 22.1, 26.7, 32.4, 38.4],
               [17.3, 19.9, 23.4, 27.6, 32.0], [14.6, 17.2, 20.0, 23.8, 27.0], [13.6, 15.6, 18.3, 20.8, 23.1]],
}


def _friend_table(lang):
    fr = lang == "fr"
    f = (lambda x: ("%.1f" % x).replace(".", ",")) if fr else (lambda x: "%.1f" % x)
    rows = []
    for i in range(6):
        lo = 20 + i * 10
        m, w = FRIEND["male"][i], FRIEND["female"][i]
        rows.append("<tr><td>%s</td><td class=\"n\">%s</td><td class=\"n\">%s</td><td class=\"n\">%s</td>"
                    "<td class=\"n\">%s</td><td class=\"n\">%s</td><td class=\"n\">%s</td></tr>"
                    % (("%d à %d ans" if fr else "%d to %d") % (lo, lo + 9), f(m[1]), f(m[2]), f(m[3]), f(w[1]), f(w[2]), f(w[3])))
    head = (("Âge", "Hommes P25", "Hommes médiane", "Hommes P75", "Femmes P25", "Femmes médiane", "Femmes P75") if fr
            else ("Age", "Men P25", "Men median", "Men P75", "Women P25", "Women median", "Women P75"))
    cap = ("VO₂max en ml/kg/min, mesurée sur tapis : registre FRIEND (États-Unis), Kaminsky et al. 2015. "
           "P25 et P75 : 25e et 75e centiles." if fr else
           "VO₂max in ml/kg/min, measured on a treadmill: FRIEND registry (US), Kaminsky et al. 2015. "
           "P25 and P75: 25th and 75th percentiles.")
    return ('<div class="tablewrap"><table>\n<caption>%s</caption>\n<thead><tr>%s</tr></thead>\n<tbody>\n%s\n</tbody>\n</table></div>'
            % (cap, "".join('<th%s>%s</th>' % (' class="n"' if i else "", h) for i, h in enumerate(head)), "\n".join(rows)))


# ---------------------------------------------------------------------------
# Sources (références déjà vérifiées sur le site, plus Cooper, Uth, Kaminsky, EFSA protéines)
# ---------------------------------------------------------------------------
S = {
    "mifflin": {"t": "Mifflin MD, St Jeor ST, Hill LA, et al. A new predictive equation for resting energy expenditure in healthy individuals. <em>Am J Clin Nutr</em>. 1990.", "u": "https://doi.org/10.1093/ajcn/51.2.241"},
    "frankenfield": {"t": "Frankenfield D, Roth-Yousey L, Compher C. Comparison of predictive equations for resting metabolic rate in healthy nonobese and obese adults: a systematic review. <em>J Am Diet Assoc</em>. 2005.", "u": "https://doi.org/10.1016/j.jada.2005.02.005"},
    "hall2008": {"t": "Hall KD. What is the required energy deficit per unit weight loss? <em>Int J Obes (Lond)</em>. 2008.", "u": "https://doi.org/10.1038/sj.ijo.0803720"},
    "hall2011": {"t": "Hall KD, Sacks G, Chandramohan D, et al. Quantification of the effect of energy imbalance on bodyweight. <em>Lancet</em>. 2011.", "u": "https://doi.org/10.1016/S0140-6736(11)60812-X"},
    "helms_prep": {"t": "Helms ER, Aragon AA, Fitschen PJ. Evidence-based recommendations for natural bodybuilding contest preparation: nutrition and supplementation. <em>J Int Soc Sports Nutr</em>. 2014.", "u": "https://doi.org/10.1186/1550-2783-11-20"},
    "nedeltcheva": {"t": "Nedeltcheva AV, Kilkus JM, Imperial J, et al. Insufficient sleep undermines dietary efforts to reduce adiposity. <em>Ann Intern Med</em>. 2010.", "u": "https://doi.org/10.7326/0003-4819-153-7-201010050-00006"},
    "jager": {"t": "Jäger R, Kerksick CM, Campbell BI, et al. International Society of Sports Nutrition Position Stand: protein and exercise. <em>J Int Soc Sports Nutr</em>. 2017.", "u": "https://doi.org/10.1186/s12970-017-0177-8"},
    "efsa_prot": {"t": "EFSA Panel on Dietetic Products, Nutrition and Allergies (NDA). Scientific Opinion on Dietary Reference Values for protein. <em>EFSA J</em>. 2012.", "u": "https://doi.org/10.2903/j.efsa.2012.2557"},
    "schoenfeld": {"t": "Schoenfeld BJ, Aragon AA. How much protein can the body use in a single meal for muscle-building? Implications for daily protein distribution. <em>J Int Soc Sports Nutr</em>. 2018.", "u": "https://doi.org/10.1186/s12970-018-0215-1"},
    "hirshkowitz": {"t": "Hirshkowitz M, Whiton K, Albert SM, et al. National Sleep Foundation's sleep time duration recommendations: methodology and results summary. <em>Sleep Health</em>. 2015.", "u": "https://doi.org/10.1016/j.sleh.2014.12.010"},
    "windred": {"t": "Windred DP, Burns AC, Lane JM, et al. Sleep regularity is a stronger predictor of mortality risk than sleep duration: a prospective cohort study. <em>Sleep</em>. 2024.", "u": "https://doi.org/10.1093/sleep/zsad253"},
    "tanaka": {"t": "Tanaka H, Monahan KD, Seals DR. Age-predicted maximal heart rate revisited. <em>J Am Coll Cardiol</em>. 2001.", "u": "https://doi.org/10.1016/s0735-1097(00)01054-8"},
    "seiler": {"t": "Seiler S. What is best practice for training intensity and duration distribution in endurance athletes? <em>Int J Sports Physiol Perform</em>. 2010.", "u": "https://doi.org/10.1123/ijspp.5.3.276"},
    "talk": {"t": "Reed JL, Pipe AL. The talk test: a useful tool for prescribing and monitoring exercise intensity. <em>Curr Opin Cardiol</em>. 2014.", "u": "https://doi.org/10.1097/HCO.0000000000000097"},
    "cooper": {"t": "Cooper KH. A means of assessing maximal oxygen intake. Correlation between field and treadmill testing. <em>JAMA</em>. 1968.", "u": "https://doi.org/10.1001/jama.1968.03140030033008"},
    "uth": {"t": "Uth N, Sørensen H, Overgaard K, Pedersen PK. Estimation of VO2max from the ratio between HRmax and HRrest: the Heart Rate Ratio Method. <em>Eur J Appl Physiol</em>. 2004.", "u": "https://doi.org/10.1007/s00421-003-0988-y"},
    "kaminsky": {"t": "Kaminsky LA, Arena R, Myers J. Reference Standards for Cardiorespiratory Fitness Measured With Cardiopulmonary Exercise Testing: Data From the Fitness Registry and the Importance of Exercise National Database. <em>Mayo Clin Proc</em>. 2015.", "u": "https://doi.org/10.1016/j.mayocp.2015.07.026"},
    "kodama": {"t": "Kodama S, Saito K, Tanaka S, et al. Cardiorespiratory fitness as a quantitative predictor of all-cause mortality and cardiovascular events in healthy men and women: a meta-analysis. <em>JAMA</em>. 2009.", "u": "https://doi.org/10.1001/jama.2009.681"},
    "mandsager": {"t": "Mandsager K, Harb S, Cremer P, et al. Association of Cardiorespiratory Fitness With Long-term Mortality Among Adults Undergoing Exercise Treadmill Testing. <em>JAMA Netw Open</em>. 2018.", "u": "https://doi.org/10.1001/jamanetworkopen.2018.3605"},
    "devries": {"t": "Devries MC, Sithamparapillai A, Brimble KS, et al. Changes in Kidney Function Do Not Differ between Healthy Adults Consuming Higher- Compared with Lower- or Normal-Protein Diets: A Systematic Review and Meta-Analysis. <em>J Nutr</em>. 2018.", "u": "https://doi.org/10.1093/jn/nxy197"},
    "loe": {"t": "Loe H, Rognmo Ø, Saltin B, Wisløff U. Aerobic capacity reference data in 3816 healthy men and women 20-90 years. <em>PLoS One</em>. 2013.", "u": "https://doi.org/10.1371/journal.pone.0064319"},
    "nes2014": {"t": "Nes BM, Vatten LJ, Nauman J, Janszky I, Wisløff U. A simple nonexercise model of cardiorespiratory fitness predicts long-term mortality. <em>Med Sci Sports Exerc</em>. 2014.", "u": "https://doi.org/10.1249/MSS.0000000000000219"},
    "efsa_water": {"t": "EFSA Panel on Dietetic Products, Nutrition and Allergies (NDA). Scientific Opinion on Dietary Reference Values for water. <em>EFSA J</em>. 2010.", "u": "https://doi.org/10.2903/j.efsa.2010.1459"},
    "sawka": {"t": "American College of Sports Medicine, Sawka MN, Burke LM, et al. American College of Sports Medicine position stand. Exercise and fluid replacement. <em>Med Sci Sports Exerc</em>. 2007.", "u": "https://doi.org/10.1249/mss.0b013e31802ca597"},
    "killer": {"t": "Killer SC, Blannin AK, Jeukendrup AE. No evidence of dehydration with moderate daily coffee intake: a counterbalanced cross-over study in a free-living population. <em>PLoS One</em>. 2014.", "u": "https://doi.org/10.1371/journal.pone.0084154"},
    "armstrong": {"t": "Armstrong LE, Maresh CM, Castellani JW, et al. Urinary indices of hydration status. <em>Int J Sport Nutr</em>. 1994.", "u": "https://doi.org/10.1123/ijsn.4.3.265"},
}

# ---------------------------------------------------------------------------
# Champs des formulaires. kind : sex, age, weight, height, level, select, number, check, time
# ---------------------------------------------------------------------------
SEX = {"k": "sex"}
SEX2 = {"k": "sex", "required": True}  # VO2max : la comparaison demande homme ou femme
AGE = {"k": "age"}
WEIGHT = {"k": "weight"}
HEIGHT = {"k": "height"}
LEVEL = {"k": "level"}


TOOLS = [
    # -----------------------------------------------------------------------
    {
        "key": "calories", "slug_fr": "calcul-calories-journalieres", "slug_en": "calorie-calculator", "date": DATE,
        "articles": ["combien-de-calories-par-jour", "cardio-ou-muscu-pour-maigrir"],
        "methode": ["depense-energetique"],
        "fields": [SEX, AGE, WEIGHT, HEIGHT, LEVEL],
        "sources": ["mifflin", "frankenfield", "hall2011"],
        "fr": {
            "name": "Calories par jour", "cta": "Calculer mes calories par jour",
            "h1": "Calcul des calories par jour", "intro": "Ta dépense par jour et tes cibles, selon ton objectif.", "app_h2": "Tes calories, chaque jour.", "pitch": "Ton résultat devient ta cible du jour. L'app la recale sur tes repas et tes pesées.",
            "title": "Calcul des calories par jour : combien en dépenses-tu ?",
            "seo_title": "Calcul des calories par jour : ta dépense réelle",
            "description": "Calcule tes calories par jour : métabolisme de repos (Mifflin-St Jeor), dépense selon ton activité et cibles pour maigrir, te maintenir ou prendre du muscle.",
            "lead": "Ton âge, ton poids, ta taille et ton niveau sportif suffisent : le calculateur estime ton métabolisme de repos, ta dépense par jour et tes cibles selon ton objectif. Le calcul se fait sur ton appareil, rien n'est envoyé.",
            "body": """
<h2>Comment le calcul est fait</h2>
<p>Le point de départ est ton <strong>métabolisme de repos</strong> : ce que ton corps brûle sans bouger. Il est estimé par l'équation de Mifflin-St Jeor, publiée en 1990 et jugée la plus juste des formules courantes par une revue systématique de 2005 : 10 × poids (kg) + 6,25 × taille (cm) − 5 × âge, puis + 5 pour un homme, − 161 pour une femme, ou − 78, la moyenne des deux, si tu ne précises pas.</p>
<p>Ce métabolisme est ensuite multiplié par un facteur d'activité : × 1,3 pour un débutant, × 1,4 pour une pratique occasionnelle, × 1,55 pour une pratique régulière, × 1,7 pour une pratique intensive. Le résultat est ta <strong>dépense de départ</strong>, ou TDEE. Ce sont exactement les règles de l'app, détaillées sur la page <a href="/methode/cibles.html">les cibles</a>.</p>
<h2>Comment lire ton résultat</h2>
<p>Le tableau traduit ta dépense en cibles selon ton objectif : − 18 % pour perdre du poids, + 7 % pour la force, + 12 % pour la prise de masse, rien pour le maintien, le cardio ou l'endurance. Les protéines sont fixées en premier, à 2,2 g par kilo quand tu perds, construis ou forces, 1,6 g sinon. Les lipides font 30 % des calories, jamais moins de 0,8 g par kilo, et les glucides prennent le reste.</p>
<p>Exemple : un homme de 30 ans, 80 kg, 1,80 m, qui s'entraîne régulièrement, a un métabolisme de repos d'environ 1 780 kcal et une dépense de départ d'environ 2 760 kcal. Pour perdre du poids, sa cible tombe vers 2 260 kcal.</p>
<h2>Pourquoi ce n'est qu'un point de départ</h2>
<p>Une formule décrit une moyenne de population. Chez une personne donnée, l'écart peut dépasser plusieurs centaines de kilocalories : à poids égal, plus de muscle veut dire un métabolisme plus élevé, et l'activité spontanée du quotidien varie énormément d'une personne à l'autre. Le détail est sur la fiche <a href="/methode/depense-energetique.html">dépense énergétique</a>.</p>
<p>Le bon réflexe : garde ta cible deux à trois semaines en suivant ton poids. S'il est stable, tu manges ta dépense ; s'il bouge, l'écart se lit dans la pente. C'est la méthode que l'app applique en continu, et elle est expliquée pas à pas dans <a href="/articles/combien-de-calories-par-jour.html">combien de calories par jour</a>.</p>
<h2>Les garde-fous</h2>
<ul>
<li>Moins de 18 ans ou IMC sous 18,5 : aucun déficit, la cible reste au maintien.</li>
<li>Un déficit ne dépasse jamais l'équivalent d'une perte de 1 % de ton poids par semaine.</li>
<li>La cible ne descend jamais sous ton métabolisme de repos, ni sous 1 200 kcal pour une femme et 1 500 kcal pour un homme.</li>
</ul>
<p>Ce calculateur n'est pas un avis médical. En cas de maladie chronique, de grossesse ou d'antécédents de troubles du comportement alimentaire, c'est à un professionnel de santé de fixer tes apports. Pour aller plus loin sur la perte de poids : le <a href="/outils/calcul-deficit-calorique.html">calcul du déficit calorique</a>.</p>
""",
            "faq": [
                ("Combien de calories par jour pour une femme ?", "Cela dépend surtout du gabarit et de l'activité. Pour une femme de 30 ans, 61 kg, 1,68 m, avec une activité occasionnelle, la formule donne environ 1 350 kcal au repos et 1 890 kcal par jour."),
                ("Combien de calories par jour pour un homme ?", "Pour un homme de 30 ans, 80 kg, 1,80 m, qui s'entraîne régulièrement, la formule donne environ 1 780 kcal au repos et 2 760 kcal par jour. Ton chiffre peut s'en écarter de plusieurs centaines de calories."),
                ("Quelle formule est la plus fiable pour calculer ses calories ?", "Parmi les formules courantes, celle de Mifflin-St Jeor est jugée la plus juste par une revue systématique de 2005. Elle reste une estimation : suivre ton poids quelques semaines dit mieux ta dépense réelle."),
            ],
        },
        "en": {
            "name": "Calories per day", "cta": "Calculate my daily calories",
            "h1": "Calorie calculator", "intro": "Your daily expenditure and targets, for your goal.", "app_h2": "Your calories, every day.", "pitch": "Your result becomes today's target. The app adjusts it to your meals and weigh-ins.",
            "title": "Calorie calculator: how many calories do you burn a day?",
            "seo_title": "Calorie calculator: how many calories you burn a day",
            "description": "Work out your daily calories: resting metabolism (Mifflin-St Jeor), expenditure based on your activity, and targets to lose weight, maintain or build muscle.",
            "lead": "Your age, weight, height and training level are enough: the calculator estimates your resting metabolism, your daily expenditure and your targets for your goal. Everything runs on your device, nothing is sent.",
            "body": """
<h2>How the calculation works</h2>
<p>The starting point is your <strong>resting metabolism</strong>: what your body burns without moving. It is estimated with the Mifflin-St Jeor equation, published in 1990 and rated the most accurate of the common formulas by a 2005 systematic review: 10 × weight (kg) + 6.25 × height (cm) − 5 × age, then + 5 for a man, − 161 for a woman, or − 78, the average of both, if you don't say.</p>
<p>That figure is then multiplied by an activity factor: × 1.3 for a beginner, × 1.4 for occasional training, × 1.55 for regular training, × 1.7 for intensive training. The result is your <strong>starting expenditure</strong>, or TDEE. These are exactly the app's rules, detailed on the <a href="/methode/cibles.html">targets</a> page.</p>
<h2>How to read your result</h2>
<p>The table turns your expenditure into targets for your goal: − 18% to lose weight, + 7% for strength, + 12% to gain muscle, nothing for maintenance, cardio or endurance. Protein comes first, at 2.2 g per kilo when you lose, build or train for strength, 1.6 g otherwise. Fat is 30% of calories, never under 0.8 g per kilo, and carbs fill the rest.</p>
<p>Example: a 30-year-old man, 80 kg (176 lb), 1.80 m (5 ft 11), who trains regularly, has a resting metabolism of about 1,780 kcal and a starting expenditure of about 2,760 kcal. To lose weight, his target drops to around 2,260 kcal.</p>
<h2>Why it's only a starting point</h2>
<p>A formula describes a population average. For one person, the error can exceed several hundred calories: at the same weight, more muscle means a higher metabolism, and everyday spontaneous movement varies hugely between people. The details are on the <a href="/methode/depense-energetique.html">energy expenditure</a> page.</p>
<p>The right move: keep your target for two to three weeks and track your weight. If it holds steady, you are eating your expenditure; if it moves, the gap shows in the trend. That is the method the app applies continuously, explained step by step in <a href="/articles/combien-de-calories-par-jour.html">how many calories per day</a>.</p>
<h2>Guardrails</h2>
<ul>
<li>Under 18 or BMI under 18.5: no deficit, the target stays at maintenance.</li>
<li>A deficit never exceeds the equivalent of losing 1% of your weight per week.</li>
<li>The target never drops below your resting metabolism, nor under 1,200 kcal for a woman and 1,500 kcal for a man.</li>
</ul>
<p>This calculator is not medical advice. With a chronic illness, pregnancy or a history of eating disorders, a health professional should set your intake. To go further on weight loss: the <a href="/outils/calcul-deficit-calorique.html">calorie deficit calculator</a>.</p>
""",
            "faq": [
                ("How many calories a day for a woman?", "It depends mostly on size and activity. For a 30-year-old woman, 61 kg (134 lb), 1.68 m (5 ft 6), with occasional training, the formula gives about 1,350 kcal at rest and 1,890 kcal a day."),
                ("How many calories a day for a man?", "For a 30-year-old man, 80 kg (176 lb), 1.80 m (5 ft 11), who trains regularly, the formula gives about 1,780 kcal at rest and 2,760 kcal a day. Your own number can differ by several hundred calories."),
                ("Which formula is the most accurate for calories?", "Among the common formulas, Mifflin-St Jeor was rated the most accurate by a 2005 systematic review. It remains an estimate: tracking your weight for a few weeks tells you more about your real expenditure."),
            ],
        },
    },
    # -----------------------------------------------------------------------
    {
        "key": "deficit", "slug_fr": "calcul-deficit-calorique", "slug_en": "calorie-deficit-calculator", "date": DATE,
        "articles": ["deficit-calorique-comment-calculer"],
        "methode": ["cibles"],
        "fields": [SEX, AGE, WEIGHT, HEIGHT, LEVEL,
                   {"k": "goalweight"},
                   {"k": "check", "name": "sleep", "fr": "Je dors moins de 6 h par nuit en ce moment", "en": "I'm sleeping under 6 hours a night right now"}],
        "sources": ["mifflin", "helms_prep", "hall2008", "hall2011", "nedeltcheva", "jager"],
        "fr": {
            "name": "Déficit calorique", "cta": "Calculer mon déficit calorique",
            "h1": "Calcul du déficit calorique", "intro": "Combien manger pour maigrir, sans perdre ton muscle.", "app_h2": "Ton déficit, dans la durée.", "pitch": "L'app recalcule ta dépense réelle à chaque pesée, pour que ton déficit reste juste.",
            "title": "Calcul du déficit calorique : combien manger pour maigrir ?",
            "seo_title": "Calcul du déficit calorique : combien manger pour maigrir",
            "description": "Calcule ton déficit calorique : calories pour perdre du poids sans perdre de muscle, perte par semaine, protéines et délai jusqu'à ton objectif. Gratuit.",
            "lead": "Le calculateur part de ta dépense estimée, applique un déficit raisonnable et ses garde-fous, puis te donne ta cible, ta perte probable par semaine et tes protéines. Le calcul se fait sur ton appareil, rien n'est envoyé.",
            "body": """
<h2>La règle appliquée</h2>
<p>Ta dépense de départ est estimée comme dans le <a href="/outils/calcul-calories-journalieres.html">calcul des calories par jour</a> : métabolisme de repos de Mifflin-St Jeor, multiplié par ton niveau d'activité. Le déficit vaut ensuite <strong>18 % de cette dépense</strong>, avec trois limites :</p>
<ul>
<li><strong>Un rythme plafonné</strong> : jamais plus que l'équivalent d'une perte de 1 % de ton poids par semaine, soit environ 11 kcal par kilo et par jour. À 80 kg, 880 kcal au plus.</li>
<li><strong>Un plancher</strong> : jamais sous ton métabolisme de repos, ni sous 1 200 kcal pour une femme et 1 500 kcal pour un homme.</li>
<li><strong>Le sommeil</strong> : si tu dors peu en ce moment, le déficit est limité à 15 %. En manque de sommeil, une partie plus grande du poids perdu vient du muscle.</li>
</ul>
<p>Ce sont les règles de l'app, publiées sur la page <a href="/methode/cibles.html">les cibles</a>.</p>
<h2>Combien perdre par semaine</h2>
<p>Viser 0,5 à 1 % de ton poids par semaine est le rythme qu'une revue de 2014 recommande pour préserver au mieux le muscle. Pour estimer la perte, le calculateur utilise le repère courant de 7 700 kcal par kilo : un déficit de 500 kcal par jour donne environ 0,45 kg par semaine au début.</p>
<p>Ce repère est une approximation. Ta dépense baisse à mesure que ton poids diminue, donc la perte ralentit : le délai affiché jusqu'à ton objectif est un minimum, pas une promesse. Recalcule toutes les quatre semaines avec ton nouveau poids.</p>
<h2>Pourquoi les protéines montent</h2>
<p>En déficit, ton corps peut puiser dans le muscle. Des protéines plus hautes, 2,2 g par kilo, et un peu d'entraînement en force limitent cette perte. Le détail des repères : <a href="/articles/proteines-par-jour-prise-de-muscle.html">combien de protéines par jour</a>, et le <a href="/outils/calcul-besoin-proteines.html">calcul du besoin en protéines</a>.</p>
<h2>Quand ne pas faire de déficit</h2>
<p>Le calculateur refuse le déficit sous 18 ans et sous un IMC de 18,5. Pendant une grossesse, en cas de maladie chronique ou d'antécédents de troubles du comportement alimentaire, parles-en d'abord à un professionnel de santé. Et si ton poids ne bouge plus malgré un déficit, la méthode complète est dans <a href="/articles/deficit-calorique-comment-calculer.html">comment calculer son déficit calorique</a>.</p>
""",
            "faq": [
                ("Quel déficit calorique pour perdre 1 kg par semaine ?", "Il faudrait environ 1 100 kcal de déficit par jour, d'après le repère de 7 700 kcal par kilo. C'est souvent trop : au-delà d'une perte de 1 % du poids par semaine, la part de muscle perdue augmente."),
                ("Un déficit de 500 kcal par jour, c'est bien ?", "Pour la plupart des adultes, oui : cela représente environ 0,45 kg par semaine au début. Le bon déficit dépend de ton poids : le calculateur le cale sur ta dépense et le plafonne à 1 % de ton poids par semaine."),
                ("Pourquoi je ne maigris plus en déficit ?", "Ta dépense baisse avec ton poids, des repas sont parfois sous-estimés et la rétention d'eau masque la perte quelques jours. Recalcule avec ton poids actuel et suis ta tendance sur deux à trois semaines."),
            ],
        },
        "en": {
            "name": "Calorie deficit", "cta": "Calculate my calorie deficit",
            "h1": "Calorie deficit calculator", "intro": "How much to eat to lose weight, without losing muscle.", "app_h2": "Your deficit, over time.", "pitch": "The app recalculates your real expenditure at every weigh-in, so your deficit stays right.",
            "title": "Calorie deficit calculator: how much to eat to lose weight?",
            "seo_title": "Calorie deficit calculator: how much to eat to lose weight",
            "description": "Work out your calorie deficit: calories to lose weight without losing muscle, weekly loss, protein and the time to reach your goal. Free, no sign-up.",
            "lead": "The calculator starts from your estimated expenditure, applies a reasonable deficit with its guardrails, then gives you your target, your likely weekly loss and your protein. Everything runs on your device, nothing is sent.",
            "body": """
<h2>The rule applied</h2>
<p>Your starting expenditure is estimated as in the <a href="/outils/calcul-calories-journalieres.html">calorie calculator</a>: Mifflin-St Jeor resting metabolism, multiplied by your activity level. The deficit is then <strong>18% of that expenditure</strong>, with three limits:</p>
<ul>
<li><strong>A capped pace</strong>: never more than the equivalent of losing 1% of your weight per week, about 11 kcal per kilo per day. At 80 kg (176 lb), 880 kcal at most.</li>
<li><strong>A floor</strong>: never below your resting metabolism, nor under 1,200 kcal for a woman and 1,500 kcal for a man.</li>
<li><strong>Sleep</strong>: if you are sleeping little right now, the deficit is limited to 15%. When short on sleep, a bigger share of the weight lost comes from muscle.</li>
</ul>
<p>These are the app's rules, published on the <a href="/methode/cibles.html">targets</a> page.</p>
<h2>How much to lose per week</h2>
<p>Aiming for 0.5 to 1% of your body weight per week is the pace a 2014 review recommends to best preserve muscle. To estimate the loss, the calculator uses the common benchmark of 7,700 kcal per kilo (about 3,500 kcal per pound): a 500 kcal daily deficit gives roughly 0.45 kg (1 lb) per week at first.</p>
<p>That benchmark is an approximation. Your expenditure drops as your weight goes down, so the loss slows: the time shown to reach your goal is a minimum, not a promise. Recalculate every four weeks with your new weight.</p>
<h2>Why protein goes up</h2>
<p>In a deficit, your body can draw on muscle. Higher protein, 2.2 g per kilo, plus some strength training limits that loss. The benchmarks in detail: <a href="/articles/proteines-par-jour-prise-de-muscle.html">how much protein per day</a>, and the <a href="/outils/calcul-besoin-proteines.html">protein calculator</a>.</p>
<h2>When not to diet</h2>
<p>The calculator refuses a deficit under 18 and under a BMI of 18.5. During pregnancy, with a chronic illness or a history of eating disorders, talk to a health professional first. And if your weight stops moving despite a deficit, the full method is in <a href="/articles/deficit-calorique-comment-calculer.html">how to calculate a calorie deficit</a>.</p>
""",
            "faq": [
                ("What deficit do I need to lose 1 kg (2 lb) a week?", "About 1,100 kcal a day for 1 kg, based on the 7,700 kcal per kilo benchmark. That's often too much: beyond losing 1% of your weight per week, the share of muscle lost goes up."),
                ("Is a 500 calorie deficit good?", "For most adults, yes: it means about 0.45 kg (1 lb) a week at first. The right deficit depends on your weight: the calculator sets it from your expenditure and caps it at 1% of your weight per week."),
                ("Why am I not losing weight in a deficit?", "Your expenditure drops with your weight, some meals get underestimated, and water retention can hide the loss for a few days. Recalculate with your current weight and follow your trend over two to three weeks."),
            ],
        },
    },
    # -----------------------------------------------------------------------
    {
        "key": "proteines", "slug_fr": "calcul-besoin-proteines", "slug_en": "protein-calculator", "date": DATE,
        "articles": ["proteines-par-jour-prise-de-muscle"],
        "methode": [],
        "fields": [WEIGHT,
                   {"k": "select", "name": "goal", "fr": "Objectif", "en": "Goal", "options": [
                       ("2.2", "Perte de poids", "Weight loss"), ("2.2", "Prise de masse", "Muscle gain"),
                       ("2.2", "Force", "Strength"), ("1.6", "Maintien", "Maintenance"),
                       ("1.6", "Cardio", "Cardio"), ("1.6", "Endurance", "Endurance")], "default": 3},
                   {"k": "select", "name": "meals", "fr": "Repas par jour", "en": "Meals a day", "options": [
                       ("3", "3", "3"), ("4", "4", "4"), ("5", "5", "5")], "default": 0}],
        "sources": ["jager", "efsa_prot", "schoenfeld", "devries"],
        "fr": {
            "name": "Protéines", "cta": "Calculer mon besoin en protéines",
            "h1": "Calcul du besoin en protéines", "intro": "Combien de protéines par jour, selon ton poids et ton objectif.", "app_h2": "Tes protéines, repas après repas.", "pitch": "Ton résultat devient ta cible du jour. L'app compte tes protéines à chaque repas.",
            "title": "Calcul du besoin en protéines : combien en manger par jour ?",
            "seo_title": "Calcul du besoin en protéines par jour",
            "description": "Calcule ton besoin en protéines par jour selon ton poids et ton objectif : perte de poids, prise de muscle ou endurance, avec les repères ISSN et EFSA.",
            "lead": "Indique ton poids et ton objectif : le calculateur donne ta quantité de protéines par jour, sa répartition par repas et la compare aux repères officiels. Le calcul se fait sur ton appareil, rien n'est envoyé.",
            "body": """
<h2>Les repères utilisés</h2>
<p>Le calculateur applique les règles de l'app : <strong>2,2 g par kilo</strong> pour une perte de poids, une prise de masse ou un travail de force, et <strong>1,6 g par kilo</strong> pour le maintien, le cardio et l'endurance. Il les compare à deux repères :</p>
<ul>
<li><strong>1,4 à 2,0 g par kilo</strong> : la fourchette de la Société internationale de nutrition du sport (ISSN) pour la plupart des personnes qui s'entraînent.</li>
<li><strong>0,83 g par kilo</strong> : l'apport de référence de l'Autorité européenne de sécurité des aliments (EFSA) pour la population adulte. C'est un minimum pour couvrir les besoins, pas une cible pour un sportif.</li>
</ul>
<h2>Pourquoi plus quand on maigrit ou qu'on construit</h2>
<p>En déficit, ton corps peut puiser dans le muscle pour combler l'énergie qui manque : des protéines plus hautes l'en dissuadent. En prise de masse, elles fournissent de quoi construire. Pour le maintien ou l'endurance, 1,6 g par kilo couvre largement les besoins. Les études derrière ces chiffres sont résumées dans <a href="/articles/proteines-par-jour-prise-de-muscle.html">combien de protéines par jour pour prendre du muscle</a>.</p>
<h2>Les répartir sur la journée</h2>
<p>Ton corps n'utilise pas mieux une énorme portion le soir que plusieurs portions dans la journée. Une revue de 2018 propose de répartir l'apport sur au moins quatre repas d'environ 0,4 g par kilo. Le calculateur divise ton total par le nombre de repas que tu choisis : c'est un repère, pas une règle stricte.</p>
<p>Pour trouver les meilleures sources, le tableau officiel <a href="/donnees/aliments-riches-en-proteines.html">des aliments riches en protéines</a> classe les aliments d'après la table Ciqual de l'ANSES.</p>
<h2>Les précautions</h2>
<p>Le calcul se fait sur ton poids actuel, comme dans l'app. Si tu as beaucoup de poids à perdre, un professionnel peut te proposer de calculer sur un poids plus bas. En cas de maladie rénale, demande toujours l'avis de ton médecin avant d'augmenter tes protéines. Pour ajuster tes calories en même temps : le <a href="/outils/calcul-calories-journalieres.html">calcul des calories par jour</a>.</p>
""",
            "faq": [
                ("Combien de protéines par jour pour prendre du muscle ?", "La plupart des études placent l'optimum vers 1,6 g par kilo, et l'ISSN recommande 1,4 à 2,0 g par kilo aux sportifs. L'app vise 2,2 g par kilo en prise de masse, pour garder de la marge."),
                ("Trop de protéines, est-ce dangereux ?", "Chez un adulte en bonne santé, des apports élevés n'ont pas montré d'effet nocif sur les reins dans les études disponibles. En cas de maladie rénale, c'est différent : demande l'avis de ton médecin."),
                ("Faut-il calculer sur son poids actuel ou son poids idéal ?", "L'app calcule sur ton poids actuel. Avec beaucoup de poids à perdre, ce calcul surestime le besoin : un professionnel de santé peut alors partir d'un poids plus bas."),
            ],
        },
        "en": {
            "name": "Protein", "cta": "Calculate my protein needs",
            "h1": "Protein calculator", "intro": "How much protein a day, for your weight and goal.", "app_h2": "Your protein, meal after meal.", "pitch": "Your result becomes today's target. The app counts your protein at every meal.",
            "title": "Protein calculator: how much protein do you need a day?",
            "seo_title": "Protein calculator: how much protein you need a day",
            "description": "Work out how much protein you need a day based on your weight and goal: weight loss, muscle gain or endurance, with ISSN and EFSA benchmarks, split by meal.",
            "lead": "Enter your weight and your goal: the calculator gives your daily protein, how to split it across meals, and compares it with official benchmarks. Everything runs on your device, nothing is sent.",
            "body": """
<h2>The benchmarks used</h2>
<p>The calculator applies the app's rules: <strong>2.2 g per kilo</strong> (1 g per pound) for weight loss, muscle gain or strength work, and <strong>1.6 g per kilo</strong> (0.73 g per pound) for maintenance, cardio and endurance. It compares them with two benchmarks:</p>
<ul>
<li><strong>1.4 to 2.0 g per kilo</strong>: the International Society of Sports Nutrition (ISSN) range for most people who train.</li>
<li><strong>0.83 g per kilo</strong>: the European Food Safety Authority (EFSA) population reference intake for adults. It's a minimum to cover needs, not a target for someone who trains.</li>
</ul>
<h2>Why more when you lose or build</h2>
<p>In a deficit, your body can draw on muscle to make up for missing energy: higher protein discourages that. When gaining muscle, it supplies the building blocks. For maintenance or endurance, 1.6 g per kilo comfortably covers needs. The studies behind these numbers are summed up in <a href="/articles/proteines-par-jour-prise-de-muscle.html">how much protein per day to build muscle</a>.</p>
<h2>Spreading it over the day</h2>
<p>Your body doesn't use one huge portion at dinner better than several portions through the day. A 2018 review suggests spreading intake over at least four meals of about 0.4 g per kilo. The calculator divides your total by the number of meals you pick: a guide, not a strict rule.</p>
<p>To find the best sources, the official table of <a href="/donnees/aliments-riches-en-proteines.html">high-protein foods</a> ranks foods from the ANSES Ciqual database.</p>
<h2>Precautions</h2>
<p>The calculation uses your current weight, as in the app. If you have a lot of weight to lose, a professional may suggest using a lower weight. With kidney disease, always ask your doctor before raising your protein. To adjust your calories at the same time: the <a href="/outils/calcul-calories-journalieres.html">calorie calculator</a>.</p>
""",
            "faq": [
                ("How much protein a day to build muscle?", "Most studies put the sweet spot around 1.6 g per kilo, and the ISSN recommends 1.4 to 2.0 g per kilo for people who train. The app aims for 2.2 g per kilo when gaining muscle, to keep some margin."),
                ("Is too much protein dangerous?", "In healthy adults, high intakes have not shown harmful effects on the kidneys in the available studies. With kidney disease it's different: ask your doctor."),
                ("Should I calculate from my current weight or my ideal weight?", "The app uses your current weight. With a lot of weight to lose, that overestimates your needs: a health professional may then start from a lower weight."),
            ],
        },
    },
    # -----------------------------------------------------------------------
    {
        "key": "sommeil", "slug_fr": "calcul-cycles-sommeil", "slug_en": "sleep-cycle-calculator", "date": DATE,
        "articles": ["combien-heures-sommeil-par-nuit", "routine-du-soir-pour-bien-dormir", "s-endormir-rapidement"],
        "methode": ["besoin-de-sommeil"],
        "fields": [
            {"k": "select", "name": "mode", "fr": "Je veux", "en": "I want to", "options": [
                ("wake", "me lever à une heure précise", "wake up at a set time"),
                ("bed", "savoir quand me réveiller si je me couche à…", "know when to wake if I go to bed at…"),
                ("now", "me coucher maintenant", "go to bed now")], "default": 0},
            {"k": "time", "name": "time", "fr": "Heure", "en": "Time", "default": "07:00", "show": "mode:wake bed"},
            {"k": "select", "name": "agegroup", "fr": "Mon âge", "en": "My age", "options": [
                ("teen", "14 à 17 ans", "14 to 17"), ("adult", "18 à 64 ans", "18 to 64"), ("senior", "65 ans et plus", "65 and over")], "default": 1},
            {"k": "number", "name": "cycle", "fr": "Durée d'un cycle (min)", "en": "Cycle length (min)", "default": "90", "min": 60, "max": 120, "step": 5},
            {"k": "number", "name": "latency", "fr": "Temps pour m'endormir (min)", "en": "Time to fall asleep (min)", "default": "15", "min": 0, "max": 90, "step": 5},
        ],
        "sources": ["hirshkowitz", "windred"],
        "fr": {
            "name": "Cycles de sommeil", "cta": "Calculer mon heure de coucher",
            "h1": "Calcul des cycles de sommeil", "intro": "À quelle heure te coucher pour te réveiller en fin de cycle.", "app_h2": "Ton sommeil, chaque nuit.", "pitch": "L'app apprend la longueur de tes propres cycles, nuit après nuit.",
            "title": "Calcul des cycles de sommeil : à quelle heure te coucher ?",
            "seo_title": "Calcul des cycles de sommeil : à quelle heure te coucher",
            "description": "Calcule l'heure de coucher ou de réveil idéale selon tes cycles de sommeil de 90 minutes et ton besoin selon ton âge, pour te réveiller en fin de cycle.",
            "lead": "Choisis ton heure de lever, ou dis quand tu te couches : le calculateur compte les cycles de sommeil et l'endormissement pour que ton réveil tombe en fin de cycle. Le calcul se fait sur ton appareil, rien n'est envoyé.",
            "body": """
<h2>Comment marche le calcul</h2>
<p>Une nuit s'organise en <strong>cycles d'environ 90 minutes</strong>, qui enchaînent sommeil léger, sommeil profond et sommeil paradoxal. Se réveiller en plein sommeil profond laisse plus groggy qu'un réveil en fin de cycle, quand le sommeil est plus léger.</p>
<p>Le calculateur part de ton heure de lever, retire un nombre entier de cycles, puis le temps qu'il te faut pour t'endormir, 15 minutes par défaut. En sens inverse, il ajoute l'endormissement et les cycles à ton heure de coucher. Si tu connais la longueur de tes cycles, par exemple grâce à ta montre, change-la : elle varie d'une personne à l'autre.</p>
<h2>Combien de cycles viser</h2>
<p>Le nombre de cycles surligné est le plus proche de ton <strong>besoin de sommeil</strong>, tel que l'app le calcule : le milieu de la fourchette de la National Sleep Foundation pour ton âge, soit 9 h de 14 à 17 ans, 8 h de 18 à 64 ans et 7 h 30 dès 65 ans. Avec des cycles de 90 minutes, un adulte tombe ainsi sur 5 cycles, 7 h 30 de sommeil. La méthode complète est sur la fiche <a href="/methode/besoin-de-sommeil.html">besoin de sommeil</a>.</p>
<p>Ces fourchettes restent larges : à âge égal, certains ont vraiment besoin de 7 heures, d'autres de 9. Si tu te réveilles fatigué malgré des nuits « dans les clous », teste un cycle de plus. Les repères par âge sont détaillés dans <a href="/articles/combien-heures-sommeil-par-nuit.html">combien d'heures de sommeil par nuit</a>.</p>
<h2>Les limites</h2>
<p>Les cycles ne sont pas des horloges : leur durée change au fil de la nuit et d'une nuit à l'autre, et ton endormissement aussi. Le calculateur donne un bon repère, pas une heure garantie. Un réveil qui sonne en plein cycle de temps en temps n'a rien de grave.</p>
<h2>Ce qui compte plus que l'heure exacte</h2>
<p>La régularité. Une étude publiée en 2024 a trouvé que la régularité du sommeil prédisait mieux le risque de mortalité que sa durée. Garder les mêmes heures de coucher et de lever, week-end compris, vaut plus que de viser la minute parfaite. Pour t'endormir plus facilement : <a href="/articles/routine-du-soir-pour-bien-dormir.html">la routine du soir pour bien dormir</a>.</p>
""",
            "faq": [
                ("Combien de cycles de sommeil par nuit ?", "En général 4 à 6 cycles d'environ 90 minutes. Pour un adulte, 5 cycles font 7 h 30 de sommeil, le plus proche du besoin moyen de 8 heures retenu par l'app."),
                ("Combien de temps dure un cycle de sommeil ?", "Environ 90 minutes en moyenne, mais la durée varie d'une personne à l'autre et au fil de la nuit. Si ta montre mesure tes cycles, tu peux saisir ta propre durée dans le calculateur."),
                ("Si je me couche maintenant, à quelle heure me réveiller ?", "Choisis « me coucher maintenant » : le calculateur part de l'heure actuelle, ajoute 15 minutes d'endormissement et te propose des réveils en fin de cycle."),
            ],
        },
        "en": {
            "name": "Sleep cycles", "cta": "Find my best bedtime",
            "h1": "Sleep cycle calculator", "intro": "What time to go to bed to wake up at the end of a cycle.", "app_h2": "Your sleep, every night.", "pitch": "The app learns the length of your own cycles, night after night.",
            "title": "Sleep cycle calculator: what time should you go to bed?",
            "seo_title": "Sleep cycle calculator: what time to go to bed",
            "description": "Find the best time to go to bed or wake up based on 90-minute sleep cycles and the sleep you need for your age, so you wake at the end of a cycle.",
            "lead": "Pick the time you need to get up, or tell it when you go to bed: the calculator counts sleep cycles and the time to fall asleep so you wake at the end of a cycle. Everything runs on your device, nothing is sent.",
            "body": """
<h2>How the calculation works</h2>
<p>A night is made of <strong>cycles of about 90 minutes</strong>, moving through light sleep, deep sleep and REM sleep. Waking up in deep sleep leaves you groggier than waking at the end of a cycle, when sleep is lighter.</p>
<p>The calculator starts from your wake-up time, subtracts a whole number of cycles, then the time it takes you to fall asleep, 15 minutes by default. The other way round, it adds the time to fall asleep and the cycles to your bedtime. If you know your own cycle length, from your watch for example, change it: it varies between people.</p>
<h2>How many cycles to aim for</h2>
<p>The highlighted number of cycles is the closest to your <strong>sleep need</strong>, as the app calculates it: the middle of the National Sleep Foundation range for your age, so 9 h from 14 to 17, 8 h from 18 to 64, and 7 h 30 from 65. With 90-minute cycles, an adult lands on 5 cycles, 7 h 30 of sleep. The full method is on the <a href="/methode/besoin-de-sommeil.html">sleep need</a> page.</p>
<p>Those ranges stay wide: at the same age, some people truly need 7 hours, others 9. If you wake up tired despite nights "by the book", try one more cycle. The benchmarks by age are detailed in <a href="/articles/combien-heures-sommeil-par-nuit.html">how many hours of sleep you need</a>.</p>
<h2>The limits</h2>
<p>Cycles aren't clocks: their length changes through the night and from one night to the next, and so does the time you take to fall asleep. The calculator gives a good guide, not a guaranteed time. An alarm that rings mid-cycle now and then is no big deal.</p>
<h2>What matters more than the exact time</h2>
<p>Regularity. A study published in 2024 found that sleep regularity predicted mortality risk better than sleep duration. Keeping the same bedtime and wake time, weekends included, beats chasing the perfect minute. To fall asleep more easily: <a href="/articles/routine-du-soir-pour-bien-dormir.html">an evening routine for better sleep</a>.</p>
""",
            "faq": [
                ("How many sleep cycles per night?", "Usually 4 to 6 cycles of about 90 minutes. For an adult, 5 cycles make 7 h 30 of sleep, the closest to the average 8-hour need the app uses."),
                ("How long is a sleep cycle?", "About 90 minutes on average, but it varies between people and through the night. If your watch measures your cycles, you can enter your own length in the calculator."),
                ("If I go to bed now, when should I wake up?", "Choose \"go to bed now\": the calculator starts from the current time, adds 15 minutes to fall asleep and suggests wake-up times at the end of a cycle."),
            ],
        },
    },
    # -----------------------------------------------------------------------
    {
        "key": "zones", "slug_fr": "calcul-zones-cardio", "slug_en": "heart-rate-zone-calculator", "date": DATE,
        "articles": ["zone-2-cardio-cest-quoi"],
        "methode": [],
        "fields": [AGE,
                   {"k": "number", "name": "hrmax", "fr": "FC max mesurée (facultatif)", "en": "Measured max HR (optional)", "min": 120, "max": 230, "step": 1, "placeholder": "bpm"}],
        "sources": ["tanaka", "seiler", "talk"],
        "fr": {
            "name": "Zones cardio", "cta": "Calculer mes zones cardio",
            "h1": "Calcul des zones cardio", "intro": "Ta fréquence cardiaque maximale et tes 5 zones d'entraînement.", "app_h2": "Tes zones, à chaque séance.", "pitch": "Avec ta montre, l'app lit tes zones cardio pendant chaque séance.",
            "title": "Calcul des zones cardio : ta FC max et tes 5 zones",
            "seo_title": "Calcul des zones cardio et de la FC max",
            "description": "Calcule ta fréquence cardiaque maximale avec la formule de Tanaka et tes 5 zones d'entraînement en battements par minute, dont la zone 2. Gratuit.",
            "lead": "Ton âge suffit, ou ta fréquence cardiaque maximale si tu l'as déjà mesurée : le calculateur donne tes 5 zones d'entraînement en battements par minute. Le calcul se fait sur ton appareil, rien n'est envoyé.",
            "body": """
<h2>Ta fréquence cardiaque maximale</h2>
<p>Tes zones se calculent en pourcentage de ta <strong>fréquence cardiaque maximale</strong>, ou FC max. La mesurer demande un effort maximal ; sinon, on l'estime d'après l'âge. La formule la plus connue, 220 moins l'âge, n'a jamais été validée par une étude. Le calculateur utilise celle de Tanaka, tirée en 2001 d'une méta-analyse de 351 études et d'une étude en laboratoire : <strong>208 − 0,7 × âge</strong>.</p>
<p>Les deux formules coïncident vers 40 ans, à 180 bpm. Elles s'écartent ensuite : à 20 ans, 200 bpm pour l'une, 194 pour Tanaka ; à 60 ans, 160 contre 166. Pour une personne donnée, l'erreur d'une formule peut dépasser 10 battements : si ta montre a déjà relevé ta FC max sur un effort à fond, saisis-la.</p>
<h2>Les 5 zones</h2>
<ul>
<li><strong>Zone 1, de 50 à 60 %</strong> : récupération active, l'échauffement, le retour au calme.</li>
<li><strong>Zone 2, de 60 à 70 %</strong> : l'endurance fondamentale. Tu peux tenir une conversation en phrases complètes.</li>
<li><strong>Zone 3, de 70 à 80 %</strong> : le tempo. Soutenu, la parole devient hachée.</li>
<li><strong>Zone 4, de 80 à 90 %</strong> : le seuil. Dur, quelques mots seulement.</li>
<li><strong>Zone 5, de 90 à 100 %</strong> : l'effort maximal, des intervalles courts.</li>
</ul>
<p>Ce découpage en tranches de 10 % est celui de l'app, et celui de la plupart des montres. Il reste une approximation : les vrais seuils dépendent de ta forme.</p>
<h2>La zone 2, la plus utile</h2>
<p>Les sportifs d'endurance passent l'essentiel de leur entraînement à basse intensité. Le repère le plus simple pour la zone 2 reste le test de la parole : essoufflé, mais capable de parler sans t'arrêter. Tout est expliqué dans <a href="/articles/zone-2-cardio-cest-quoi.html">la zone 2, c'est quoi</a>.</p>
<h2>Les limites</h2>
<p>La chaleur, la fatigue, la caféine ou la déshydratation font monter le cœur à effort égal. Certains traitements, comme les bêtabloquants, le ralentissent : dans ce cas, les zones calculées ne s'appliquent pas, et c'est à ton médecin de te donner tes repères. Pour estimer ta forme cardiorespiratoire : le <a href="/outils/calcul-vo2max.html">calcul de la VO₂max</a>.</p>
""",
            "faq": [
                ("Comment calculer sa zone 2 ?", "Prends 60 à 70 % de ta fréquence cardiaque maximale. À 40 ans, avec une FC max estimée à 180 bpm, la zone 2 va de 108 à 126 bpm. Vérifie avec le test de la parole : tu dois pouvoir parler en phrases complètes."),
                ("Quelle est la fréquence cardiaque maximale à 40 ans ?", "Environ 180 bpm d'après la formule de Tanaka (208 − 0,7 × 40). C'est une moyenne : ta valeur réelle peut s'en écarter de 10 battements ou plus."),
                ("La formule 220 moins l'âge est-elle fiable ?", "Elle n'a jamais été validée par une étude. La formule de Tanaka, 208 − 0,7 × âge, a été établie sur des milliers de personnes et colle mieux, surtout après 40 ans."),
            ],
        },
        "en": {
            "name": "Heart rate zones", "cta": "Calculate my heart rate zones",
            "h1": "Heart rate zone calculator", "intro": "Your maximum heart rate and your 5 training zones.", "app_h2": "Your zones, every session.", "pitch": "With your watch, the app reads your heart rate zones during every session.",
            "title": "Heart rate zone calculator: your max heart rate and 5 zones",
            "seo_title": "Heart rate zone calculator and max heart rate",
            "description": "Work out your maximum heart rate with the Tanaka formula and your 5 training zones in beats per minute, including zone 2. Free, no sign-up, runs on your device.",
            "lead": "Your age is enough, or your maximum heart rate if you have already measured it: the calculator gives your 5 training zones in beats per minute. Everything runs on your device, nothing is sent.",
            "body": """
<h2>Your maximum heart rate</h2>
<p>Your zones are percentages of your <strong>maximum heart rate</strong>, or max HR. Measuring it takes an all-out effort; otherwise it's estimated from age. The best-known formula, 220 minus age, was never validated by a study. The calculator uses the Tanaka formula, drawn in 2001 from a meta-analysis of 351 studies plus a lab study: <strong>208 − 0.7 × age</strong>.</p>
<p>The two formulas agree around 40, at 180 bpm. Then they drift apart: at 20, 200 bpm for one, 194 for Tanaka; at 60, 160 versus 166. For one person, a formula can be off by more than 10 beats: if your watch has already recorded your max during an all-out effort, enter it.</p>
<h2>The 5 zones</h2>
<ul>
<li><strong>Zone 1, 50 to 60%</strong>: active recovery, warm-up, cool-down.</li>
<li><strong>Zone 2, 60 to 70%</strong>: base endurance. You can hold a conversation in full sentences.</li>
<li><strong>Zone 3, 70 to 80%</strong>: tempo. Sustained, talking gets choppy.</li>
<li><strong>Zone 4, 80 to 90%</strong>: threshold. Hard, only a few words.</li>
<li><strong>Zone 5, 90 to 100%</strong>: maximal effort, short intervals.</li>
</ul>
<p>Splitting into 10% bands is what the app does, and what most watches do. It remains an approximation: your real thresholds depend on your fitness.</p>
<h2>Zone 2, the most useful</h2>
<p>Endurance athletes spend most of their training at low intensity. The simplest zone 2 check is still the talk test: breathing harder, but able to talk without stopping. It's all explained in <a href="/articles/zone-2-cardio-cest-quoi.html">what is zone 2 cardio</a>.</p>
<h2>The limits</h2>
<p>Heat, fatigue, caffeine or dehydration push your heart rate up for the same effort. Some medicines, such as beta-blockers, slow it down: in that case the calculated zones don't apply, and your doctor should give you your targets. To estimate your cardiorespiratory fitness: the <a href="/outils/calcul-vo2max.html">VO₂max calculator</a>.</p>
""",
            "faq": [
                ("How do I calculate my zone 2?", "Take 60 to 70% of your maximum heart rate. At 40, with an estimated max of 180 bpm, zone 2 runs from 108 to 126 bpm. Check it with the talk test: you should be able to speak in full sentences."),
                ("What is the maximum heart rate at 40?", "About 180 bpm with the Tanaka formula (208 − 0.7 × 40). It's an average: your real value can differ by 10 beats or more."),
                ("Is 220 minus age accurate?", "It was never validated by a study. The Tanaka formula, 208 − 0.7 × age, was built on thousands of people and fits better, especially after 40."),
            ],
        },
    },
    # -----------------------------------------------------------------------
    {
        "key": "vo2max", "slug_fr": "calcul-vo2max", "slug_en": "vo2max-calculator", "date": DATE,
        "articles": ["vo2max-comment-l-ameliorer"],
        "methode": ["vo2max"],
        "fields": [
            {"k": "select", "name": "method", "fr": "Méthode", "en": "Method", "options": [
                ("cooper", "Test de Cooper (12 min de course)", "Cooper test (12-minute run)"),
                ("hr", "Fréquences cardiaques (repos et max)", "Heart rates (resting and max)")], "default": 0},
            {"k": "distance", "show": "method:cooper"},
            {"k": "number", "name": "hrrest", "fr": "FC au repos", "en": "Resting HR", "min": 30, "max": 110, "step": 1, "placeholder": "bpm", "show": "method:hr"},
            {"k": "number", "name": "hrmax", "fr": "FC max (facultatif)", "en": "Max HR (optional)", "min": 120, "max": 230, "step": 1, "placeholder": "bpm", "show": "method:hr"},
            SEX, AGE],
        "sources": ["cooper", "uth", "kaminsky", "kodama", "mandsager"],
        "fr": {
            "name": "VO₂max", "cta": "Estimer ma VO₂max",
            "h1": "Calcul de la VO₂max", "intro": "Estime ta VO₂max et situe-toi face aux gens de ton âge.", "app_h2": "Ta VO₂max, dans le temps.", "pitch": "L'app suit ta VO₂max et en tire ton âge biologique.",
            "title": "Calcul de la VO₂max : estime-la et compare-la à ton âge",
            "seo_title": "Calcul de la VO2max : test de Cooper et valeurs par âge",
            "description": "Estime ta VO₂max avec le test de Cooper ou tes fréquences cardiaques, puis compare-la aux valeurs de référence de ton âge et de ton sexe (registre FRIEND).",
            "lead": "Une course de 12 minutes, ou tes fréquences cardiaques au repos et maximale : le calculateur estime ta VO₂max et te situe face aux gens de ton âge. Le calcul se fait sur ton appareil, rien n'est envoyé.",
            "body": """
<h2>Deux méthodes de terrain</h2>
<p><strong>Le test de Cooper</strong> : cours le plus loin possible en 12 minutes, sur piste ou avec un GPS. Kenneth Cooper a relié en 1968 cette distance à la VO₂max mesurée en laboratoire : VO₂max = (distance en mètres − 504,9) ÷ 44,73. Échauffe-toi 10 minutes avant et garde un rythme que tu peux tenir jusqu'au bout. Si tu n'as pas couru depuis longtemps, ou en cas de problème cardiaque, demande d'abord l'avis de ton médecin.</p>
<p><strong>Le rapport des fréquences cardiaques</strong> : sans effort, à partir de ta FC au repos et de ta FC max. Uth et ses collègues ont proposé en 2004 : VO₂max = 15,3 × FC max ÷ FC repos. Elle a été établie chez des hommes entraînés : pour les autres profils, elle est moins précise. Sans FC max mesurée, le calculateur l'estime avec la formule de Tanaka.</p>
<h2>Les valeurs de référence par âge</h2>
<p>La VO₂max culmine chez le jeune adulte puis baisse avec l'âge, et elle est en moyenne plus basse chez la femme. Le calculateur te situe face au registre américain FRIEND, qui a publié en 2015 les valeurs de 7 783 tests sur tapis chez des adultes en bonne santé :</p>
%(friend)s
<p>Ces valeurs viennent d'une population américaine testée en laboratoire. Elles donnent un ordre de grandeur, pas un verdict : une estimation de terrain peut s'écarter de plusieurs ml/kg/min d'une vraie mesure.</p>
<h2>Pourquoi elle compte</h2>
<p>La capacité cardiorespiratoire est l'un des plus puissants prédicteurs de la mortalité toutes causes : les grandes études qui l'ont mesurée vont dans le même sens, plus elle est haute, plus le risque est bas. Et ce sont les moins en forme qui gagnent le plus à progresser. La fiche complète : <a href="/methode/vo2max.html">la VO₂max, ta capacité cardiorespiratoire</a>.</p>
<h2>La faire progresser</h2>
<p>Du volume en endurance facile pour la base, une à deux séances d'intervalles par semaine pour pousser le plafond. Le plan complet est dans <a href="/articles/vo2max-comment-l-ameliorer.html">comment améliorer sa VO₂max</a>, et tes allures se calent avec le <a href="/outils/calcul-zones-cardio.html">calcul des zones cardio</a>.</p>
""",
            "faq": [
                ("Quelle est une bonne VO₂max ?", "Tout dépend de ton âge et de ton sexe. Dans le registre FRIEND, la médiane est de 42,4 ml/kg/min pour un homme de 30 à 39 ans et de 30,2 pour une femme du même âge. Au-dessus du 75e centile, tu fais partie des plus en forme de ton âge."),
                ("Comment faire le test de Cooper ?", "Après 10 minutes d'échauffement, cours la plus grande distance possible en 12 minutes, sur une piste ou avec un GPS, puis saisis-la dans le calculateur. Demande l'avis de ton médecin si tu reprends le sport ou en cas de problème cardiaque."),
                ("La VO₂max de ma montre est-elle fiable ?", "Les montres l'estiment pendant tes courses en extérieur, à partir de ton cœur et de ton allure. C'est utile pour suivre une tendance, moins pour connaître ta valeur exacte, qui demande un test en laboratoire."),
            ],
        },
        "en": {
            "name": "VO₂max", "cta": "Estimate my VO₂max",
            "h1": "VO₂max calculator", "intro": "Estimate your VO₂max and see how you compare with people your age.", "app_h2": "Your VO₂max, over time.", "pitch": "The app tracks your VO₂max and turns it into your biological age.",
            "title": "VO₂max calculator: estimate it and compare it with your age",
            "seo_title": "VO2max calculator: Cooper test and values by age",
            "description": "Estimate your VO₂max with the Cooper test or your heart rates, then compare it with reference values for your age and sex from the FRIEND registry. Free.",
            "lead": "A 12-minute run, or your resting and maximum heart rates: the calculator estimates your VO₂max and shows how you compare with people your age. Everything runs on your device, nothing is sent.",
            "body": """
<h2>Two field methods</h2>
<p><strong>The Cooper test</strong>: run as far as you can in 12 minutes, on a track or with GPS. In 1968, Kenneth Cooper linked that distance to VO₂max measured in the lab: VO₂max = (distance in metres − 504.9) ÷ 44.73. Warm up for 10 minutes first and keep a pace you can hold to the end. If you haven't run in a long time, or have a heart condition, ask your doctor first.</p>
<p><strong>The heart rate ratio</strong>: no effort needed, from your resting and maximum heart rates. Uth and colleagues proposed in 2004: VO₂max = 15.3 × max HR ÷ resting HR. It was built on trained men: for other profiles it is less accurate. Without a measured max, the calculator estimates it with the Tanaka formula.</p>
<h2>Reference values by age</h2>
<p>VO₂max peaks in young adulthood then declines with age, and it is lower on average in women. The calculator compares you with the US FRIEND registry, which published in 2015 the values of 7,783 treadmill tests in healthy adults:</p>
%(friend)s
<p>These values come from a US population tested in the lab. They give a ballpark, not a verdict: a field estimate can differ from a true measurement by several ml/kg/min.</p>
<h2>Why it matters</h2>
<p>Cardiorespiratory fitness is one of the strongest predictors of all-cause mortality: the large studies that measured it agree, the higher it is, the lower the risk. And the least fit have the most to gain. The full page: <a href="/methode/vo2max.html">VO₂max, your cardiorespiratory fitness</a>.</p>
<h2>Improving it</h2>
<p>Easy endurance volume for the base, one or two interval sessions a week to push the ceiling. The full plan is in <a href="/articles/vo2max-comment-l-ameliorer.html">how to improve your VO₂max</a>, and your paces line up with the <a href="/outils/calcul-zones-cardio.html">heart rate zone calculator</a>.</p>
""",
            "faq": [
                ("What is a good VO₂max?", "It depends on your age and sex. In the FRIEND registry, the median is 42.4 ml/kg/min for men aged 30 to 39 and 30.2 for women of the same age. Above the 75th percentile, you are among the fittest for your age."),
                ("How do I do the Cooper test?", "After a 10-minute warm-up, run the longest distance you can in 12 minutes, on a track or with GPS, then enter it in the calculator. Ask your doctor first if you're returning to exercise or have a heart condition."),
                ("Is my watch's VO₂max accurate?", "Watches estimate it during outdoor runs from your heart rate and pace. It's useful to follow a trend, less so to know your exact value, which takes a lab test."),
            ],
        },
    },
    # -----------------------------------------------------------------------
    {
        "key": "eau", "slug_fr": "calcul-besoin-eau", "slug_en": "water-intake-calculator", "date": DATE,
        "articles": ["combien-d-eau-boire-par-jour", "deshydratation-fatigue-signes"],
        "methode": [],
        "fields": [WEIGHT, AGE,
                   {"k": "temp"},
                   {"k": "check", "name": "humid", "fr": "Air très humide (70 % et plus)", "en": "Very humid air (70% or more)"},
                   {"k": "number", "name": "sport", "fr": "Sport aujourd'hui (heures, facultatif)", "en": "Exercise today (hours, optional)", "min": 0, "max": 12, "step": 0.25, "placeholder": "h"}],
        "sources": ["efsa_water", "sawka", "killer", "armstrong"],
        "fr": {
            "name": "Eau", "cta": "Calculer combien d'eau boire",
            "h1": "Calcul du besoin en eau", "intro": "Combien boire par jour, selon ton poids, la chaleur et ton sport.", "app_h2": "Ton hydratation, chaque jour.", "pitch": "L'app ajuste ton objectif à la météo du jour.",
            "title": "Calcul du besoin en eau : combien boire par jour ?",
            "seo_title": "Calcul du besoin en eau : combien boire par jour",
            "description": "Calcule combien d'eau boire par jour selon ton poids, ton âge, la chaleur et ton sport, avec la règle de l'app Ecleptic et les repères officiels de l'EFSA.",
            "lead": "Ton poids, ton âge, la température ressentie et ton sport du jour : le calculateur donne ton objectif de boissons par jour, et ce qu'il faut ajouter à l'effort. Le calcul se fait sur ton appareil, rien n'est envoyé.",
            "body": """
<h2>La règle appliquée</h2>
<p>Le calculateur reprend l'objectif que l'app fixe chaque jour :</p>
<ul>
<li><strong>35 ml par kilo</strong> de poids de corps, soit environ 2,5 L pour 70 kg ;</li>
<li><strong>− 5 % dès 55 ans</strong>, les réserves d'eau du corps baissant avec l'âge ;</li>
<li><strong>+ 2,5 % par degré</strong> de température ressentie au-delà de 24 °C, + 5 % si l'air est très humide, avec un maximum de + 30 % ;</li>
<li>un résultat gardé <strong>entre 1 et 4 litres</strong>, arrondi au quart de litre.</li>
</ul>
<h2>Ce que disent les repères officiels</h2>
<p>L'Autorité européenne de sécurité des aliments (EFSA) fixe des apports adéquats en eau totale de <strong>2,0 L par jour pour une femme et 2,5 L pour un homme</strong>, par climat tempéré et activité modérée. Ce total compte aussi l'eau des aliments, fruits, légumes, soupes et laitages en apportant une bonne part. L'objectif du calculateur porte sur tes boissons et reste volontairement généreux. Le détail, mythe des 8 verres compris : <a href="/articles/combien-d-eau-boire-par-jour.html">combien d'eau boire par jour</a>.</p>
<p>Toutes les boissons comptent, pas seulement l'eau plate. Même le café : dans un essai de 2014 sur 50 buveurs réguliers, quatre tasses par jour hydrataient aussi bien que de l'eau.</p>
<h2>Et pendant le sport</h2>
<p>L'effort ajoute ce que tu perds en transpirant, qui varie énormément selon la chaleur, l'intensité et la personne. Le repère souvent cité de l'American College of Sports Medicine est de 0,4 à 0,8 L par heure d'effort : le calculateur l'ajoute à part, à boire pendant et après. Pour un réglage précis, pèse-toi avant et après une séance : chaque kilo perdu correspond à environ un litre d'eau.</p>
<h2>Les bons repères au quotidien</h2>
<p>La soif et la couleur de tes urines restent tes meilleurs indicateurs : jaune pâle, tout va bien ; foncé, bois davantage. Boire beaucoup plus que ses besoins n'apporte rien, et sur les très longues épreuves, boire à l'excès peut même devenir dangereux. En cas d'insuffisance cardiaque ou rénale, suis l'avis de ton médecin, qui peut limiter tes apports.</p>
""",
            "faq": [
                ("Combien de litres d'eau par jour pour 70 kg ?", "Avec la règle de 35 ml par kilo, environ 2,5 L de boissons par jour, avant chaleur et sport. Les repères de l'EFSA, aliments compris, sont de 2,0 L pour une femme et 2,5 L pour un homme."),
                ("Le café et le thé comptent-ils dans l'eau de la journée ?", "Oui. Dans un essai de 2014, quatre tasses de café par jour hydrataient aussi bien que de l'eau chez des buveurs réguliers. Toutes les boissons comptent, comme l'eau contenue dans les aliments."),
                ("Combien boire en plus quand on fait du sport ?", "Environ 0,4 à 0,8 L par heure d'effort, selon la chaleur et ta transpiration. Te peser avant et après une séance te donne ta valeur : un kilo perdu correspond à environ un litre."),
            ],
        },
        "en": {
            "name": "Water", "cta": "Calculate how much water to drink",
            "h1": "Water intake calculator", "intro": "How much to drink a day, for your weight, the heat and your exercise.", "app_h2": "Your hydration, every day.", "pitch": "The app adjusts your target to the day's weather.",
            "title": "Water intake calculator: how much water should you drink a day?",
            "seo_title": "Water intake calculator: how much water to drink a day",
            "description": "Work out how much water to drink a day based on your weight, age, heat and exercise, with the Ecleptic app's rule and the official EFSA benchmarks.",
            "lead": "Your weight, your age, how hot it feels and today's exercise: the calculator gives your daily drinks target, and what to add for exercise. Everything runs on your device, nothing is sent.",
            "body": """
<h2>The rule applied</h2>
<p>The calculator uses the target the app sets every day:</p>
<ul>
<li><strong>35 ml per kilo</strong> of body weight (about 0.54 fl oz per pound), so about 2.5 L for 70 kg (154 lb);</li>
<li><strong>− 5% from age 55</strong>, as the body's water reserves shrink with age;</li>
<li><strong>+ 2.5% per degree</strong> of feels-like temperature above 24 °C (75 °F), + 5% if the air is very humid, up to + 30% in total;</li>
<li>a result kept <strong>between 1 and 4 litres</strong>, rounded to the nearest quarter litre.</li>
</ul>
<h2>What the official benchmarks say</h2>
<p>The European Food Safety Authority (EFSA) sets adequate total water intakes at <strong>2.0 L a day for women and 2.5 L for men</strong>, in a temperate climate with moderate activity. That total also counts water from food, with fruit, vegetables, soups and dairy providing a good share. The calculator's target is about your drinks and stays deliberately generous. The details, including the 8-glasses myth: <a href="/articles/combien-d-eau-boire-par-jour.html">how much water to drink a day</a>.</p>
<p>All drinks count, not just plain water. Even coffee: in a 2014 trial in 50 regular drinkers, four cups a day hydrated as well as water.</p>
<h2>And during exercise</h2>
<p>Exercise adds what you lose in sweat, which varies hugely with heat, intensity and the person. The often-cited American College of Sports Medicine benchmark is 0.4 to 0.8 L per hour of exercise: the calculator adds it separately, to drink during and after. To fine-tune it, weigh yourself before and after a session: each kilo lost is about a litre of water.</p>
<h2>Everyday signals</h2>
<p>Thirst and urine colour remain your best indicators: pale yellow, all good; dark, drink more. Drinking far beyond your needs brings nothing, and on very long events, drinking too much can even become dangerous. With heart or kidney failure, follow your doctor's advice, as they may limit your intake.</p>
""",
            "faq": [
                ("How many litres of water a day for 70 kg (154 lb)?", "With the 35 ml per kilo rule, about 2.5 L (85 fl oz) of drinks a day, before heat and exercise. EFSA benchmarks, food included, are 2.0 L for women and 2.5 L for men."),
                ("Do coffee and tea count toward daily water?", "Yes. In a 2014 trial, four cups of coffee a day hydrated as well as water in regular drinkers. All drinks count, as does the water in food."),
                ("How much more should I drink when I exercise?", "About 0.4 to 0.8 L per hour of exercise, depending on heat and how much you sweat. Weighing yourself before and after a session gives your own number: a kilo lost is about a litre."),
            ],
        },
    },
]

# Cohorte HUNT (Loe et al. 2013, tableau 1, lu sur PMC3654926 le 06/12/2026) : VO2max moyenne
# (ml/kg/min) des adultes en bonne santé par tranche d'âge (20-29 … 60-69, puis 70 ans et plus).
# Aussi recopié dans assets/outils.js (HUNT). Modèle public : ce ne sont PAS les références de l'app.
HUNT = {"male": [54.4, 49.1, 47.2, 42.6, 39.2, 35.3], "female": [43.0, 40.0, 38.4, 34.4, 31.1, 28.3]}


def _hunt_table(lang):
    fr = lang == "fr"
    f = (lambda x: ("%.1f" % x).replace(".", ",")) if fr else (lambda x: "%.1f" % x)
    ages = (["20 à 29 ans", "30 à 39 ans", "40 à 49 ans", "50 à 59 ans", "60 à 69 ans", "70 ans et plus"] if fr
            else ["20 to 29", "30 to 39", "40 to 49", "50 to 59", "60 to 69", "70 and over"])
    rows = "\n".join('<tr><td>%s</td><td class="n">%s</td><td class="n">%s</td></tr>' % (a, f(HUNT["male"][i]), f(HUNT["female"][i]))
                     for i, a in enumerate(ages))
    head = ("Âge", "Hommes", "Femmes") if fr else ("Age", "Men", "Women")
    cap = ("VO₂max moyenne en ml/kg/min, mesurée sur tapis chez 3 816 adultes en bonne santé : cohorte HUNT (Norvège), Loe et al. 2013."
           if fr else "Mean VO₂max in ml/kg/min, measured on a treadmill in 3,816 healthy adults: HUNT cohort (Norway), Loe et al. 2013.")
    return ('<div class="tablewrap"><table>\n<caption>%s</caption>\n<thead><tr><th>%s</th><th class="n">%s</th><th class="n">%s</th></tr></thead>\n<tbody>\n%s\n</tbody>\n</table></div>'
            % (cap, head[0], head[1], head[2], rows))


AGE_TOOL = {
    "key": "age", "slug_fr": "calcul-age-biologique", "slug_en": "biological-age-calculator", "date": DATE,
    "articles": [], "methode": ["age-biologique"],
    "fields": [
        {"k": "select", "name": "method", "fr": "Ta VO₂max", "en": "Your VO₂max", "options": [
            ("known", "Je la connais (montre, test)", "I know it (watch, test)"),
            ("cooper", "Je l'estime : test de Cooper (12 min)", "Estimate it: Cooper test (12 min)"),
            ("hr", "Je l'estime : fréquences cardiaques", "Estimate it: heart rates")], "default": 0},
        {"k": "number", "name": "vo2", "fr": "VO₂max (ml/kg/min)", "en": "VO₂max (ml/kg/min)", "min": 10, "max": 90, "step": 0.1, "placeholder": "ml/kg/min", "show": "method:known"},
        {"k": "distance", "show": "method:cooper"},
        {"k": "number", "name": "hrrest", "fr": "FC au repos", "en": "Resting HR", "min": 30, "max": 110, "step": 1, "placeholder": "bpm", "show": "method:hr"},
        {"k": "number", "name": "hrmax", "fr": "FC max (facultatif)", "en": "Max HR (optional)", "min": 120, "max": 230, "step": 1, "placeholder": "bpm", "show": "method:hr"},
        SEX, AGE],
    "sources": ["nes2014", "kaminsky", "loe", "kodama", "cooper", "uth"],
    "fr": {
        "name": "Âge biologique", "cta": "Calculer mon âge biologique",
        "h1": "Calcul de l'âge biologique", "intro": "Ton âge de forme, d'après ta VO₂max.",
        "app_h2": "Ton âge biologique, au quotidien.", "pitch": "L'app l'affine chaque jour avec tes habitudes.",
        "title": "Calcul de l'âge biologique : quel est ton âge de forme ?",
        "seo_title": "Calcul de l'âge biologique : ton âge de forme",
        "description": "Calcule ton âge biologique de forme à partir de ta VO₂max : l'âge auquel la moitié des adultes en bonne santé ont au moins ta capacité cardio.",
        "lead": "Ton âge de forme, d'après ta VO₂max.",
        "body": """
<h2>Ce que mesure ce calculateur</h2>
<p>Ton <strong>âge de forme</strong> : l'âge dont la VO₂max médiane, celle de l'adulte « du milieu », égale la tienne. Une équipe de l'université norvégienne NTNU a proposé cette notion à partir de la cohorte HUNT : une VO₂max haute pour ton âge te rajeunit, une VO₂max basse te vieillit. C'est le cœur de ce qu'on appelle souvent âge biologique, parce que la capacité cardiorespiratoire est l'un des plus puissants prédicteurs de la mortalité.</p>
<h2>Comment le calcul est fait</h2>
<p>D'abord ta VO₂max : saisis celle de ta montre, ou estime-la par le test de Cooper ou par tes fréquences cardiaques, comme dans le <a href="/outils/calcul-vo2max.html">calcul de la VO₂max</a>. Ensuite, le calculateur cherche l'âge auquel la VO₂max médiane du registre américain FRIEND, 7 783 tests sur tapis chez des adultes en bonne santé, égale la tienne, en interpolant entre les tranches d'âge :</p>
%(hunt)s
<p>Nous avons préféré ces références à celles de la cohorte HUNT, des adultes norvégiens nettement plus en forme que la moyenne, avec lesquelles le résultat serait beaucoup plus sévère.</p>
<h2>Ce que l'app ajoute</h2>
<p>Dans l'app, la VO₂max reste l'ancre de ton âge biologique, puis sept facteurs issus de tes habitudes l'ajustent, chacun borné. La logique est décrite sur la page <a href="/methode/age-biologique.html">l'âge biologique</a>. Les deux résultats peuvent donc différer.</p>
<h2>Le faire reculer</h2>
<p>La VO₂max s'entraîne à tout âge : de l'endurance facile pour la base, une à deux séances d'intervalles par semaine pour pousser le plafond. Le plan complet est dans <a href="/articles/vo2max-comment-l-ameliorer.html">comment améliorer sa VO₂max</a>.</p>
""",
        "faq": [
            ("Comment calculer son âge biologique ?", "La méthode la plus simple part de ta VO₂max : ton âge de forme est l'âge dont la VO₂max médiane égale la tienne. Saisis la VO₂max de ta montre, ou estime-la par un test de 12 minutes."),
            ("Quelle différence entre âge biologique et âge de forme ?", "L'âge de forme ne regarde que ta capacité cardiorespiratoire. Un âge biologique plus complet l'ajuste avec tes habitudes, comme le sommeil ou le tabac ; les tests sanguins ou épigénétiques mesurent encore autre chose."),
            ("Peut-on rajeunir son âge biologique ?", "Ton âge de forme, oui : la VO₂max progresse à tout âge avec de l'endurance facile et des intervalles. Gagner quelques ml/kg/min suffit à le faire reculer de plusieurs années."),
        ],
    },
    "en": {
        "name": "Biological age", "cta": "Calculate my biological age",
        "h1": "Biological age calculator", "intro": "Your fitness age, from your VO₂max.",
        "app_h2": "Your biological age, day by day.", "pitch": "The app refines it every day with your habits.",
        "title": "Biological age calculator: what is your fitness age?",
        "seo_title": "Biological age calculator: your fitness age",
        "description": "Work out your biological fitness age from your VO₂max: the age at which half of healthy adults have at least your cardio fitness. Free.",
        "lead": "Your fitness age, from your VO₂max.",
        "body": """
<h2>What this calculator measures</h2>
<p>Your <strong>fitness age</strong>: the age whose median VO₂max, that of the adult "in the middle", equals yours. A team at the Norwegian University of Science and Technology (NTNU) proposed this idea from the HUNT cohort: a high VO₂max for your age makes you younger, a low one makes you older. It is the core of what is often called biological age, because cardiorespiratory fitness is one of the strongest predictors of mortality.</p>
<h2>How the calculation works</h2>
<p>First your VO₂max: enter your watch's value, or estimate it with the Cooper test or your heart rates, as in the <a href="/outils/calcul-vo2max.html">VO₂max calculator</a>. Then the calculator finds the age at which the median VO₂max of the US FRIEND registry, 7,783 treadmill tests in healthy adults, equals yours, interpolating between age groups:</p>
%(hunt)s
<p>We chose these references over the HUNT cohort, Norwegian adults much fitter than average, which would make the result far more severe.</p>
<h2>What the app adds</h2>
<p>In the app, VO₂max remains the anchor of your biological age, then seven factors from your habits adjust it, each within limits. The logic is described on the <a href="/methode/age-biologique.html">biological age</a> page. The two results can therefore differ.</p>
<h2>Bringing it down</h2>
<p>VO₂max can be trained at any age: easy endurance for the base, one or two interval sessions a week to push the ceiling. The full plan is in <a href="/articles/vo2max-comment-l-ameliorer.html">how to improve your VO₂max</a>.</p>
""",
        "faq": [
            ("How do you calculate your biological age?", "The simplest method starts from your VO₂max: your fitness age is the age whose median VO₂max equals yours. Enter your watch's VO₂max, or estimate it with a 12-minute test."),
            ("What is the difference between biological age and fitness age?", "Fitness age only looks at your cardiorespiratory fitness. A fuller biological age adjusts it with your habits, such as sleep or smoking; blood or epigenetic tests measure something else again."),
            ("Can you lower your biological age?", "Your fitness age, yes: VO₂max improves at any age with easy endurance and intervals. Gaining a few ml/kg/min is enough to take several years off."),
        ],
    },
}
for _l in ("fr", "en"):
    AGE_TOOL[_l]["body"] = AGE_TOOL[_l]["body"] % {"hunt": _friend_table(_l)}
TOOLS.insert([t["key"] for t in TOOLS].index("vo2max") + 1, AGE_TOOL)

for _t in TOOLS:
    for _l in ("fr", "en"):
        if "%(friend)s" in _t[_l]["body"]:
            _t[_l]["body"] = _t[_l]["body"] % {"friend": _friend_table(_l)}

HUB = {
    "fr": {"crumb": "Outils", "label": "Outils gratuits",
           "seo": "Outils gratuits : calories, sommeil, VO2max, âge bio",
           "desc": "Huit calculateurs gratuits avec les règles de l'app Ecleptic : calories, déficit, protéines, sommeil, zones cardio, VO₂max, âge biologique et eau.",
           "h1": "Calculer,<br><span class=\"gold\">sans t'inscrire</span>.",
           "p": "Huit calculateurs qui appliquent les règles publiées de l'app, sources à l'appui. Le calcul se fait sur ton appareil : rien de ce que tu saisis n'est envoyé.",
           "item_label": "Calculateur", "open": "Ouvrir le calculateur →", "others": "Les autres calculateurs",
           "tag": "Outil gratuit &nbsp;&middot;&nbsp; Calcul sur ton appareil, rien n'est envoyé",
           "reward_h2": "Ce calcul, l'app le refait<br>chaque jour avec tes données.",
           "reward_p": "Ecleptic recalibre tes cibles sur tes pesées, tes repas, tes nuits et tes séances, et croise le tout en un seul score, chaque matin.",
           "callout": "Outil gratuit", "dl": "Télécharger l'application", "soon": "Bientôt sur l'App Store et Google Play",
           "note": "Calcul sur ton appareil, rien n'est envoyé.", "more": "Comment c'est calculé, questions et sources"},
    "en": {"crumb": "Tools", "label": "Free tools",
           "seo": "Free tools: calories, sleep, VO2max, biological age",
           "desc": "Eight free calculators using the Ecleptic app's rules: calories, deficit, protein, sleep, heart rate zones, VO₂max, biological age and water.",
           "h1": "Calculate,<br><span class=\"gold\">no sign-up</span>.",
           "p": "Eight calculators that apply the app's published rules, with sources. Everything runs on your device: nothing you enter is sent.",
           "item_label": "Calculator", "open": "Open the calculator →", "others": "Other calculators",
           "tag": "Free tool &nbsp;&middot;&nbsp; Runs on your device, nothing is sent",
           "reward_h2": "The app redoes this calculation<br>every day with your data.",
           "reward_p": "Ecleptic recalibrates your targets from your weigh-ins, meals, nights and sessions, and brings it all together in one score, every morning.",
           "callout": "Free tool", "dl": "Download the app", "soon": "Coming soon to the App Store and Google Play",
           "note": "Runs on your device, nothing is sent.", "more": "How it works, questions and sources"},
}
