-- Examen « Erasmus Tinder » (ErasMatch) : tables ajoutées à la base de la source de données n°1.
-- DDL portable : exécutable tel quel sur MySQL 8 et sur H2 en mode MySQL.
-- Les étudiants inscrits sur l'application sont dans la table utilisateur (etudiant est celle de la résidence).

-- 1. Référentiels ----------------------------------------------------------------------------------------------

CREATE TABLE pays (
    id       INT PRIMARY KEY,
    nom      VARCHAR(60) NOT NULL UNIQUE,
    code_iso CHAR(2) NOT NULL UNIQUE
);

CREATE TABLE ville (
    id      INT PRIMARY KEY,
    nom     VARCHAR(80) NOT NULL,
    pays_id INT NOT NULL,
    CONSTRAINT fk_ville_pays FOREIGN KEY (pays_id) REFERENCES pays (id)
);

CREATE TABLE etablissement (
    id       INT PRIMARY KEY,
    nom      VARCHAR(120) NOT NULL,
    type     VARCHAR(20) NOT NULL,
    ville_id INT NOT NULL,
    CONSTRAINT fk_etablissement_ville FOREIGN KEY (ville_id) REFERENCES ville (id)
);

CREATE TABLE filiere (
    id      INT PRIMARY KEY,
    libelle VARCHAR(60) NOT NULL UNIQUE
);

CREATE TABLE langue (
    id   INT PRIMARY KEY,
    nom  VARCHAR(40) NOT NULL UNIQUE,
    code CHAR(2) NOT NULL UNIQUE
);

CREATE TABLE centre_interet (
    id      INT PRIMARY KEY,
    libelle VARCHAR(60) NOT NULL UNIQUE
);

CREATE TABLE type_recherche (
    id      INT PRIMARY KEY,
    libelle VARCHAR(60) NOT NULL UNIQUE
);

-- 2. Utilisateurs et profils -------------------------------------------------------------------------------------

-- biographie et derniere_connexion peuvent être vides
CREATE TABLE utilisateur (
    id                 INT PRIMARY KEY,
    nom                VARCHAR(60) NOT NULL,
    prenom             VARCHAR(60) NOT NULL,
    email              VARCHAR(150) NOT NULL UNIQUE,
    date_naissance     DATE NOT NULL,
    genre              VARCHAR(10) NOT NULL,
    biographie         VARCHAR(300),
    etablissement_id   INT NOT NULL,
    filiere_id         INT NOT NULL,
    niveau_etudes      VARCHAR(10) NOT NULL,
    date_inscription   TIMESTAMP NOT NULL,
    derniere_connexion TIMESTAMP,
    CONSTRAINT fk_utilisateur_etablissement FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
    CONSTRAINT fk_utilisateur_filiere FOREIGN KEY (filiere_id) REFERENCES filiere (id)
);

CREATE TABLE photo (
    id             INT PRIMARY KEY,
    utilisateur_id INT NOT NULL,
    url            VARCHAR(200) NOT NULL,
    ordre          INT NOT NULL,
    CONSTRAINT fk_photo_utilisateur FOREIGN KEY (utilisateur_id) REFERENCES utilisateur (id)
);

-- niveau : A1, A2, B1, B2, C1, C2
CREATE TABLE langue_parlee (
    utilisateur_id INT NOT NULL,
    langue_id      INT NOT NULL,
    niveau         CHAR(2) NOT NULL,
    PRIMARY KEY (utilisateur_id, langue_id),
    CONSTRAINT fk_langue_parlee_utilisateur FOREIGN KEY (utilisateur_id) REFERENCES utilisateur (id),
    CONSTRAINT fk_langue_parlee_langue FOREIGN KEY (langue_id) REFERENCES langue (id)
);

CREATE TABLE langue_apprise (
    utilisateur_id INT NOT NULL,
    langue_id      INT NOT NULL,
    PRIMARY KEY (utilisateur_id, langue_id),
    CONSTRAINT fk_langue_apprise_utilisateur FOREIGN KEY (utilisateur_id) REFERENCES utilisateur (id),
    CONSTRAINT fk_langue_apprise_langue FOREIGN KEY (langue_id) REFERENCES langue (id)
);

CREATE TABLE utilisateur_interet (
    utilisateur_id    INT NOT NULL,
    centre_interet_id INT NOT NULL,
    PRIMARY KEY (utilisateur_id, centre_interet_id),
    CONSTRAINT fk_utilisateur_interet_utilisateur FOREIGN KEY (utilisateur_id) REFERENCES utilisateur (id),
    CONSTRAINT fk_utilisateur_interet_interet FOREIGN KEY (centre_interet_id) REFERENCES centre_interet (id)
);

CREATE TABLE utilisateur_recherche (
    utilisateur_id    INT NOT NULL,
    type_recherche_id INT NOT NULL,
    PRIMARY KEY (utilisateur_id, type_recherche_id),
    CONSTRAINT fk_utilisateur_recherche_utilisateur FOREIGN KEY (utilisateur_id) REFERENCES utilisateur (id),
    CONSTRAINT fk_utilisateur_recherche_type FOREIGN KEY (type_recherche_id) REFERENCES type_recherche (id)
);

