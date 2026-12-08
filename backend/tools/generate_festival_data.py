#!/usr/bin/env python3
"""Génère les données de l'examen « Gestion de festivals » (SoundWave Productions), de façon déterministe.

Usage :
    python3 tools/generate_festival_data.py > src/main/resources/sandbox/examen/festival/data.sql

Date de référence (« aujourd'hui ») : REFERENCE. Les éditions 2024 à 2026 ont eu lieu ; l'édition 2027 de Vague
Électrique est en prévente (programmation partielle, cachets non payés, aucun passage). Cohérence par construction :
- un artiste ne joue qu'une fois par édition, et les concerts d'une scène ne se chevauchent pas ;
- les billets d'un type sont vendus par paliers successifs, dans l'ordre des commandes ; le prix payé est celui du
  palier, diminué du code promo éventuellement valable à la date de la commande ;
- seuls les billets non remboursés des éditions passées ont des passages, aux jours auxquels ils donnent accès ;
- un bénévole appartient à une seule équipe par édition et n'est affecté qu'à des créneaux de sa mission.
"""
import random
import string
import unicodedata
from collections import defaultdict
from datetime import date, datetime, time, timedelta

REFERENCE = datetime(2026, 12, 1, 12, 0)
rng = random.Random(2027)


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


def between(start, end):
    span = int((end - start).total_seconds() // 60)
    return start + timedelta(minutes=rng.randint(0, max(span, 0)))


PRENOMS = ["Léa", "Chloé", "Manon", "Camille", "Inès", "Jade", "Louise", "Zoé", "Clara", "Sarah", "Emma", "Lucie", "Alice",
           "Julie", "Marie", "Anaïs", "Hugo", "Lucas", "Louis", "Nathan", "Théo", "Arthur", "Jules", "Raphaël", "Tom",
           "Maxime", "Paul", "Enzo", "Antoine", "Romain", "Julien", "Thomas", "Mathis", "Noah", "Adam", "Yanis"]
NOMS = ["Martin", "Bernard", "Dubois", "Thomas", "Robert", "Richard", "Petit", "Durand", "Leroy", "Moreau", "Simon",
        "Laurent", "Lefebvre", "Michel", "Garcia", "David", "Bertrand", "Roux", "Vincent", "Fournier", "Morel", "Girard",
        "André", "Mercier", "Dupont", "Lambert", "Bonnet", "François", "Martinez", "Legrand", "Garnier", "Faure",
        "Rousseau", "Blanc", "Guérin", "Muller", "Henry", "Roussel", "Nicolas", "Perrin", "Morin", "Mathieu", "Clément",
        "Gauthier", "Dumont", "Lopez", "Fontaine", "Chevalier", "Robin", "Masson", "Sanchez", "Gérard", "Nguyen", "Boyer"]

PAYS = ["France", "Royaume-Uni", "États-Unis", "Allemagne", "Belgique", "Canada", "Espagne", "Pays-Bas", "Suède", "Brésil"]
POIDS_PAYS = [55, 12, 10, 5, 5, 4, 3, 3, 2, 1]
VILLES = [("Saint-Malo", "35400", "Bretagne"), ("Beaune", "21200", "Bourgogne-Franche-Comté"),
          ("Dijon", "21000", "Bourgogne-Franche-Comté"), ("Lyon", "69002", "Auvergne-Rhône-Alpes"),
          ("Marseille", "13002", "Provence-Alpes-Côte d'Azur"), ("Rennes", "35000", "Bretagne")]
LIEUX = [("Plage du Grand Large", "Digue de la plage", 1, 25000), ("Château de Montclair", "Route des Vignes", 2, 18000),
         ("Domaine de la Combe", "Chemin de la Combe", 3, 22000), ("Esplanade des Docks", "Quai des Docks", 4, 8000),
         ("Friche du Port", "Boulevard du Port", 5, 12000)]
GENRES = ["Électro", "Techno", "House", "Rock", "Metal", "Punk", "Pop", "Jazz", "Soul", "Funk", "Hip-hop", "Rap", "R&B",
          "Reggae", "Folk"]
FESTIVALS = [  # nom, style, genres programmés, jours, mois/jour de début par année, lieux par année
    ("Vague Électrique", "Électro", ["Électro", "Techno", "House", "Pop"], 3, {2024: (7, 12), 2025: (7, 11), 2026: (7, 10), 2027: (7, 9)},
     {2024: 1, 2025: 1, 2026: 1, 2027: 1}),
    ("Rock au Château", "Rock", ["Rock", "Metal", "Punk", "Pop", "Folk"], 3, {2024: (6, 28), 2025: (6, 27), 2026: (6, 26)},
     {2024: 2, 2025: 2, 2026: 3}),
    ("Lyon Jazz Nights", "Jazz", ["Jazz", "Soul", "Funk", "Folk"], 4, {2024: (7, 3), 2025: (7, 2), 2026: (7, 1)},
     {2024: 4, 2025: 4, 2026: 4}),
    ("Hip-Hop Sessions", "Hip-hop", ["Hip-hop", "Rap", "R&B", "Reggae"], 2, {2024: (8, 24), 2025: (8, 23), 2026: (8, 22)},
     {2024: 5, 2025: 5, 2026: 5}),
]
SCENES = {"Vague Électrique": [("Grande scène", 15000), ("Scène Plage", 5000), ("Chapiteau", 2500)],
          "Rock au Château": [("Grande scène", 12000), ("Scène du Donjon", 3500)],
          "Lyon Jazz Nights": [("Grande scène", 4000), ("Club", 600)],
          "Hip-Hop Sessions": [("Main Stage", 8000), ("Block Party", 2000)]}
SCENES_2026_ROCK = [("Grande scène", 15000), ("Scène des Vignes", 4000), ("Le Club", 1200)]
INSTRUMENTS = {"Électro": ["Machines", "Synthétiseur", "Chant"], "Techno": ["Machines", "Synthétiseur"],
               "House": ["Platines", "Chant", "Synthétiseur"], "Rock": ["Chant", "Guitare", "Basse", "Batterie", "Clavier"],
               "Metal": ["Chant", "Guitare", "Basse", "Batterie"], "Punk": ["Chant", "Guitare", "Basse", "Batterie"],
               "Pop": ["Chant", "Guitare", "Clavier", "Batterie"], "Jazz": ["Saxophone", "Trompette", "Piano", "Contrebasse", "Batterie"],
               "Soul": ["Chant", "Clavier", "Basse", "Batterie"], "Funk": ["Basse", "Guitare", "Cuivres", "Batterie"],
               "Hip-hop": ["MC", "DJ", "Beatmaker"], "Rap": ["MC", "DJ"], "R&B": ["Chant", "Clavier"],
               "Reggae": ["Chant", "Basse", "Batterie", "Guitare"], "Folk": ["Chant", "Guitare", "Violon", "Accordéon"]}
MOTS = ["Lune", "Orage", "Comète", "Marée", "Lucioles", "Néon", "Velours", "Écho", "Mirage", "Aurore", "Brume", "Volcan",
        "Corail", "Sirène", "Tonnerre", "Horizon", "Satellite", "Pixel", "Cobalt", "Ambre", "Zénith", "Rivage", "Boussole",
        "Phare", "Cyclone", "Prisme", "Saphir", "Galaxie", "Fougère", "Mistral"]
EN = ["Midnight", "Neon", "Velvet", "Electric", "Silver", "Golden", "Wild", "Crystal", "Lunar", "Cosmic", "Northern",
      "Paper", "Concrete", "Hidden", "Burning"]
EN2 = ["Tides", "Wolves", "Engines", "Echoes", "Rivers", "Ghosts", "Machines", "Pilots", "Shadows", "Satellites", "Kings",
       "Waves", "Hearts", "Lights", "Storms"]


def main():
    print("-- Fichier généré par tools/generate_festival_data.py : ne pas modifier à la main.")
    print(f"-- Examen « Gestion de festivals ». Date de référence : {REFERENCE:%Y-%m-%d}\n")

    insert("pays", ["id", "nom"], [(i + 1, p) for i, p in enumerate(PAYS)])
    insert("ville", ["id", "nom", "code_postal", "region"], [(i + 1,) + v for i, v in enumerate(VILLES)])
    insert("lieu", ["id", "nom", "adresse", "ville_id", "capacite"], [(i + 1,) + l for i, l in enumerate(LIEUX)])
    insert("festival", ["id", "nom", "style"], [(i + 1, f[0], f[1]) for i, f in enumerate(FESTIVALS)])

    editions, scenes = [], []
    for fid, (nom, _, _, jours, debuts, lieux) in enumerate(FESTIVALS, start=1):
        for annee, (mois, jour) in sorted(debuts.items()):
            debut = date(annee, mois, jour)
            eid = len(editions) + 1
            editions.append((eid, fid, annee, lieux[annee], debut, debut + timedelta(days=jours - 1)))
            for snom, jauge in (SCENES_2026_ROCK if nom == "Rock au Château" and annee == 2026 else SCENES[nom]):
                scenes.append((len(scenes) + 1, eid, snom, jauge))
    insert("edition", ["id", "festival_id", "annee", "lieu_id", "date_debut", "date_fin"], editions)
    insert("scene", ["id", "edition_id", "nom", "jauge"], scenes)
    insert("genre", ["id", "libelle"], [(i + 1, g) for i, g in enumerate(GENRES)])
    genre_id = {g: i + 1 for i, g in enumerate(GENRES)}
    festival_de = {e[0]: FESTIVALS[e[1] - 1] for e in editions}
    passee = {e[0]: e[5] < REFERENCE.date() for e in editions}

    # ---------------------------------------------------------------------------------------------- artistes
    artistes, artiste_genres, noms_pris = [], [], set()
    par_genre = defaultdict(list)
    for gi, genre in enumerate(GENRES):
        for _ in range(14 if genre in ("Électro", "Techno", "Rock", "Jazz", "Hip-hop", "Rap", "Pop") else 8):
            groupe = rng.random() < (0.25 if genre in ("Électro", "Techno", "House", "Rap", "Hip-hop", "R&B") else 0.65)
            while True:
                if groupe:
                    nom = rng.choice([f"Les {rng.choice(MOTS)}s", f"{rng.choice(EN)} {rng.choice(EN2)}",
                                      f"{rng.choice(MOTS)} {rng.choice(MOTS)}", f"The {rng.choice(EN)} {rng.choice(EN2)}"])
                elif genre in ("Électro", "Techno", "House"):
                    nom = rng.choice([f"DJ {rng.choice(MOTS)}", f"{rng.choice(EN)} {rng.choice(MOTS)}",
                                      rng.choice(MOTS).upper() + rng.choice(["", " X", "4", "_"])])
                elif genre in ("Hip-hop", "Rap"):
                    nom = rng.choice([f"MC {rng.choice(MOTS)}", f"{rng.choice(PRENOMS)} {rng.choice(MOTS)}",
                                      f"Lil {rng.choice(MOTS)}", f"{rng.choice(MOTS)} Gang"])
                else:
                    nom = f"{rng.choice(PRENOMS)} {rng.choice(NOMS)}"
                if nom not in noms_pris:
                    break
            noms_pris.add(nom)
            aid = len(artistes) + 1
            artistes.append((aid, nom, "Groupe" if groupe else "Solo", rng.choices(range(1, len(PAYS) + 1), POIDS_PAYS)[0]))
            gs = {genre}
            if rng.random() < 0.35:
                gs.add(rng.choice([g for g in GENRES if g != genre]))
            for g in sorted(gs, key=GENRES.index):
                artiste_genres.append((aid, genre_id[g]))
                par_genre[g].append(aid)
    insert("artiste", ["id", "nom", "type", "pays_id"], artistes)
    insert("artiste_genre", ["artiste_id", "genre_id"], artiste_genres)
    genres_de = defaultdict(list)
    for a, g in artiste_genres:
        genres_de[a].append(GENRES[g - 1])

    musiciens, membres = [], []
    groupes = [a for a in artistes if a[1] and a[2] == "Groupe"]
    for a in groupes:
        instruments = INSTRUMENTS[genres_de[a[0]][0]]
        formation = date(rng.randint(2008, 2021), rng.randint(1, 12), 1)
        for k in range(rng.randint(2, 5)):
            if musiciens and rng.random() < 0.08:
                mid = rng.choice(musiciens)[0]  # musicien qui joue aussi dans un autre groupe
            else:
                mid = len(musiciens) + 1
                musiciens.append((mid, rng.choice(NOMS), rng.choice(PRENOMS)))
            instrument = instruments[k % len(instruments)]
            if rng.random() < 0.15:  # a quitté le groupe et a été remplacé
                sortie = formation + timedelta(days=rng.randint(400, 3000))
                if sortie < REFERENCE.date():
                    membres.append([a[0], mid, instrument, formation, sortie])
                    remplacant = len(musiciens) + 1
                    musiciens.append((remplacant, rng.choice(NOMS), rng.choice(PRENOMS)))
                    membres.append([a[0], remplacant, instrument, sortie + timedelta(days=rng.randint(10, 90)), None])
                    continue
            membres.append([a[0], mid, instrument, formation, None])
    insert("musicien", ["id", "nom", "prenom"], musiciens)
    insert("membre_groupe", ["id", "artiste_id", "musicien_id", "instrument", "date_entree", "date_sortie"],
           [[i + 1] + m for i, m in enumerate(membres)])

    # ---------------------------------------------------------------------------------------------- programmation
    concerts, besoins = [], []
    vedettes = defaultdict(list)  # artistes déjà têtes d'affiche : certains reviennent
    scenes_de = defaultdict(list)
    for s in scenes:
        scenes_de[s[1]].append(s)
    for e in editions:
        eid, _, annee, _, debut, fin = e
        nom_f, _, genres_f, _, _, _ = festival_de[eid]
        pool = sorted({a for g in genres_f for a in par_genre[g]})
        rng.shuffle(pool)
        disponibles = pool[:]
        annonce = annee == 2027
        jours = [debut + timedelta(days=i) for i in range((fin - debut).days + 1)]
        programmes = set()
        for jour in jours:
            for rang, scene in enumerate(scenes_de[eid]):
                grande = rang == 0
                creneaux = [(18, 0, 60), (19, 30, 75), (21, 15, 90), (23, 15, 90)] if grande else \
                    [(17, 0, 50), (18, 15, 60), (19, 45, 60), (21, 15, 75), (22, 45, 75)][:rng.randint(3, 5)]
                if annonce and (not grande or jour != jours[0]) and rng.random() < 0.6:
                    continue  # édition 2027 : programmation encore partielle
                tete = None
                for k, (h, m, duree) in enumerate(creneaux):
                    if grande and k == 2 and vedettes[nom_f] and rng.random() < 0.3:
                        artiste = rng.choice(vedettes[nom_f])  # tête d'affiche qui revient
                        if artiste in programmes:
                            artiste = None
                    else:
                        artiste = None
                    while artiste is None and disponibles:
                        candidat = disponibles.pop()
                        if candidat not in programmes:
                            artiste = candidat
                    if artiste is None:
                        break
                    programmes.add(artiste)
                    tete_affiche = grande and k >= 2
                    cachet = float(rng.randrange(40000, 150000, 500) if grande and k == 2 else
                                   rng.randrange(15000, 60000, 500) if tete_affiche else
                                   rng.randrange(3000, 20000, 250) if grande else rng.randrange(800, 9000, 100))
                    cid = len(concerts) + 1
                    debut_concert = datetime.combine(jour, time(h, m))
                    premiere_partie = None
                    concerts.append([cid, scene[0], artiste, debut_concert, duree, cachet,
                                     passee[eid] and rng.random() < 0.95, premiere_partie])
                    if grande and k == 2:
                        tete = cid
                        if artiste not in vedettes[nom_f]:
                            vedettes[nom_f].append(artiste)
                    for _ in range(rng.choice([0, 1, 1, 2, 3])):
                        categorie = rng.choice(["Technique", "Hébergement", "Restauration"])
                        description, quantite = {
                            "Technique": rng.choice([("Retours de scène", rng.randint(2, 8)), ("Micros sans fil", rng.randint(1, 6)),
                                                     ("Écran LED", 1), ("Machine à fumée", rng.randint(1, 3))]),
                            "Hébergement": rng.choice([("Chambres d'hôtel", rng.randint(1, 12)), ("Loge privative", 1)]),
                            "Restauration": rng.choice([("Repas végétariens", rng.randint(1, 10)), ("Repas sans gluten", rng.randint(1, 4)),
                                                        ("Catering en loge", 1)])}[categorie]
                        besoins.append((len(besoins) + 1, artiste, eid, categorie, description, quantite))
                # La première partie de la tête d'affiche est le concert qui la précède sur la grande scène
                if grande and tete is not None and rng.random() < 0.45:
                    precedent = next(c for c in concerts if c[0] == tete - 1)
                    if precedent[1] == scene[0]:
                        precedent[7] = tete
    # Les têtes d'affiche sont insérées avant leurs premières parties (clé étrangère vers une ligne déjà présente)
    concerts.sort(key=lambda c: (c[7] is not None, c[0]))
    insert("concert", ["id", "scene_id", "artiste_id", "date_heure_debut", "duree_min", "cachet", "cachet_paye",
                       "premiere_partie_de_id"], concerts)
    insert("besoin_artiste", ["id", "artiste_id", "edition_id", "categorie", "description", "quantite"], besoins)

    # ---------------------------------------------------------------------------------------------- billetterie
    PRIX = {"Vague Électrique": (55, 129, 79, 220), "Rock au Château": (49, 119, 69, 190),
            "Lyon Jazz Nights": (39, 109, None, 160), "Hip-Hop Sessions": (45, 79, None, 150)}
    types, paliers, codes = [], [], []
    for e in editions:
        eid, _, annee, _, debut, fin = e
        nom_f = festival_de[eid][0]
        jour, tout, camping, vip = PRIX[nom_f]
        inflation = 1 + 0.06 * (annee - 2024)
        offres = [("Pass 1 jour", jour, 260), (f"Pass {(fin - debut).days + 1} jours", tout, 220)]
        if camping:
            offres.append(("Pass camping", tout + camping, 90))
        offres.append(("VIP", vip, 30))
        for libelle, prix, quota in offres:
            tid = len(types) + 1
            types.append((tid, eid, libelle, quota))
            base = prix * inflation
            for ordre, (plib, coef, part) in enumerate([("Early bird", 0.8, 0.15), ("Tarif 1", 1.0, 0.35),
                                                        ("Tarif 2", 1.12, 0.35), ("Dernière minute", 1.25, 0.15)], start=1):
                paliers.append((len(paliers) + 1, tid, ordre, plib, round(base * coef, 2), max(5, int(quota * part))))
        for code, pct, mois_avant in [(f"EARLY{annee % 100}", 15, 5), ("ETUDIANT", 10, 0), (f"AMIS{annee % 100}", 20, 2)]:
            codes.append((len(codes) + 1, eid, code, pct, debut - timedelta(days=30 * mois_avant)))
    insert("type_billet", ["id", "edition_id", "libelle", "quota"], types)
    insert("palier_tarif", ["id", "type_billet_id", "ordre", "libelle", "prix", "nb_places"], paliers)
    insert("code_promo", ["id", "edition_id", "code", "reduction_pct", "date_fin_validite"], codes)

    acheteurs, emails = [], set()
    for aid in range(1, 2601):
        prenom, nom = rng.choice(PRENOMS), rng.choice(NOMS)
        email = f"{slug(prenom)}.{slug(nom)}@mail.example"
        n = 2
        while email in emails:
            email = f"{slug(prenom)}.{slug(nom)}{n}@mail.example"
            n += 1
        emails.add(email)
        acheteurs.append((aid, nom, prenom, email, date(rng.randint(1965, 2007), rng.randint(1, 12), rng.randint(1, 28))))
    insert("acheteur", ["id", "nom", "prenom", "email", "date_naissance"], acheteurs)
    fideles = rng.sample(range(1, len(acheteurs) + 1), 250)  # acheteurs qui reviennent chaque année

    commandes, billets, billet_jours, codes_billet = [], [], [], set()
    types_de = defaultdict(list)
    for t in types:
        types_de[t[1]].append(t)
    paliers_de = defaultdict(list)
    for p in paliers:
        paliers_de[p[1]].append(p)
    for e in editions:
        eid, _, annee, _, debut, fin = e
        jours = [debut + timedelta(days=i) for i in range((fin - debut).days + 1)]
        ouverture = datetime.combine(debut - timedelta(days=240), time(10))
        cloture = min(datetime.combine(debut, time(12)), REFERENCE)
        nb = 90 if annee == 2027 else rng.randint(200, 280)
        dates = sorted(between(ouverture, cloture) for _ in range(nb))
        vendus = defaultdict(int)
        prefixe = "".join(w[0] for w in festival_de[eid][0].replace("-", " ").split()).upper()
        for quand in dates:
            acheteur = rng.choice(fideles) if rng.random() < 0.25 else rng.randint(1, len(acheteurs))
            valides = [c for c in codes if c[1] == eid and c[4] >= quand.date()]
            code = rng.choice(valides) if valides and rng.random() < 0.12 else None
            rembourse = rng.random() < 0.03 and annee < 2027
            cmd = len(commandes) + 1
            commandes.append((cmd, acheteur, quand, code[0] if code else None, "Remboursée" if rembourse else "Payée",
                              quand + timedelta(days=rng.randint(2, 40)) if rembourse else None))
            type_choisi = rng.choices(types_de[eid], [40, 35, 15, 5][:len(types_de[eid])] if len(types_de[eid]) == 4
                                      else [45, 40, 5])[0]
            for k in range(rng.choices([1, 2, 3, 4, 5, 6], [30, 35, 12, 15, 5, 3])[0]):
                tid = type_choisi[0]
                if vendus[tid] >= type_choisi[3]:
                    break
                vendus[tid] += 1
                cumul, palier = 0, None
                for p in sorted(paliers_de[tid], key=lambda p: p[2]):
                    cumul += p[5]
                    if vendus[tid] <= cumul:
                        palier = p
                        break
                palier = palier or paliers_de[tid][-1]
                prix = round(palier[4] * (1 - (code[3] if code else 0) / 100), 2)
                porteur = acheteurs[acheteur - 1] if k == 0 else (None, rng.choice(NOMS), rng.choice(PRENOMS))
                while True:
                    code_billet = f"{prefixe}{annee % 100}-" + "".join(rng.choices(string.ascii_uppercase + string.digits, k=6))
                    if code_billet not in codes_billet:
                        break
                codes_billet.add(code_billet)
                bid = len(billets) + 1
                billets.append((bid, cmd, tid, palier[0], code_billet, porteur[1], porteur[2], prix, eid, rembourse))
                acces = [rng.choice(jours)] if type_choisi[2] == "Pass 1 jour" else jours
                billet_jours += [(bid, j) for j in acces]
    insert("commande", ["id", "acheteur_id", "date_commande", "code_promo_id", "statut", "date_remboursement"], commandes)
    insert("billet", ["id", "commande_id", "type_billet_id", "palier_tarif_id", "code", "nom_porteur", "prenom_porteur",
                      "prix_paye"], [b[:8] for b in billets])
    insert("billet_jour", ["billet_id", "jour"], billet_jours)

    points = []
    for e in editions:
        for nom in ["Entrée principale", "Entrée Nord"] + (["Entrée camping"] if len(types_de[e[0]]) == 4 else []):
            points.append((len(points) + 1, e[0], nom))
    insert("point_entree", ["id", "edition_id", "nom"], points)
    points_de = defaultdict(list)
    for p in points:
        points_de[p[1]].append(p[0])
    info_billet = {b[0]: b for b in billets}
    passages = []
    for bid, jour in billet_jours:
        _, _, _, _, _, _, _, _, eid, rembourse = info_billet[bid]
        if rembourse or not passee[eid] or rng.random() < 0.07:
            continue
        quand = datetime.combine(jour, time(rng.randint(14, 21), rng.randint(0, 59)))
        passages.append([bid, rng.choice(points_de[eid]), quand, True])
        if rng.random() < 0.02:  # billet partagé : second passage refusé
            passages.append([bid, rng.choice(points_de[eid]), quand + timedelta(minutes=rng.randint(5, 240)), False])
    passages.sort(key=lambda p: p[2])
    insert("passage", ["id", "billet_id", "point_entree_id", "date_heure", "accepte"],
           [[i + 1] + p for i, p in enumerate(passages)])

    # ---------------------------------------------------------------------------------------------- bénévoles
    benevoles, emails = [], set()
    for bid in range(1, 361):
        prenom, nom = rng.choice(PRENOMS), rng.choice(NOMS)
        email = f"{slug(prenom)}.{slug(nom)}.benevole@mail.example"
        n = 2
        while email in emails:
            email = f"{slug(prenom)}.{slug(nom)}.benevole{n}@mail.example"
            n += 1
        emails.add(email)
        inscription = date(2023, 1, 15) + timedelta(days=int((bid - 1) * 3.6) + rng.randint(0, 3))
        parrain = rng.randint(1, bid - 1) if bid > 40 and rng.random() < 0.3 else None
        telephone = None if rng.random() < 0.1 else f"06 {rng.randint(10, 99)} {rng.randint(10, 99)} {rng.randint(10, 99)} {rng.randint(10, 99)}"
        benevoles.append((bid, nom, prenom, email, telephone, date(rng.randint(1960, 2007), rng.randint(1, 12), rng.randint(1, 28)),
                          inscription, parrain))
    insert("benevole", ["id", "nom", "prenom", "email", "telephone", "date_naissance", "date_inscription", "parrain_id"],
           benevoles)

    MISSIONS = ["Accueil", "Bar", "Sécurité", "Propreté", "Loges des artistes", "Billetterie"]
    insert("mission", ["id", "libelle"], [(i + 1, m) for i, m in enumerate(MISSIONS)])
    equipes, membres_eq, creneaux, affectations = [], [], [], []
    for e in editions:
        eid, _, annee, _, debut, fin = e
        if annee == 2027:
            continue
        inscrits = [b for b in benevoles if b[6] < debut - timedelta(days=20)]
        venus = rng.sample(inscrits, min(len(inscrits), rng.randint(45, 70)))
        jours = [debut + timedelta(days=i) for i in range((fin - debut).days + 1)]
        for mi, mission in enumerate(MISSIONS, start=1):
            groupe = venus[mi - 1::len(MISSIONS)]
            if not groupe:
                continue
            responsable = min(groupe, key=lambda b: b[6])  # le plus ancien
            qid = len(equipes) + 1
            equipes.append((qid, eid, f"Équipe {mission}", responsable[0]))
            membres_eq += [(qid, b[0]) for b in groupe]
            for jour in jours:
                for h_debut, h_fin in [(14, 20), (20, 26)]:
                    cid = len(creneaux) + 1
                    requis = rng.randint(2, 6)
                    creneaux.append((cid, eid, mi, datetime.combine(jour, time(0)) + timedelta(hours=h_debut),
                                     datetime.combine(jour, time(0)) + timedelta(hours=h_fin), requis))
                    nb = requis if rng.random() < 0.8 else rng.randint(max(1, requis - 2), requis - 1)
                    affectations += [(cid, b[0]) for b in rng.sample(groupe, min(len(groupe), nb))]
    insert("equipe", ["id", "edition_id", "nom", "responsable_id"], equipes)
    insert("equipe_membre", ["equipe_id", "benevole_id"], membres_eq)
    insert("creneau", ["id", "edition_id", "mission_id", "debut", "fin", "benevoles_requis"], creneaux)
    insert("affectation", ["creneau_id", "benevole_id"], affectations)

    # ---------------------------------------------------------------------------------------------- partenaires
    PARTENAIRES = [("Brasserie du Littoral", "Sponsor"), ("Banque Horizon", "Sponsor"), ("Énergie Verte", "Sponsor"),
                   ("Cola Fresh", "Sponsor"), ("AutoMobile Plus", "Sponsor"), ("Télécom Ouest", "Sponsor"),
                   ("Radio Fréquence Sud", "Média"), ("Le Journal du Week-end", "Média"), ("Onde Jazz FM", "Média"),
                   ("Urban TV", "Média"), ("Magazine Riffs", "Média"), ("Fondation Arts Vivants", "Mécène"),
                   ("Région Bretagne Culture", "Mécène"), ("Mécénat Musique & Co", "Mécène"), ("Cave des Vignerons", "Sponsor"),
                   ("Glaces Artisanales Bretonnes", "Sponsor"), ("Vélo Location Express", "Sponsor"), ("Podcast Backstage", "Média")]
    insert("partenaire", ["id", "nom", "type"], [(i + 1,) + p for i, p in enumerate(PARTENAIRES)])
    partenariats = []
    for e in editions:
        for pid in sorted(rng.sample(range(1, len(PARTENAIRES) + 1), rng.randint(3, 7))):
            type_p = PARTENAIRES[pid - 1][1]
            if type_p == "Média":
                partenariats.append((pid, e[0], None, rng.choice(["Diffusion de spots radio", "Interviews des artistes",
                                                                  "Pages spéciales festival", "Captation de concerts"])))
            elif type_p == "Mécène":
                partenariats.append((pid, e[0], float(rng.randrange(2000, 25000, 500)), None))
            else:
                partenariats.append((pid, e[0], float(rng.randrange(5000, 90000, 1000)),
                                     rng.choice(["Logo sur l'affiche", "Bar à son nom", "Stand sur le site", None])))
    insert("partenariat", ["partenaire_id", "edition_id", "montant", "contrepartie"], partenariats)

    PRESTA = [("Food truck", ["Burger Express", "La Crêperie Mobile", "Tacos Loco", "Pizza Napoli", "Le Wok", "Fish & Chips Co",
                              "Veggie Kitchen", "Kebab du Port", "Les Galettes de Marie", "Churros & Co", "Bao Bao", "Poké Bowl"]),
              ("Bar", ["Bar à bières", "Le Cocktail Club", "Bar à vins", "Smoothies Frais", "Café Nomade", "Le Comptoir"]),
              ("Merchandising", ["T-shirts Festival", "Vinyles & Co", "Bijoux Artisanaux", "Chapeaux et Bobs", "Stickers Shop"])]
    prestataires = []
    for activite, noms in PRESTA:
        prestataires += [(len(prestataires) + 1 + i, n, activite) for i, n in enumerate(noms)]
    prestataires = [(i + 1, p[1], p[2]) for i, p in enumerate(prestataires)]
    insert("prestataire", ["id", "nom", "activite"], prestataires)
    emplacements, locations = [], []
    for e in editions:
        zones = ["Village food", "Allée centrale", "Espace bars"] + (["Camping"] if len(types_de[e[0]]) == 4 else [])
        louables = rng.sample(prestataires, len(prestataires))
        for numero in range(1, rng.randint(12, 20) + 1):
            zone = zones[(numero - 1) % len(zones)]
            empid = len(emplacements) + 1
            emplacements.append((empid, e[0], numero, zone))
            if louables and rng.random() < 0.85:
                prest = louables.pop()
                prix = float(rng.randrange(300, 1200, 50) if zone == "Camping" else rng.randrange(600, 2600, 50))
                locations.append((empid, prest[0], prix))
    insert("emplacement", ["id", "edition_id", "numero", "zone"], emplacements)
    insert("location_emplacement", ["emplacement_id", "prestataire_id", "prix"], locations)


if __name__ == "__main__":
    main()
