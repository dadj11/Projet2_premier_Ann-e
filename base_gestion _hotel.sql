
-- Suppression et recréation de la base de données
DROP DATABASE hotelss;
CREATE DATABASE hotelss;
\c hotelss

-- Création des séquences pour les identifiants automatiques
CREATE SEQUENCE sec_id_cl INCREMENT 1 MINVALUE 1 START 1;
CREATE SEQUENCE sec_id_res INCREMENT 1 MINVALUE 1 START 1;
CREATE SEQUENCE sec_id_cat INCREMENT 1 MINVALUE 1 START 1;
CREATE SEQUENCE sec_id_chbr INCREMENT 1 MINVALUE 1 START 1;
CREATE SEQUENCE sec_id_lgn_re INCREMENT 1 MINVALUE 1 START 1;
CREATE SEQUENCE sec_id_pm INCREMENT 1 MINVALUE 1 START 1;

-- Création des tables principales avec leurs contraintes
CREATE TABLE categorie (
  id INTEGER PRIMARY KEY DEFAULT nextval('sec_id_cl'),
  nom VARCHAR NOT NULL,
  descriptions TEXT NOT NULL,
  tarif_cat INTEGER NOT NULL
);

CREATE TABLE client (
  id_cl INTEGER PRIMARY KEY DEFAULT nextval('sec_id_cat'),
  nom VARCHAR(15) NOT NULL,
  prenom VARCHAR(15) NOT NULL,
  numero_tel INTEGER NOT NULL,
  adresse VARCHAR(15),
  email TEXT
);

CREATE TABLE chambre (
  id INTEGER  DEFAULT nextval('sec_id_chbr'),
  numero varchar (10) DEFAULT '0',
  etat VARCHAR(15) DEFAULT 'libre',
  tarif_par_nuit INTEGER DEFAULT 000,
  id_categorie INTEGER REFERENCES categorie(id),
constraint pk_chambre PRIMARY KEY (id, numero));

CREATE TABLE reservation (
  id_res INTEGER PRIMARY KEY DEFAULT nextval('sec_id_res'),
  date_reservation TIMESTAMP DEFAULT now(),
  date_arriver DATE DEFAULT CURRENT_DATE,
  date_depart DATE DEFAULT CURRENT_DATE,
  etat VARCHAR(15) DEFAULT 'confirmée',
  id_client INTEGER REFERENCES client(id_cl) DEFAULT 1
);

CREATE TABLE paiemant (
  id INTEGER PRIMARY KEY DEFAULT nextval('sec_id_pm'),
  date_paiement TIMESTAMP DEFAULT now(),
  montan INTEGER DEFAULT 000,
  mode_paiement VARCHAR(15) NOT NULL,
  id_reservation INTEGER REFERENCES reservation(id_res)
);

CREATE TABLE ligne_reservation (
  id INTEGER PRIMARY KEY DEFAULT nextval('sec_id_lgn_re'),
  nombre_personne INTEGER NOT NULL,
  tarif_appliqué INTEGER DEFAULT 0,
  numero_chambre VARCHAR(10) ,
  id_reservation INTEGER REFERENCES reservation(id_res)
);


CREATE SEQUENCE numero_chambre_seq
INCREMENT 1
MINVALUE 1
START 1;

CREATE OR REPLACE FUNCTION numero_chambre()
RETURNS TRIGGER AS $$
DECLARE 
    numeros varchar :='CH';
BEGIN
    numeros := numeros || '00' || NEXTVAL('numero_chambre_seq');
    -- Génération du code client basé sur le nom et le prénom
    update chambre set numero= numeros where id =new.id;
    return new;   
END;
$$ LANGUAGE plpgsql;

create trigger code_tigger after insert on chambre 
for each row 
execute procedure numero_chambre();

CREATE or REPLACE FUNCTION tarif_app()RETURNS trigger
AS $ligne_reservation$
BEGIN
 
    update ligne_reservation set tarif_appliqué=(select tarif_par_nuit from chambre where numero_chambre=numero);
    RETURN new;