-- 3. Échanges Erasmus ------------------------------------------------------------------------------------------

-- Accord d'échange entre deux établissements (association réflexive)
CREATE TABLE accord (
    id                 INT PRIMARY KEY,
    etablissement_1_id INT NOT NULL,
    etablissement_2_id INT NOT NULL,
    annee_debut        INT NOT NULL,
    annee_fin          INT NOT NULL,
    places_par_an      INT NOT NULL,
    CONSTRAINT fk_accord_etablissement_1 FOREIGN KEY (etablissement_1_id) REFERENCES etablissement (id),
    CONSTRAINT fk_accord_etablissement_2 FOREIGN KEY (etablissement_2_id) REFERENCES etablissement (id)
);

-- statut : Candidature, Acceptée, En cours, Terminée, Annulée
CREATE TABLE mobilite (
    id                        INT PRIMARY KEY,
    utilisateur_id            INT NOT NULL,
    accord_id                 INT NOT NULL,
    etablissement_accueil_id  INT NOT NULL,
    date_debut                DATE NOT NULL,
    date_fin                  DATE NOT NULL,
    statut                    VARCHAR(20) NOT NULL,
    CONSTRAINT fk_mobilite_utilisateur FOREIGN KEY (utilisateur_id) REFERENCES utilisateur (id),
    CONSTRAINT fk_mobilite_accord FOREIGN KEY (accord_id) REFERENCES accord (id),
    CONSTRAINT fk_mobilite_etablissement FOREIGN KEY (etablissement_accueil_id) REFERENCES etablissement (id)
);

-- 4. Swipes, matchs et messages ---------------------------------------------------------------------------------

-- choix : like, super like, passer (un seul choix par profil)
CREATE TABLE swipe (
    id         INT PRIMARY KEY,
    auteur_id  INT NOT NULL,
    cible_id   INT NOT NULL,
    choix      VARCHAR(15) NOT NULL,
    date_swipe TIMESTAMP NOT NULL,
    CONSTRAINT uk_swipe UNIQUE (auteur_id, cible_id),
    CONSTRAINT fk_swipe_auteur FOREIGN KEY (auteur_id) REFERENCES utilisateur (id),
    CONSTRAINT fk_swipe_cible FOREIGN KEY (cible_id) REFERENCES utilisateur (id)
);

-- « match » est un mot réservé en SQL : la table s'appelle matching. date_fin NULL = match toujours actif.
CREATE TABLE matching (
    id               INT PRIMARY KEY,
    utilisateur_1_id INT NOT NULL,
    utilisateur_2_id INT NOT NULL,
    date_match       TIMESTAMP NOT NULL,
    date_fin         TIMESTAMP,
    termine_par_id   INT,
    CONSTRAINT fk_matching_utilisateur_1 FOREIGN KEY (utilisateur_1_id) REFERENCES utilisateur (id),
    CONSTRAINT fk_matching_utilisateur_2 FOREIGN KEY (utilisateur_2_id) REFERENCES utilisateur (id),
    CONSTRAINT fk_matching_termine_par FOREIGN KEY (termine_par_id) REFERENCES utilisateur (id)
);

-- date_lecture NULL = message non lu
CREATE TABLE message (
    id           INT PRIMARY KEY,
    matching_id  INT NOT NULL,
    auteur_id    INT NOT NULL,
    contenu      VARCHAR(500) NOT NULL,
    date_envoi   TIMESTAMP NOT NULL,
    date_lecture TIMESTAMP,
    CONSTRAINT fk_message_matching FOREIGN KEY (matching_id) REFERENCES matching (id),
    CONSTRAINT fk_message_auteur FOREIGN KEY (auteur_id) REFERENCES utilisateur (id)
);

-- 5. Sécurité et modération -------------------------------------------------------------------------------------

CREATE TABLE blocage (
    bloqueur_id  INT NOT NULL,
    bloque_id    INT NOT NULL,
    date_blocage TIMESTAMP NOT NULL,
    PRIMARY KEY (bloqueur_id, bloque_id),
    CONSTRAINT fk_blocage_bloqueur FOREIGN KEY (bloqueur_id) REFERENCES utilisateur (id),
    CONSTRAINT fk_blocage_bloque FOREIGN KEY (bloque_id) REFERENCES utilisateur (id)
);

CREATE TABLE moderateur (
    id     INT PRIMARY KEY,
    nom    VARCHAR(60) NOT NULL,
    prenom VARCHAR(60) NOT NULL,
    email  VARCHAR(150) NOT NULL UNIQUE
);

