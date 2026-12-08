-- Examen « Gestion de festivals » (SoundWave Productions) : tables ajoutées à la base de la source de données n°2.
-- DDL portable : exécutable tel quel sur MySQL 8 et sur H2 en mode MySQL.

-- 1. Lieux, festivals et éditions -------------------------------------------------------------------------------

CREATE TABLE pays (
    id  INT PRIMARY KEY,
    nom VARCHAR(60) NOT NULL UNIQUE
);

CREATE TABLE ville (
    id          INT PRIMARY KEY,
    nom         VARCHAR(80) NOT NULL,
    code_postal VARCHAR(10) NOT NULL,
    region      VARCHAR(60) NOT NULL
);

CREATE TABLE lieu (
    id       INT PRIMARY KEY,
    nom      VARCHAR(120) NOT NULL,
    adresse  VARCHAR(150) NOT NULL,
    ville_id INT NOT NULL,
    capacite INT NOT NULL,
    CONSTRAINT fk_lieu_ville FOREIGN KEY (ville_id) REFERENCES ville (id)
);

CREATE TABLE festival (
    id    INT PRIMARY KEY,
    nom   VARCHAR(80) NOT NULL UNIQUE,
    style VARCHAR(40) NOT NULL
);

-- Une édition par festival et par année ; le lieu peut changer d'une année sur l'autre
CREATE TABLE edition (
    id          INT PRIMARY KEY,
    festival_id INT NOT NULL,
    annee       INT NOT NULL,
    lieu_id     INT NOT NULL,
    date_debut  DATE NOT NULL,
    date_fin    DATE NOT NULL,
    CONSTRAINT uk_edition UNIQUE (festival_id, annee),
    CONSTRAINT fk_edition_festival FOREIGN KEY (festival_id) REFERENCES festival (id),
    CONSTRAINT fk_edition_lieu FOREIGN KEY (lieu_id) REFERENCES lieu (id)
);

CREATE TABLE scene (
    id         INT PRIMARY KEY,
    edition_id INT NOT NULL,
    nom        VARCHAR(60) NOT NULL,
    jauge      INT NOT NULL,
    CONSTRAINT fk_scene_edition FOREIGN KEY (edition_id) REFERENCES edition (id)
);

-- 2. Artistes et programmation ----------------------------------------------------------------------------------

CREATE TABLE genre (
    id      INT PRIMARY KEY,
    libelle VARCHAR(40) NOT NULL UNIQUE
);

-- type : Solo ou Groupe
CREATE TABLE artiste (
    id      INT PRIMARY KEY,
    nom     VARCHAR(100) NOT NULL,
    type    VARCHAR(10) NOT NULL,
    pays_id INT NOT NULL,
    CONSTRAINT fk_artiste_pays FOREIGN KEY (pays_id) REFERENCES pays (id)
);

CREATE TABLE artiste_genre (
    artiste_id INT NOT NULL,
    genre_id   INT NOT NULL,
    PRIMARY KEY (artiste_id, genre_id),
    CONSTRAINT fk_artiste_genre_artiste FOREIGN KEY (artiste_id) REFERENCES artiste (id),
    CONSTRAINT fk_artiste_genre_genre FOREIGN KEY (genre_id) REFERENCES genre (id)
);

CREATE TABLE musicien (
    id     INT PRIMARY KEY,
    nom    VARCHAR(60) NOT NULL,
    prenom VARCHAR(60) NOT NULL
);

-- Appartenance d'un musicien à un groupe (artiste de type Groupe) ; date_sortie NULL = toujours membre
CREATE TABLE membre_groupe (
    id          INT PRIMARY KEY,
    artiste_id  INT NOT NULL,
    musicien_id INT NOT NULL,
    instrument  VARCHAR(40) NOT NULL,
    date_entree DATE NOT NULL,
    date_sortie DATE,
    CONSTRAINT fk_membre_artiste FOREIGN KEY (artiste_id) REFERENCES artiste (id),
    CONSTRAINT fk_membre_musicien FOREIGN KEY (musicien_id) REFERENCES musicien (id)
);

-- premiere_partie_de_id : concert dont celui-ci assure la première partie (association réflexive)
CREATE TABLE concert (
    id                    INT PRIMARY KEY,
    scene_id              INT NOT NULL,
    artiste_id            INT NOT NULL,
    date_heure_debut      TIMESTAMP NOT NULL,
    duree_min             INT NOT NULL,
    cachet                DECIMAL(9, 2) NOT NULL,
    cachet_paye           BOOLEAN NOT NULL,
    premiere_partie_de_id INT,
    CONSTRAINT fk_concert_scene FOREIGN KEY (scene_id) REFERENCES scene (id),
    CONSTRAINT fk_concert_artiste FOREIGN KEY (artiste_id) REFERENCES artiste (id),
    CONSTRAINT fk_concert_premiere_partie FOREIGN KEY (premiere_partie_de_id) REFERENCES concert (id)
);