END;
$ligne_reservation$
LANGUAGE plpgsql;


CREATE trigger ligne_reservation after insert on ligne_reservation for each row execute procedure tarif_app();
-- Insertion initiale pour test
INSERT INTO client (nom, prenom, numero_tel, adresse, email)
VALUES ('dadja', 'godwin', 71084270, 'sokode', 'dadjagodwin@gmail.com');

-- Trigger pour assigner automatiquement l'ID client à une réservation
CREATE OR REPLACE FUNCTION id_cl_aj() RETURNS trigger AS $reservation$
DECLARE
  nouv_id_res INTEGER;
BEGIN
  SELECT count(id_res) INTO nouv_id_res FROM reservation;
  UPDATE reservation SET id_client = NEW.id_cl WHERE id_res = nouv_id_res;
  RETURN OLD;
END;
$reservation$ LANGUAGE plpgsql;

CREATE TRIGGER reservation
AFTER INSERT ON client
FOR EACH ROW EXECUTE PROCEDURE id_cl_aj();

-- Insertion test pour catégorie et chambre
INSERT INTO categorie(nom, descriptions, tarif_cat)
VALUES ('luxe', 'climatisée lit 2 place et television integre', 15000);

INSERT INTO chambre (numero, etat, tarif_par_nuit, id_categorie)
VALUES (12, 'libre', 1200, 1);

-- Trigger pour attribuer automatiquement l'id_reservation à une ligne de réservation
CREATE OR REPLACE FUNCTION id_res_lgn_res() RETURNS trigger AS $$
DECLARE
  id_r INTEGER;
  id_l INTEGER;
BEGIN
  SELECT count(id_res) INTO id_r FROM reservation;
  SELECT count(id) INTO id_l FROM ligne_reservation;
  UPDATE ligne_reservation SET id_reservation = id_r WHERE id = id_l;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER lgn
AFTER INSERT ON ligne_reservation
FOR EACH ROW EXECUTE PROCEDURE id_res_lgn_res();

-- Trigger pour mettre à jour l'état des chambres en "occupée" automatiquement
CREATE OR REPLACE FUNCTION maj_etat_chambre() RETURNS trigger AS $$
BEGIN
  UPDATE chambre
  SET etat = 'occupée'
  WHERE numero IN (
    SELECT lr.numero_chambre
    FROM ligne_reservation lr, reservation r
    WHERE lr.id_reservation = r.id_res AND r.date_depart >= CURRENT_DATE AND r.etat = 'confirmée'
  );
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_maj_etat_chambre
AFTER INSERT  ON ligne_reservation
FOR EACH ROW EXECUTE PROCEDURE maj_etat_chambre();
CREATE TRIGGER trg_maj_etat_chm
AFTER INSERT or update  ON reservation
FOR EACH ROW EXECUTE PROCEDURE maj_etat_chambre();

-- Trigger pour calculer automatiquement le tarif d'une chambre (par exemple, 24 * tarif de la catégorie)
CREATE OR REPLACE FUNCTION tarif_chbre() RETURNS trigger AS $$
BEGIN
  UPDATE chambre
  SET tarif_par_nuit = 24 * (
    SELECT tarif_cat FROM categorie WHERE NEW.id_categorie = categorie.id
  );
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tarif_chbres
AFTER INSERT ON chambre
FOR EACH ROW EXECUTE PROCEDURE tarif_chbre();

-- Trigger pour libérer les chambres dont la réservation est dépassée
CREATE OR REPLACE FUNCTION liberer_chambres() RETURNS trigger AS $$
BEGIN
  UPDATE chambre
  SET etat = 'libre'
  WHERE numero IN (
    SELECT lr.numero_chambre
    FROM ligne_reservation lr, reservation r
    WHERE (lr.id_reservation = r.id_res AND r.date_depart < CURRENT_DATE )or etat= 'Annulée'
  );
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER lib_chambre
AFTER INSERT or update ON reservation
FOR EACH ROW EXECUTE PROCEDURE liberer_chambres();