-- moderateur_id, decision et date_decision restent vides tant que le signalement n'est pas traité.
-- decision : Aucune suite, Avertissement, Suspension, Exclusion
CREATE TABLE signalement (
    id               INT PRIMARY KEY,
    auteur_id        INT NOT NULL,
    signale_id       INT NOT NULL,
    motif            VARCHAR(40) NOT NULL,
    commentaire      VARCHAR(300),
    date_signalement TIMESTAMP NOT NULL,
    moderateur_id    INT,
    decision         VARCHAR(20),
    date_decision    TIMESTAMP,
    CONSTRAINT fk_signalement_auteur FOREIGN KEY (auteur_id) REFERENCES utilisateur (id),
    CONSTRAINT fk_signalement_signale FOREIGN KEY (signale_id) REFERENCES utilisateur (id),
    CONSTRAINT fk_signalement_moderateur FOREIGN KEY (moderateur_id) REFERENCES moderateur (id)
);

-- 6. Colocations ------------------------------------------------------------------------------------------------

CREATE TABLE annonce_colocation (
    id                 INT PRIMARY KEY,
    auteur_id          INT NOT NULL,
    adresse            VARCHAR(150) NOT NULL,
    ville_id           INT NOT NULL,
    loyer              DECIMAL(7, 2) NOT NULL,
    nb_places          INT NOT NULL,
    date_disponibilite DATE NOT NULL,
    description        VARCHAR(300),
    est_active         BOOLEAN NOT NULL,
    CONSTRAINT fk_annonce_auteur FOREIGN KEY (auteur_id) REFERENCES utilisateur (id),
    CONSTRAINT fk_annonce_ville FOREIGN KEY (ville_id) REFERENCES ville (id)
);

-- statut : En attente, Acceptée, Refusée
CREATE TABLE candidature (
    id               INT PRIMARY KEY,
    annonce_id       INT NOT NULL,
    candidat_id      INT NOT NULL,
    date_candidature TIMESTAMP NOT NULL,
    message          VARCHAR(300),
    statut           VARCHAR(20) NOT NULL,
    CONSTRAINT fk_candidature_annonce FOREIGN KEY (annonce_id) REFERENCES annonce_colocation (id),
    CONSTRAINT fk_candidature_candidat FOREIGN KEY (candidat_id) REFERENCES utilisateur (id)
);

-- 7. Associations et activités ----------------------------------------------------------------------------------

CREATE TABLE association (
    id       INT PRIMARY KEY,
    nom      VARCHAR(120) NOT NULL,
    ville_id INT NOT NULL,
    email    VARCHAR(150) NOT NULL,
    CONSTRAINT fk_association_ville FOREIGN KEY (ville_id) REFERENCES ville (id)
);

-- Événements organisés par les associations (prix 0 = gratuit)
CREATE TABLE activite (
    id          INT PRIMARY KEY,
    nom         VARCHAR(120) NOT NULL,
    description VARCHAR(300),
    date_heure  TIMESTAMP NOT NULL,
    lieu        VARCHAR(120) NOT NULL,
    ville_id    INT NOT NULL,
    prix        DECIMAL(6, 2) NOT NULL,
    places_max  INT NOT NULL,
    CONSTRAINT fk_activite_ville FOREIGN KEY (ville_id) REFERENCES ville (id)
);

CREATE TABLE activite_organisateur (
    activite_id    INT NOT NULL,
    association_id INT NOT NULL,
    PRIMARY KEY (activite_id, association_id),
    CONSTRAINT fk_organisateur_activite FOREIGN KEY (activite_id) REFERENCES activite (id),
    CONSTRAINT fk_organisateur_association FOREIGN KEY (association_id) REFERENCES association (id)
);

-- present NULL tant que l'activité n'a pas eu lieu
CREATE TABLE inscription (
    activite_id      INT NOT NULL,
    utilisateur_id   INT NOT NULL,
    date_inscription TIMESTAMP NOT NULL,
    present          BOOLEAN,
    PRIMARY KEY (activite_id, utilisateur_id),
    CONSTRAINT fk_inscription_activite FOREIGN KEY (activite_id) REFERENCES activite (id),
    CONSTRAINT fk_inscription_utilisateur FOREIGN KEY (utilisateur_id) REFERENCES utilisateur (id)
);

-- 8. Offre premium ----------------------------------------------------------------------------------------------

CREATE TABLE formule (
    id                   INT PRIMARY KEY,
    nom                  VARCHAR(30) NOT NULL UNIQUE,
    prix_mensuel         DECIMAL(5, 2) NOT NULL,
    super_likes_par_jour INT NOT NULL,
    voir_qui_like        BOOLEAN NOT NULL
);

-- Historique des abonnements : date_fin NULL = abonnement en cours.
-- prix_mensuel_paye peut différer du prix actuel de la formule (promotion, changement de tarif).
CREATE TABLE abonnement (
    id                INT PRIMARY KEY,
    utilisateur_id    INT NOT NULL,
    formule_id        INT NOT NULL,
    date_debut        DATE NOT NULL,
    date_fin          DATE,
    prix_mensuel_paye DECIMAL(5, 2) NOT NULL,
    montant_total     DECIMAL(7, 2) NOT NULL,
    CONSTRAINT fk_abonnement_utilisateur FOREIGN KEY (utilisateur_id) REFERENCES utilisateur (id),
    CONSTRAINT fk_abonnement_formule FOREIGN KEY (formule_id) REFERENCES formule (id)
);
