#!/usr/bin/env python3
"""Génère les données de l'examen « Erasmus Tinder » (ErasMatch), de façon déterministe.

Usage :
    python3 tools/generate_erasmus_data.py > src/main/resources/sandbox/examen/erasmus/data.sql

Date de référence (« aujourd'hui ») : REFERENCE. Cohérence garantie par construction :
- une mobilité passe par un accord dont l'établissement d'origine de l'étudiant est l'une des deux parties ;
- on ne swipe que des étudiants en mobilité dans la même ville au même semestre, une seule fois par profil ;
- un match naît de deux likes réciproques, à la date du second ; les messages suivent le match ;
- les présences aux activités ne sont renseignées que pour les activités passées.
"""
import random
import unicodedata
from collections import defaultdict
from datetime import date, datetime, time, timedelta

REFERENCE = datetime(2026, 12, 1, 12, 0)
rng = random.Random(2026)


def sql(value):
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return f"{value:.2f}"
    if isinstance(value, datetime):
        return "TIMESTAMP '" + value.strftime("%Y-%m-%d %H:%M:%S") + "'"
    if isinstance(value, date):
        return "DATE '" + value.isoformat() + "'"
    return "'" + str(value).replace("'", "''") + "'"


def insert(table, columns, rows, batch=500):
    print(f"-- {table} : {len(rows)} ligne(s)")
    for start in range(0, len(rows), batch):
        chunk = rows[start:start + batch]
        values = ",\n".join("  (" + ", ".join(sql(v) for v in row) + ")" for row in chunk)
        print(f"INSERT INTO {table} ({', '.join(columns)}) VALUES\n{values};")
    print()


def slug(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
                   if c.isalnum() or c in ".-")


def at(day, hour, minute=0):
    return datetime.combine(day, time(hour, minute))