-- Besoins techniques et d'accueil d'un artiste pour une édition. categorie : Technique, Hébergement, Restauration
CREATE TABLE besoin_artiste (
    id          INT PRIMARY KEY,
    artiste_id  INT NOT NULL,
    edition_id  INT NOT NULL,
    categorie   VARCHAR(20) NOT NULL,
    description VARCHAR(200) NOT NULL,
    quantite    INT NOT NULL,
    CONSTRAINT fk_besoin_artiste FOREIGN KEY (artiste_id) REFERENCES artiste (id),
    CONSTRAINT fk_besoin_edition FOREIGN KEY (edition_id) REFERENCES edition (id)
);

-- 3. Billetterie ------------------------------------------------------------------------------------------------

-- Pass 1 jour, Pass week-end, Pass camping, VIP
CREATE TABLE type_billet (
    id         INT PRIMARY KEY,
    edition_id INT NOT NULL,
    libelle    VARCHAR(40) NOT NULL,
    quota      INT NOT NULL,
    CONSTRAINT fk_type_billet_edition FOREIGN KEY (edition_id) REFERENCES edition (id)
);

-- Paliers de prix successifs d'un type de billet (Early bird, Tarif 1...) : ordre croissant, nb_places par palier
CREATE TABLE palier_tarif (
    id             INT PRIMARY KEY,
    type_billet_id INT NOT NULL,
    ordre          INT NOT NULL,
    libelle        VARCHAR(30) NOT NULL,
    prix           DECIMAL(7, 2) NOT NULL,
    nb_places      INT NOT NULL,
    CONSTRAINT fk_palier_type_billet FOREIGN KEY (type_billet_id) REFERENCES type_billet (id)
);

CREATE TABLE code_promo (
    id               INT PRIMARY KEY,
    edition_id       INT NOT NULL,
    code             VARCHAR(20) NOT NULL,
    reduction_pct    INT NOT NULL,
    date_fin_validite DATE NOT NULL,
    CONSTRAINT fk_code_promo_edition FOREIGN KEY (edition_id) REFERENCES edition (id)
);

CREATE TABLE acheteur (
    id             INT PRIMARY KEY,
    nom            VARCHAR(60) NOT NULL,
    prenom         VARCHAR(60) NOT NULL,
    email          VARCHAR(150) NOT NULL UNIQUE,
    date_naissance DATE NOT NULL
);

-- statut : Payée ou Remboursée (date_remboursement renseignée)
CREATE TABLE commande (
    id                 INT PRIMARY KEY,
    acheteur_id        INT NOT NULL,
    date_commande      TIMESTAMP NOT NULL,
    code_promo_id      INT,
    statut             VARCHAR(20) NOT NULL,
    date_remboursement TIMESTAMP,
    CONSTRAINT fk_commande_acheteur FOREIGN KEY (acheteur_id) REFERENCES acheteur (id),
    CONSTRAINT fk_commande_code_promo FOREIGN KEY (code_promo_id) REFERENCES code_promo (id)
);

-- Billet nominatif ; prix_paye = prix du palier au moment de l'achat, après réduction éventuelle
CREATE TABLE billet (
    id              INT PRIMARY KEY,
    commande_id     INT NOT NULL,
    type_billet_id  INT NOT NULL,
    palier_tarif_id INT NOT NULL,
    code            VARCHAR(20) NOT NULL UNIQUE,
    nom_porteur     VARCHAR(60) NOT NULL,
    prenom_porteur  VARCHAR(60) NOT NULL,
    prix_paye       DECIMAL(7, 2) NOT NULL,
    CONSTRAINT fk_billet_commande FOREIGN KEY (commande_id) REFERENCES commande (id),
    CONSTRAINT fk_billet_type FOREIGN KEY (type_billet_id) REFERENCES type_billet (id),
    CONSTRAINT fk_billet_palier FOREIGN KEY (palier_tarif_id) REFERENCES palier_tarif (id)
);

-- Jours auxquels un billet donne accès
CREATE TABLE billet_jour (
    billet_id INT NOT NULL,
    jour      DATE NOT NULL,
    PRIMARY KEY (billet_id, jour),
    CONSTRAINT fk_billet_jour_billet FOREIGN KEY (billet_id) REFERENCES billet (id)
);

CREATE TABLE point_entree (
    id         INT PRIMARY KEY,
    edition_id INT NOT NULL,
    nom        VARCHAR(40) NOT NULL,
    CONSTRAINT fk_point_entree_edition FOREIGN KEY (edition_id) REFERENCES edition (id)
);

-- Scan d'un billet à l'entrée ; accepte FALSE = billet déjà utilisé ce jour-là
CREATE TABLE passage (
    id              INT PRIMARY KEY,
    billet_id       INT NOT NULL,
    point_entree_id INT NOT NULL,
    date_heure      TIMESTAMP NOT NULL,
    accepte         BOOLEAN NOT NULL,
    CONSTRAINT fk_passage_billet FOREIGN KEY (billet_id) REFERENCES billet (id),
    CONSTRAINT fk_passage_point FOREIGN KEY (point_entree_id) REFERENCES point_entree (id)
);

