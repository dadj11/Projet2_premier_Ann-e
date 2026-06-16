# Importation de la connexion à la base de données
from conecte import *
# Importation des modules client et reservation
from client import *
from reservation import *
# Création du curseur pour exécuter les requêtes SQL
curs = conn.cursor()

# Fonction pour demander à l'utilisateur le mode de paiement
def mod_paimt():
    print('1: Especes')
    print('2: carte')
    print('3: mobile')
    print('Quel est le mode de paiment ')
    rep = input('reponse : ')
    # Vérifie que la réponse est bien l'une des options proposées
    while rep not in ('1', '2', '3'):
        print('reponse incorecte (1,2 ou 3)')
        rep = input('reponse : ')
    return int(rep)

# Fonction pour convertir la réponse numérique en texte (nom du mode de paiement)
def acti_mode_paiement():
    a = mod_paimt()
    if a == 1:
        mode = 'especes'
    elif a == 2:
        mode = 'carte'
    else:
        mode = 'mobile'
    return mode

# Fonction pour proposer un paiement immédiat (ex: à la fin de la réservation)
def paiement_directe():
    a = input("vouler vous payer directement o/n ").lower()
    while a not in ("o", "n"):
        print('⚠️ Votre reponce est incorecte  reponder par  o  ou  n ')  
        a = input("vouler vous payer directement o/n ").lower()
    
    if a == "o":
        # Récupère le dernier ID de réservation
        curs.execute("select count(id_res) from reservation")
        id_res = curs.fetchall()[0][0]
        # Demande du mode de paiement
        mode = acti_mode_paiement()

        # Récupère la somme à payer pour la réservation
        curs.execute("select sum(tarif_appliqué) from ligne_reservation where id_reservation=%s", (id_res,))
        res = curs.fetchall()
        print('vous devez payer ', res[0][0], 'f')

        # Saisie et validation du montant payé
        somme = input("montan :")
        while not somme.isdigit():
            print("⚠️ Veuillez entrer une somme valide 🙂.")
            somme = input("montan :")

        # Insertion dans la table de paiement
        curs.execute(
            "insert into paiemant (montan ,mode_paiement ,id_reservation) values (%s,%s,%s)",
            (int(somme), mode, id_res)
        )
        conf()  # Validation/confirmation de l'opération (doit être définie ailleurs)

# Fonction pour enregistrer un paiement à partir de la recherche d’un client
def enregistrer_paiement():
    id_res = 0
    id = 0

    # Recherche initiale du client par nom
    nbr = rechercher_client()
    while nbr[0] == 0:
        print("ce client n'existe pas !")
        nbr = rechercher_client()

    # Si un seul client est trouvé
    if nbr[0] == 1:
        curs.execute("select id_cl from client where nom like %s", (nbr[1],))
        var = curs.fetchall()
        id = var[0][0]

    # Si plusieurs clients ont le même nom
    if nbr[0] > 1:
        nbrp = rechercher_client_pre(nbr[1])  # Recherche avec prénom
        while nbrp[0] == 0:
            print("ce client n'existe pas !")
            nbrp = rechercher_client_pre(nbr[1])
        
        if nbrp[0] == 1:
            curs.execute(
                "select id_cl from client where nom like %s and prenom like %s",
                (nbr[1], nbrp[1])
            )
            var = curs.fetchall()
            id = var[0][0]

        # Si plusieurs clients ont le même nom et prénom
        if nbrp[0] > 1:
            numero = input("numero du client : ")
            while not numero.isdigit():
                print("⚠️ Veuillez entrer un numero valide 🙂.")
                numero = input('Numero :')

            # Vérifie que le numéro existe parmi les doublons
            curs.execute("select numero_tel from client where nom like %s and prenom like %s", (nbr[1], nbrp[1]))
            num = curs.fetchall()
            tr = True
            for i in range(len(num)):
                if num[i][0] == int(numero):
                    tr = False

            while tr:
                print("⚠️ Veuillez entrer un numero valide 🙂.")
                numero = input('Numero :')
                for i in range(len(num)):
                    if num[i][0] == int(numero):
                        tr = False

            # Récupère l’ID du client finalement identifié
            curs.execute(
                "select id_cl from client where nom like %s and prenom like %s and numero_tel = %s",
                (nbr[1], nbrp[1], numero)
            )
            var = curs.fetchall()
            id = var[0][0]

    # Affiche les réservations liées au client
    rep = afficher_resvation_id_cl(id)

    # Demande de sélection d’un ID de réservation
    id_res = input("id de la reservation : ")
    while not id_res.isdigit():
        print("⚠️ Veuillez entrer un id valide 🙂.")
        id_res = input("id de la reservation : ")

    while (int(id_res),) not in rep:
        print("cette reservation n'existe pas ")
        id_res = input("id de la reservation : ")
  # Récupération du tarif total
    curs.execute("select sum(tarif_appliqué) from ligne_reservation where id_reservation=%s", (id_res,))
    res = curs.fetchall()[0][0]
    curs.execute("select sum(montan) from paiemant where id_reservation=%s", (id_res,))
    montant_paye = curs.fetchall()[0][0]
    if montant_paye is None:
        montant_paye = 0
    montant=res- montant_paye
    if montant_paye == res:
        print("⚠️ Cette réservation a déjà été payée.")
        return
    # Affiche le montant à payer
    print('----Montant à payer pour la réservation',id_res,'----')
    print('vous devez payer ',montant, 'f')
    # Choix du mode de paiement
    mode = acti_mode_paiement()

  

    # Saisie du montant
    somme = input("montan :")
    while not somme.isdigit():
        print("⚠️ Veuillez entrer une somme valide 🙂.")
        somme = input("montan :")
    # Vérifie que le montant saisi est correct
    while int(somme) > montant:
        print("⚠️ Le montant saisi est supérieur au montant dû.")
        somme = input("montan :")
    return int(somme), mode, int(id_res)

# Fonction pour valider et insérer définitivement le paiement
def enregistrement_p():
    somme, mod, id_res = enregistrer_paiement()
    curs.execute(
        "insert into paiemant (montan, mode_paiement, id_reservation) values (%s, %s, %s)",
        (somme, mod, id_res)
    )
    conf()  # Appel à la fonction de confirmation