def between(start, end):
    """Instant aléatoire entre deux datetime (à la minute)."""
    span = int((end - start).total_seconds() // 60)
    return start + timedelta(minutes=rng.randint(0, max(span, 0)))


# ------------------------------------------------------------------------------------------------ référentiels
PAYS = [  # nom, code, langue, villes
    ("France", "FR", "Français", ["Paris", "Lyon", "Bordeaux", "Lille"]),
    ("Espagne", "ES", "Espagnol", ["Madrid", "Barcelone", "Valence", "Séville"]),
    ("Italie", "IT", "Italien", ["Rome", "Milan", "Bologne"]),
    ("Allemagne", "DE", "Allemand", ["Berlin", "Munich"]),
    ("Portugal", "PT", "Portugais", ["Lisbonne", "Porto"]),
    ("Pays-Bas", "NL", "Néerlandais", ["Amsterdam", "Rotterdam"]),
    ("Belgique", "BE", "Français", ["Bruxelles", "Louvain"]),
    ("Irlande", "IE", "Anglais", ["Dublin"]),
    ("Suède", "SE", "Suédois", ["Stockholm", "Lund"]),
    ("Pologne", "PL", "Polonais", ["Cracovie", "Varsovie"]),
    ("République tchèque", "CZ", "Tchèque", ["Prague"]),
    ("Grèce", "GR", "Grec", ["Athènes"]),
]
LANGUES = [("Français", "fr"), ("Anglais", "en"), ("Espagnol", "es"), ("Italien", "it"), ("Allemand", "de"),
           ("Portugais", "pt"), ("Néerlandais", "nl"), ("Suédois", "sv"), ("Polonais", "pl"), ("Tchèque", "cs"),
           ("Grec", "el"), ("Japonais", "ja"), ("Chinois", "zh")]
PRENOMS = {
    "FR": (["Léa", "Chloé", "Manon", "Camille", "Inès", "Jade", "Louise", "Zoé", "Clara", "Sarah", "Emma", "Lucie"],
           ["Hugo", "Lucas", "Louis", "Nathan", "Théo", "Arthur", "Jules", "Raphaël", "Tom", "Maxime", "Paul", "Enzo"],
           ["Martin", "Bernard", "Dubois", "Thomas", "Robert", "Richard", "Petit", "Durand", "Leroy", "Moreau",
            "Simon", "Laurent", "Lefebvre", "Michel", "Garcia", "Roux", "Fournier", "Girard", "Bonnet", "Mercier"]),
    "ES": (["Lucía", "Sofía", "Martina", "María", "Paula", "Alba"], ["Hugo", "Martín", "Pablo", "Daniel", "Álvaro", "Diego"],
           ["García", "Fernández", "López", "Martínez", "Sánchez", "Pérez", "Gómez", "Ruiz", "Díaz", "Moreno"]),
    "IT": (["Giulia", "Sofia", "Aurora", "Alice", "Chiara", "Elena"], ["Leonardo", "Francesco", "Lorenzo", "Matteo", "Andrea", "Marco"],
           ["Rossi", "Russo", "Ferrari", "Esposito", "Bianchi", "Romano", "Colombo", "Ricci", "Marino", "Greco"]),
    "DE": (["Mia", "Hannah", "Lena", "Anna", "Lea", "Marie"], ["Ben", "Paul", "Jonas", "Felix", "Leon", "Lukas"],
           ["Müller", "Schmidt", "Schneider", "Fischer", "Weber", "Meyer", "Wagner", "Becker", "Hoffmann", "Schulz"]),
    "PT": (["Beatriz", "Mariana", "Inês", "Leonor", "Carolina"], ["João", "Rodrigo", "Tiago", "Duarte", "Miguel"],
           ["Silva", "Santos", "Ferreira", "Pereira", "Oliveira", "Costa", "Rodrigues", "Almeida"]),
    "NL": (["Emma", "Julia", "Sanne", "Fleur", "Noor"], ["Daan", "Sem", "Lars", "Bram", "Thijs"],
           ["de Jong", "Jansen", "de Vries", "van Dijk", "Bakker", "Visser", "Smit", "Meijer"]),
    "BE": (["Elise", "Louise", "Nora", "Marie", "Olivia"], ["Arthur", "Louis", "Victor", "Jules", "Noah"],
           ["Peeters", "Janssens", "Maes", "Jacobs", "Mertens", "Willems", "Claes", "Goossens"]),
    "IE": (["Aoife", "Saoirse", "Ciara", "Niamh", "Emily"], ["Conor", "Seán", "Cian", "Darragh", "Oisín"],
           ["Murphy", "Kelly", "O'Sullivan", "Walsh", "O'Brien", "Byrne", "Ryan", "O'Connor"]),
    "SE": (["Elsa", "Alice", "Maja", "Wilma", "Ebba"], ["Oscar", "William", "Elias", "Hugo", "Axel"],
           ["Andersson", "Johansson", "Karlsson", "Nilsson", "Eriksson", "Larsson", "Olsson", "Persson"]),
    "PL": (["Zuzanna", "Julia", "Maja", "Zofia", "Hanna"], ["Antoni", "Jan", "Jakub", "Szymon", "Filip"],
           ["Nowak", "Kowalski", "Wiśniewski", "Wójcik", "Kowalczyk", "Kamiński", "Lewandowski", "Zieliński"]),
    "CZ": (["Eliška", "Tereza", "Anna", "Adéla", "Natálie"], ["Jakub", "Jan", "Tomáš", "Matyáš", "Adam"],
           ["Novák", "Svoboda", "Novotný", "Dvořák", "Černý", "Procházka", "Kučera", "Veselý"]),
    "GR": (["Maria", "Eleni", "Katerina", "Sofia", "Georgia"], ["Giorgos", "Dimitris", "Nikos", "Kostas", "Yannis"],
           ["Papadopoulos", "Pappas", "Oikonomou", "Georgiou", "Nikolaou", "Dimitriou", "Vlachos", "Makris"]),
}
FILIERES = ["Informatique", "Droit", "Commerce", "Médecine", "Architecture", "Langues étrangères", "Économie",
            "Ingénierie", "Psychologie", "Arts et design", "Sciences politiques", "Biologie"]
NIVEAUX = ["L1", "L2", "L3", "L3", "M1", "M1", "M2", "Doctorat"]
INTERETS = ["Randonnée", "Cuisine", "Jeux vidéo", "Sorties", "Musées", "Football", "Musique", "Cinéma", "Photographie",
            "Voyages", "Danse", "Lecture", "Escalade", "Jeux de société", "Natation", "Yoga"]
RECHERCHES = ["Colocation", "Binôme de voyage", "Échange linguistique", "Amitié", "Relation amoureuse"]
BIOS = ["Toujours partant pour une sortie ou un road trip !", "Fan de cuisine du monde, je cherche des gens pour cuisiner ensemble.",
        "En Erasmus pour un semestre, je veux découvrir la ville et rencontrer du monde.",
        "Passionnée de photo, je cherche des partenaires d'exploration.", "Je cherche un tandem pour progresser en langue.",
        "Amateur de musées et de concerts.", "Je ne dis jamais non à un match de foot.", "Randonnées le week-end, soirées en semaine.",
        "Nouveau dans la ville, je cherche une coloc et des amis.", "Café, livres et longues balades."]
MESSAGES = ["Salut ! Ça va ?", "Hello, tu es là depuis quand ?", "Tu fais quoi ce week-end ?", "Trop bien ton profil !",
            "On se fait un café cette semaine ?", "Tu connais un bon resto pas cher ?", "Tu viens à la soirée de l'asso ?",
            "Je cherche aussi une coloc, tu as trouvé ?", "On pourrait pratiquer l'anglais ensemble.",
            "Haha oui carrément !", "Je suis dispo jeudi soir.", "Ok, on se retrouve devant la fac ?", "Merci, à bientôt !",
            "Tu as des conseils pour visiter la ville ?", "J'adore cette ville, et toi ?", "Désolé pour le retard de réponse !",
            "On organise un voyage le mois prochain, ça te tente ?", "Bonne soirée !"]


def main():
    print("-- Fichier généré par tools/generate_erasmus_data.py : ne pas modifier à la main.")
    print(f"-- Examen « Erasmus Tinder » (ErasMatch). Date de référence : {REFERENCE:%Y-%m-%d}\n")

    pays, villes, ville_pays = [], [], {}
    for pid, (nom, code, _, noms_villes) in enumerate(PAYS, start=1):
        pays.append((pid, nom, code))
        for v in noms_villes:
            vid = len(villes) + 1
            villes.append((vid, v, pid))
            ville_pays[vid] = pid
    insert("pays", ["id", "nom", "code_iso"], pays)
    insert("ville", ["id", "nom", "pays_id"], villes)

    etablissements = []
    for vid, vnom, _ in villes:
        etablissements.append((len(etablissements) + 1, f"Université de {vnom}", "Université", vid))
        if vid % 2 == 1:
            etablissements.append((len(etablissements) + 1, f"École de commerce de {vnom}", "École", vid))
        if vnom in ("Paris", "Lyon", "Madrid", "Berlin", "Milan"):
            etablissements.append((len(etablissements) + 1, f"École d'ingénieurs de {vnom}", "École", vid))
    insert("etablissement", ["id", "nom", "type", "ville_id"], etablissements)
    etab_ville = {e[0]: e[3] for e in etablissements}

    insert("filiere", ["id", "libelle"], [(i + 1, f) for i, f in enumerate(FILIERES)])
    insert("langue", ["id", "nom", "code"], [(i + 1, n, c) for i, (n, c) in enumerate(LANGUES)])
    langue_id = {n: i + 1 for i, (n, _) in enumerate(LANGUES)}
    insert("centre_interet", ["id", "libelle"], [(i + 1, x) for i, x in enumerate(INTERETS)])
    insert("type_recherche", ["id", "libelle"], [(i + 1, x) for i, x in enumerate(RECHERCHES)])

    # ---------------------------------------------------------------------------------------------- accords
    # Les destinations les plus demandées concentrent les accords (et donc les étudiants sur place)
    POPULAIRES = {"Barcelone": 9, "Lisbonne": 8, "Berlin": 7, "Madrid": 6, "Rome": 6, "Dublin": 5, "Prague": 5,
                  "Amsterdam": 4, "Paris": 4, "Lyon": 3, "Bologne": 3, "Valence": 3}
    accords, pairs = [], set()
    for e1 in etablissements:
        partners = [e for e in etablissements if ville_pays[e[3]] != ville_pays[e1[3]]]
        poids = [POPULAIRES.get(villes[e[3] - 1][1], 1) for e in partners]
        choisis = set()
        while len(choisis) < 4:
            choisis.add(rng.choices(range(len(partners)), poids)[0])
        for e2 in (partners[i] for i in sorted(choisis)):
            key = tuple(sorted((e1[0], e2[0])))
            if key in pairs:
                continue
            pairs.add(key)
            debut = rng.randint(2018, 2024)
            accords.append((len(accords) + 1, key[0], key[1], debut, debut + rng.choice([5, 6, 7, 8]), rng.randint(2, 10)))
    insert("accord", ["id", "etablissement_1_id", "etablissement_2_id", "annee_debut", "annee_fin", "places_par_an"], accords)
    accords_de = defaultdict(list)
    for a in accords:
        accords_de[a[1]].append((a, a[2]))
        accords_de[a[2]].append((a, a[1]))

    # ---------------------------------------------------------------------------------------------- utilisateurs
    # Les étudiants viennent surtout de France, d'Espagne, d'Italie et d'Allemagne
    poids_pays = [24, 14, 12, 10, 6, 5, 6, 4, 4, 6, 4, 5]
    utilisateurs, emails = [], set()
    pays_de = {}
    for uid in range(1, 601):
        pid = rng.choices(range(1, len(PAYS) + 1), poids_pays)[0]
        code = PAYS[pid - 1][1]
        genre = rng.choices(["F", "M", "Autre"], [49, 48, 3])[0]
        femmes, hommes, noms = PRENOMS[code]
        prenom = rng.choice(femmes if genre == "F" else hommes if genre == "M" else femmes + hommes)
        nom = rng.choice(noms)
        email = f"{slug(prenom)}.{slug(nom)}@mail.example"
        n = 2
        while email in emails:
            email = f"{slug(prenom)}.{slug(nom)}{n}@mail.example"
            n += 1
        emails.add(email)
        etabs_pays = [e for e in etablissements if ville_pays[e[3]] == pid]
        etab = rng.choice(etabs_pays)
        naissance = date(rng.randint(1999, 2006), rng.randint(1, 12), rng.randint(1, 28))
        inscription = between(datetime(2025, 1, 6), datetime(2026, 11, 20))
        connexion = None if rng.random() < 0.06 else between(inscription, REFERENCE)
        bio = None if rng.random() < 0.15 else rng.choice(BIOS)
        utilisateurs.append([uid, nom, prenom, email, naissance, genre, bio, etab[0], rng.randint(1, len(FILIERES)),
                             rng.choice(NIVEAUX), inscription, connexion])
        pays_de[uid] = pid
    insert("utilisateur", ["id", "nom", "prenom", "email", "date_naissance", "genre", "biographie", "etablissement_id",
                           "filiere_id", "niveau_etudes", "date_inscription", "derniere_connexion"], utilisateurs)
    inscrit_le = {u[0]: u[10] for u in utilisateurs}
    nom_complet = {u[0]: (u[2], u[1]) for u in utilisateurs}

    photos = []
    for u in utilisateurs:
        n = 0 if rng.random() < 0.05 else rng.randint(1, 6)
        for k in range(1, n + 1):
            photos.append((len(photos) + 1, u[0], f"https://cdn.erasmatch.example/photos/{u[0]}/{k}.jpg", k))
    insert("photo", ["id", "utilisateur_id", "url", "ordre"], photos)

    parlees, apprises, interets, recherches = [], [], [], []
    for u in utilisateurs:
        uid = u[0]
        maternelle = langue_id[PAYS[pays_de[uid] - 1][2]]
        langs = {maternelle: "C2"}
        if maternelle != langue_id["Anglais"]:
            langs[langue_id["Anglais"]] = rng.choice(["A2", "B1", "B1", "B2", "B2", "C1"])
        for autre in rng.sample(range(1, 12), rng.choice([0, 0, 1, 1, 2])):
            langs.setdefault(autre, rng.choice(["A1", "A2", "B1", "B2"]))
        parlees += [(uid, l, niv) for l, niv in sorted(langs.items())]
        for l in rng.sample([x for x in range(1, len(LANGUES) + 1) if x not in langs], rng.choice([0, 1, 1, 2])):
            apprises.append((uid, l))
        interets += [(uid, i) for i in sorted(rng.sample(range(1, len(INTERETS) + 1), rng.randint(2, 6)))]
        recherches += [(uid, r) for r in sorted(rng.sample(range(1, len(RECHERCHES) + 1), rng.randint(1, 3)))]
    insert("langue_parlee", ["utilisateur_id", "langue_id", "niveau"], parlees)
    insert("langue_apprise", ["utilisateur_id", "langue_id"], apprises)
    insert("utilisateur_interet", ["utilisateur_id", "centre_interet_id"], interets)
    insert("utilisateur_recherche", ["utilisateur_id", "type_recherche_id"], recherches)

    # ---------------------------------------------------------------------------------------------- mobilités
    SEMESTRES = {  # clé : (début, fin, statut si terminé à la date de référence)
        "2025-A": (date(2025, 9, 1), date(2026, 1, 31)),
        "2026-P": (date(2026, 2, 1), date(2026, 6, 30)),
        "2026-A": (date(2026, 9, 1), date(2027, 1, 31)),
        "2027-P": (date(2027, 2, 1), date(2027, 6, 30)),
    }
    mobilites = []
    presents = defaultdict(list)  # (semestre, ville) -> utilisateurs sur place
    for u in utilisateurs:
        uid, etab = u[0], u[7]
        options = accords_de[etab]
        if not options or rng.random() < 0.08:
            continue
        nb = rng.choices([1, 2], [82, 18])[0]
        semestres = sorted(rng.sample(["2025-A", "2026-P", "2026-A", "2026-A", "2027-P"], nb))
        deja = set()
        for sem in semestres:
            if sem in deja:
                continue
            deja.add(sem)
            accord, accueil = rng.choice(options)
            debut, fin = SEMESTRES[sem]
            if fin < REFERENCE.date():
                statut = "Annulée" if rng.random() < 0.05 else "Terminée"
            elif debut <= REFERENCE.date():
                statut = "Annulée" if rng.random() < 0.04 else "En cours"
            else:
                statut = rng.choice(["Candidature", "Candidature", "Acceptée", "Acceptée", "Annulée"])
            mobilites.append((len(mobilites) + 1, uid, accord[0], accueil, debut, fin, statut))
            if statut in ("Terminée", "En cours"):
                presents[(sem, etab_ville[accueil])].append(uid)
    insert("mobilite", ["id", "utilisateur_id", "accord_id", "etablissement_accueil_id", "date_debut", "date_fin", "statut"],
           mobilites)

    # ---------------------------------------------------------------------------------------------- swipes et matchs
    swipes, deja_swipe = [], set()
    for (sem, vid), groupe in sorted(presents.items()):
        debut, fin = SEMESTRES[sem]
        fin_swipes = min(at(fin, 23, 59), REFERENCE)
        for auteur in groupe:
            autres = [c for c in groupe if c != auteur]
            for cible in rng.sample(autres, int(len(autres) * rng.uniform(0.4, 0.9))):
                if (auteur, cible) in deja_swipe:
                    continue
                deja_swipe.add((auteur, cible))
                choix = rng.choices(["like", "super like", "passer"], [44, 6, 50])[0]
                quand = between(max(at(debut, 8), inscrit_le[auteur]), fin_swipes)
                swipes.append([auteur, cible, choix, quand])
    swipes.sort(key=lambda s: s[3])
    swipes = [[i + 1] + s for i, s in enumerate(swipes)]
    insert("swipe", ["id", "auteur_id", "cible_id", "choix", "date_swipe"], swipes)

    like = {(s[1], s[2]): s[4] for s in swipes if s[3] != "passer"}
    matchs = []
    for (a, b), quand in like.items():
        if a < b and (b, a) in like:
            date_match = max(quand, like[(b, a)])
            date_fin = termine_par = None
            if rng.random() < 0.18:
                date_fin = between(date_match + timedelta(days=1), min(date_match + timedelta(days=90), REFERENCE))
                if date_fin <= date_match:
                    date_fin = None
                else:
                    termine_par = rng.choice([a, b])
            matchs.append([a, b, date_match, date_fin, termine_par])
    matchs.sort(key=lambda m: m[2])
    matchs = [[i + 1] + m for i, m in enumerate(matchs)]
    insert("matching", ["id", "utilisateur_1_id", "utilisateur_2_id", "date_match", "date_fin", "termine_par_id"], matchs)

    messages = []
    for mid, a, b, date_match, date_fin, _ in matchs:
        if rng.random() < 0.25:
            continue
        limite = min(date_fin or REFERENCE, REFERENCE)
        quand = date_match
        auteur = rng.choice([a, b])
        for k in range(rng.randint(1, 24)):
            quand = quand + timedelta(minutes=rng.randint(2, 60 * 30))
            if quand >= limite:
                break
            dernier = quand + timedelta(hours=12) >= limite
            lecture = None if (dernier and rng.random() < 0.6) or rng.random() < 0.05 else \
                min(quand + timedelta(minutes=rng.randint(1, 600)), limite)
            messages.append((len(messages) + 1, mid, auteur, rng.choice(MESSAGES), quand, lecture))
            if rng.random() < 0.7:
                auteur = b if auteur == a else a
    insert("message", ["id", "matching_id", "auteur_id", "contenu", "date_envoi", "date_lecture"], messages)

    # ---------------------------------------------------------------------------------------------- modération
    passes = [s for s in swipes if s[3] == "passer"]
    blocages, deja_bloque = [], set()
    for s in rng.sample(passes, 45):
        if (s[1], s[2]) not in deja_bloque:
            deja_bloque.add((s[1], s[2]))
            blocages.append((s[1], s[2], min(s[4] + timedelta(hours=rng.randint(1, 200)), REFERENCE)))
    insert("blocage", ["bloqueur_id", "bloque_id", "date_blocage"], blocages)

    moderateurs = [(1, "Lambert", "Julie", "julie.lambert@erasmatch.example"),
                   (2, "Costa", "Rui", "rui.costa@erasmatch.example"),
                   (3, "Weber", "Anna", "anna.weber@erasmatch.example"),
                   (4, "Haddad", "Karim", "karim.haddad@erasmatch.example")]
    insert("moderateur", ["id", "nom", "prenom", "email"], moderateurs)

    MOTIFS = ["Faux profil", "Harcèlement", "Contenu inapproprié", "Spam", "Autre"]
    COMMENTAIRES = {"Faux profil": "Les photos semblent venir d'internet.", "Harcèlement": "Messages insistants malgré mes refus.",
                    "Contenu inapproprié": "Photo de profil choquante.", "Spam": "Envoie des liens publicitaires.",
                    "Autre": None}
    # Quelques profils problématiques concentrent les signalements
    recidivistes = rng.sample([u[0] for u in utilisateurs], 6)
    signalements = []
    for k in range(70):
        signale = rng.choice(recidivistes) if k < 30 else rng.choice(utilisateurs)[0]
        auteur = rng.choice([u[0] for u in utilisateurs if u[0] != signale])
        motif = rng.choice(MOTIFS)
        quand = between(datetime(2025, 9, 1), REFERENCE - timedelta(days=1))
        if rng.random() < 0.75:
            moderateur = rng.randint(1, 4)
            decision = rng.choices(["Aucune suite", "Avertissement", "Suspension", "Exclusion"], [35, 35, 20, 10])[0]
            date_decision = min(quand + timedelta(hours=rng.randint(2, 120)), REFERENCE)
        else:
            moderateur = decision = date_decision = None
        commentaire = COMMENTAIRES[motif] if rng.random() < 0.7 else None
        signalements.append((k + 1, auteur, signale, motif, commentaire, quand, moderateur, decision, date_decision))
    signalements.sort(key=lambda s: s[5])
    signalements = [(i + 1,) + s[1:] for i, s in enumerate(signalements)]
    insert("signalement", ["id", "auteur_id", "signale_id", "motif", "commentaire", "date_signalement", "moderateur_id",
                           "decision", "date_decision"], signalements)

    # ---------------------------------------------------------------------------------------------- colocations
    RUES = ["rue des Lilas", "avenue de la Gare", "rue du Marché", "boulevard Central", "rue de l'Université",
            "place du Port", "rue des Écoles", "rue Haute"]
    annonces, candidatures = [], []
    sur_place = [(sem, vid, uid) for (sem, vid), groupe in presents.items() if sem in ("2026-P", "2026-A") for uid in groupe]
    for sem, vid, auteur in rng.sample(sur_place, 70):
        debut, _ = SEMESTRES[sem]
        dispo = debut + timedelta(days=rng.randint(-20, 60))
        active = dispo >= REFERENCE.date() - timedelta(days=30) and rng.random() < 0.8
        aid = len(annonces) + 1
        annonces.append((aid, auteur, f"{rng.randint(1, 120)} {rng.choice(RUES)}", vid, float(rng.randrange(280, 950, 10)),
                         rng.randint(1, 3), dispo, rng.choice(["Chambre meublée, proche du centre.", "Grand appartement lumineux.",
                                                               "Coloc internationale, ambiance conviviale.", None]), active))
        voisins = [u for (s, v), g in presents.items() if v == vid and s == sem for u in g if u != auteur]
        for candidat in rng.sample(voisins, min(len(voisins), rng.choice([0, 0, 1, 2, 3, 4, 6]))):
            statut = rng.choices(["En attente", "Acceptée", "Refusée"], [40, 20, 40])[0] if active else \
                rng.choice(["Acceptée", "Refusée"])
            candidatures.append((len(candidatures) + 1, aid, candidat,
                                 min(at(dispo, 10) - timedelta(days=rng.randint(1, 40)) + timedelta(hours=rng.randint(0, 12)),
                                     REFERENCE), rng.choice(["Bonjour, la chambre est-elle toujours libre ?",
                                                             "Je suis calme et ordonné, disponible pour une visite.", None]),
                                 statut))
    insert("annonce_colocation", ["id", "auteur_id", "adresse", "ville_id", "loyer", "nb_places", "date_disponibilite",
                                  "description", "est_active"], annonces)
    insert("candidature", ["id", "annonce_id", "candidat_id", "date_candidature", "message", "statut"], candidatures)

    # ---------------------------------------------------------------------------------------------- associations et activités
    villes_actives = sorted({vid for (_, vid) in presents})
    associations = []
    for vid in villes_actives:
        vnom = villes[vid - 1][1]
        associations.append((len(associations) + 1, f"Erasmus Club {vnom}", vid, f"contact@erasmusclub-{slug(vnom)}.example"))
        if rng.random() < 0.5:
            associations.append((len(associations) + 1, f"International Students {vnom}", vid,
                                 f"hello@intl-{slug(vnom)}.example"))
    insert("association", ["id", "nom", "ville_id", "email"], associations)
    assos_de = defaultdict(list)
    for a in associations:
        assos_de[a[2]].append(a[0])

    TYPES = [("Soirée de bienvenue", "Bar du centre", 0, 150), ("Visite guidée de la vieille ville", "Office de tourisme", 5, 30),
             ("Excursion à la mer", "Départ gare routière", 35, 50), ("Tournoi de football", "Stade universitaire", 0, 80),
             ("Soirée karaoké", "Le Karaoké Club", 5, 60), ("Atelier cuisine du monde", "Maison des associations", 8, 20),
             ("Tandem linguistique", "Café des langues", 0, 40), ("Soirée de fin de semestre", "Salle des fêtes", 12, 200),
             ("Randonnée", "Parking du parc", 0, 35), ("Visite de musée", "Musée municipal", 6, 25)]
    activites, organisateurs, inscriptions = [], [], []
    for (sem, vid), groupe in sorted(presents.items()):
        debut, fin = SEMESTRES[sem]
        if not assos_de[vid] or len(groupe) < 4:
            continue
        for nom, lieu, prix, places in rng.sample(TYPES, rng.randint(3, 6)):
            quand = at(debut + timedelta(days=rng.randint(5, (fin - debut).days - 5)), rng.choice([10, 14, 18, 20, 21]))
            acid = len(activites) + 1
            activites.append((acid, nom, None if rng.random() < 0.4 else f"{nom} organisée pour les étudiants internationaux.",
                              quand, lieu, vid, float(prix), places))
            orgs = rng.sample(assos_de[vid], min(len(assos_de[vid]), rng.choice([1, 1, 1, 2])))
            organisateurs += [(acid, o) for o in orgs]
            participants = rng.sample(groupe, min(len(groupe), places, rng.randint(0, max(1, len(groupe) // 2))))
            for uid in participants:
                passe = quand < REFERENCE
                inscriptions.append((acid, uid, quand - timedelta(days=rng.randint(1, 20), hours=rng.randint(0, 12)),
                                     (rng.random() < 0.82) if passe else None))
    insert("activite", ["id", "nom", "description", "date_heure", "lieu", "ville_id", "prix", "places_max"], activites)
    insert("activite_organisateur", ["activite_id", "association_id"], organisateurs)
    insert("inscription", ["activite_id", "utilisateur_id", "date_inscription", "present"], inscriptions)

    # ---------------------------------------------------------------------------------------------- premium
    formules = [(1, "Plus", 4.99, 5, False), (2, "Gold", 9.99, 15, True), (3, "Platinum", 14.99, 50, True)]
    insert("formule", ["id", "nom", "prix_mensuel", "super_likes_par_jour", "voir_qui_like"], formules)
    abonnements = []
    for uid in rng.sample([u[0] for u in utilisateurs], 200):
        debut = (inscrit_le[uid] + timedelta(days=rng.randint(0, 60))).date()
        for _ in range(rng.choices([1, 2, 3], [65, 25, 10])[0]):
            if debut >= REFERENCE.date():
                break
            formule = rng.choices(formules, [50, 35, 15])[0]
            mois = rng.choice([1, 1, 2, 3, 6])
            fin = debut + timedelta(days=30 * mois)
            prix = round(formule[2] * rng.choice([1, 1, 1, 0.5, 0.7]), 2) if debut.year == 2026 else \
                round(formule[2] * rng.choice([1, 0.8]) - 1, 2)  # tarifs 2025 plus bas
            if fin > REFERENCE.date():
                fin_enregistree, mois_payes = None, max(1, (REFERENCE.date() - debut).days // 30 + 1)
            else:
                fin_enregistree, mois_payes = fin, mois
            abonnements.append((len(abonnements) + 1, uid, formule[0], debut, fin_enregistree, prix, round(prix * mois_payes, 2)))
            if fin_enregistree is None:
                break
            debut = fin + timedelta(days=rng.randint(20, 200))
    abonnements.sort(key=lambda a: a[3])
    abonnements = [(i + 1,) + a[1:] for i, a in enumerate(abonnements)]
    insert("abonnement", ["id", "utilisateur_id", "formule_id", "date_debut", "date_fin", "prix_mensuel_paye", "montant_total"],
           abonnements)


if __name__ == "__main__":
    main()