-- 4. Bénévoles --------------------------------------------------------------------------------------------------

-- parrain_id : bénévole expérimenté qui parraine celui-ci (association réflexive)
CREATE TABLE benevole (
    id                INT PRIMARY KEY,
    nom               VARCHAR(60) NOT NULL,
    prenom            VARCHAR(60) NOT NULL,
    email             VARCHAR(150) NOT NULL UNIQUE,
    telephone         VARCHAR(20),
    date_naissance    DATE NOT NULL,
    date_inscription  DATE NOT NULL,
    parrain_id        INT,
    CONSTRAINT fk_benevole_parrain FOREIGN KEY (parrain_id) REFERENCES benevole (id)
);

-- Équipe d'une édition, encadrée par un responsable lui-même bénévole
CREATE TABLE equipe (
    id             INT PRIMARY KEY,
    edition_id     INT NOT NULL,
    nom            VARCHAR(40) NOT NULL,
    responsable_id INT NOT NULL,
    CONSTRAINT fk_equipe_edition FOREIGN KEY (edition_id) REFERENCES edition (id),
    CONSTRAINT fk_equipe_responsable FOREIGN KEY (responsable_id) REFERENCES benevole (id)
);

CREATE TABLE equipe_membre (
    equipe_id   INT NOT NULL,
    benevole_id INT NOT NULL,
    PRIMARY KEY (equipe_id, benevole_id),
    CONSTRAINT fk_equipe_membre_equipe FOREIGN KEY (equipe_id) REFERENCES equipe (id),
    CONSTRAINT fk_equipe_membre_benevole FOREIGN KEY (benevole_id) REFERENCES benevole (id)
);

CREATE TABLE mission (
    id      INT PRIMARY KEY,
    libelle VARCHAR(40) NOT NULL UNIQUE
);

CREATE TABLE creneau (
    id                 INT PRIMARY KEY,
    edition_id         INT NOT NULL,
    mission_id         INT NOT NULL,
    debut              TIMESTAMP NOT NULL,
    fin                TIMESTAMP NOT NULL,
    benevoles_requis   INT NOT NULL,
    CONSTRAINT fk_creneau_edition FOREIGN KEY (edition_id) REFERENCES edition (id),
    CONSTRAINT fk_creneau_mission FOREIGN KEY (mission_id) REFERENCES mission (id)
);

CREATE TABLE affectation (
    creneau_id  INT NOT NULL,
    benevole_id INT NOT NULL,
    PRIMARY KEY (creneau_id, benevole_id),
    CONSTRAINT fk_affectation_creneau FOREIGN KEY (creneau_id) REFERENCES creneau (id),
    CONSTRAINT fk_affectation_benevole FOREIGN KEY (benevole_id) REFERENCES benevole (id)
);

-- 5. Partenaires et prestataires --------------------------------------------------------------------------------

-- type : Sponsor, Média, Mécène
CREATE TABLE partenaire (
    id   INT PRIMARY KEY,
    nom  VARCHAR(80) NOT NULL,
    type VARCHAR(20) NOT NULL
);

-- montant NULL pour un partenariat sans apport financier (contrepartie en nature)
CREATE TABLE partenariat (
    partenaire_id INT NOT NULL,
    edition_id    INT NOT NULL,
    montant       DECIMAL(9, 2),
    contrepartie  VARCHAR(200),
    PRIMARY KEY (partenaire_id, edition_id),
    CONSTRAINT fk_partenariat_partenaire FOREIGN KEY (partenaire_id) REFERENCES partenaire (id),
    CONSTRAINT fk_partenariat_edition FOREIGN KEY (edition_id) REFERENCES edition (id)
);

-- activite : Food truck, Bar, Merchandising
CREATE TABLE prestataire (
    id       INT PRIMARY KEY,
    nom      VARCHAR(80) NOT NULL,
    activite VARCHAR(30) NOT NULL
);

CREATE TABLE emplacement (
    id         INT PRIMARY KEY,
    edition_id INT NOT NULL,
    numero     INT NOT NULL,
    zone       VARCHAR(30) NOT NULL,
    CONSTRAINT fk_emplacement_edition FOREIGN KEY (edition_id) REFERENCES edition (id)
);

-- Un emplacement sans location est resté libre
CREATE TABLE location_emplacement (
    emplacement_id INT NOT NULL,
    prestataire_id INT NOT NULL,
    prix           DECIMAL(8, 2) NOT NULL,
    PRIMARY KEY (emplacement_id),
    CONSTRAINT fk_location_emplacement FOREIGN KEY (emplacement_id) REFERENCES emplacement (id),
    CONSTRAINT fk_location_prestataire FOREIGN KEY (prestataire_id) REFERENCES prestataire (id)
);