CREATE TRIGGER lib_chambre_l
AFTER INSERT ON ligne_reservation
FOR EACH ROW EXECUTE PROCEDURE liberer_chambres();

CREATE OR REPLACE FUNCTION prix() RETURNS trigger 
AS $$
DECLARE
  nouv_id_res INTEGER;montants integer ;
BEGIN

  SELECT id_reservation  INTO nouv_id_res FROM paiemant order by id desc limit 1 ;
  SELECT sum(montan) INTO montants FROM paiemant  where id_reservation=nouv_id_res ;
  UPDATE historique SET montan_paye = montants WHERE idReservation = nouv_id_res;
  RETURN new;
END;
$$ 
LANGUAGE plpgsql;
-- Trigger pour mettre à jour le montant payé dans l'historique après un paiement
CREATE TRIGGER tarif_historique
AFTER INSERT ON paiemant
FOR EACH ROW EXECUTE PROCEDURE prix();

-- Création de la table historique pour stocker les réservations passées
create table historique( 
  id serial primary key ,
  nom_client varchar(15),
  prenom varchar(15), 
  numero integer,
  date_h TIMESTAMP  DEFAULT now(),
  dates date DEFAULT CURRENT_DATE,
  idReservation integer ,
  nombre_chambre integer , 
  dateArriver date ,
  datedepart date,
  montant integer , 
  montan_paye integer DEFAULT 0 );
create or REPLACE FUNCTION historiques() RETURNs void
As $$
DECLARE
--- initialisation des variables pour stocker les données d'une réservation
nom_client varchar;prenom_client varchar; numero_telp integer;id_reservations integer;date_arrivers date;date_departs date;OLD_ID INTEGER;
BEGIN
  select idReservation into OLD_ID from historique where id=(select id from historique order by id limit 1);
  SELECT nom ,prenom ,numero_tel
  into nom_client,prenom_client,numero_telp
   from client
   WHERE id_cl=(SELECT id_client from reservation order by id_res desc limit 1);
   SELECT id_res into id_reservations from reservation order by id_res desc limit 1;
   SELECT  date_arriver,date_depart  into date_arrivers,date_departs  from reservation where id_res=id_reservations ;
  insert into historique (nom_client,prenom,numero,idReservation ,nombre_chambre,dateArriver,datedepart,montant,montan_paye)
  values(nom_client,prenom_client,numero_telp,
  id_reservations,(SELECT count(id) from ligne_reservation WHERE id_reservation=id_reservations),
  date_arrivers,date_departs ,(SELECT sum(tarif_appliqué) from ligne_reservation WHERE id_reservation=id_reservations),
  (SELECT sum(montan) from paiemant WHERE id_reservation = (select id_reservation from paiemant order by id limit 1 ) 
  and (select id_reservation from paiemant order by id limit 1 ) =OLD_ID-1));
END;
$$
LANGUAGE plpgsql;
---create trigger hist AFTER  insert on paiemant for EACH row EXECUTE PROCEDURE historiques();
-- Tests de données : plusieurs insertions pour simuler les cas
INSERT INTO reservation (date_reservation, date_arriver, date_depart, etat, id_client)
VALUES (now(), CURRENT_DATE, CURRENT_DATE, 'confirmée', 1);

INSERT INTO chambre (numero, etat, tarif_par_nuit, id_categorie)
VALUES (11, 'libre', 1200, 1);

INSERT INTO ligne_reservation (nombre_personne, numero_chambre)
VALUES (1, 'CH001');
insert into paiemant (montan,mode_paiement,id_reservation)values(1000,'e',1);
SELECT historiques();
INSERT INTO reservation (date_reservation, date_arriver, date_depart, etat, id_client)
VALUES (now(), CURRENT_DATE, CURRENT_DATE, 'confirmée', 1);

INSERT INTO chambre (numero, etat, tarif_par_nuit, id_categorie)
VALUES (13, 'libre', 1200, 1);


INSERT INTO ligne_reservation (nombre_personne, numero_chambre)
VALUES (1,'CH003');

SELECT historiques();
insert into paiemant (montan,mode_paiement,id_reservation)values(1000,'e','1');

