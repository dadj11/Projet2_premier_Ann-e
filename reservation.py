# Import des fonctions de ligne_reservation (notamment atribuer_chambre)
from ligne_reservation import atribuer_chambre
from ligne_reservation import *
# Connexion à la base de données
from conecte import*
# Importation des modules client
from client import *
# Pour afficher des tableaux formatés
from prettytable import PrettyTable
# Création du curseur
curs = conn.cursor()

# Import du module datetime pour valider les formats de date
from datetime import datetime

# Vérifie si une date est au bon format (AAAA-MM-JJ). Retourne True si invalide.
def verifier_date(date, format="%Y-%m-%d"):
    try:
        datetime.strptime(date, format)
        return False  # La date est valide
    except ValueError:
        return True   # La date est invalide

# Demande à l’utilisateur l’état de la réservation (Annulée ou Confirmée)
def etat_resvation():
    print('0: Annulée')
    print('1: confirmée')
    rep = input('votre reponse : ')
    while rep not in ('0', '1'):
        print('reponse incorect ')
        rep = input('votre reponse (0 / 1): ')
    if int(rep):
        return 'confirmée'
    return 'Annulée'

# Affiche les détails d'une réservation choisie par l'utilisateur (avec les lignes de réservation)
def detail_reservation():
    afficher_resvation()  # Affiche toutes les réservations
    id_reservation = input("entre l id de la reservation choisie : ") 
    while not id_reservation.isdigit():
        print("⚠️ Veuillez entrer un numero valide 🙂.")
        id_reservation = input("entre l id de la reservation choisie : ") 
    # Vérifie si l’ID existe bien
    curs.execute('select id_res from reservation ')
    res = curs.fetchall()
    while (int(id_reservation),) not in res:
        print('cette reservation n existe pas ')
        id_reservation = input("entre l id de la reservation choisie : ") 
        while not id_reservation.isdigit():
            print("⚠️ Veuillez entrer un numero valide 🙂.")
            id_reservation = input("entre l id de la reservation choisie : ")
    aficher_ln_r_id_res(int(id_reservation))  # Affiche les lignes de réservation associées

# Recherche les réservations associées à un client (identification par nom, prénom, numéro)
def reservation_client():
    id = 0
    nbr = rechercher_client()
    while nbr[0] == 0:
        print("ce client n'existe pas !")
        nbr = rechercher_client()

    if nbr[0] == 1:
        curs.execute("select id_cl from client where nom like %s", (nbr[1],))
        var = curs.fetchall()
        id = var[0][0]
        
    if nbr[0] > 1:
        nbrp = rechercher_client_pre(nbr[1])
        while nbrp == 0:
            print("ce client n'existe pas !")
            nbrp = rechercher_client_pre(nbr[1])

        if nbrp[0] == 1:
            curs.execute("select id_cl from client where nom like %s and prenom like %s", (nbr[1], nbrp[1]))
            var = curs.fetchall()
            id = var[0][0]

        if nbrp[0] > 1:
            numero = input("numero du client du client : ")
            while not numero.isdigit():
                print("⚠️ Veuillez entrer un numero valide 🙂.")
                numero = input('Numero :')

            curs.execute("select numero_tel from client where nom like %s and prenom like %s ", (nbr[1], nbrp[1]))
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

            curs.execute(
                "select id_cl from client where nom like %s and prenom like %s and numero_tel = %s",
                (nbr[1], nbrp[1], numero)
            )
            var = curs.fetchall()
            id = var[0][0]

    afficher_resvation_id_cl(id)  # Affiche les réservations du client

# Demande les infos de date pour une réservation (arrivée, départ, état)
def reservation():
    date_arriv = input('date_arrivée : ')
    curs.execute("select current_date")
    res = curs.fetchall()
    # Vérifie que la date d'arrivée n'est pas antérieure à la date actuelle
    while verifier_date(date_arriv) or datetime.strptime(date_arriv, "%Y-%m-%d") < datetime.strptime(str(res[0][0]) , "%Y-%m-%d"):
        print('date invalide (année-mois-jour)')
        date_arriv = input('date_arrivée : ')
    date_dep = input('date_depart : ')
    while verifier_date(date_dep) or datetime.strptime(date_dep, "%Y-%m-%d") < datetime.strptime(date_arriv, "%Y-%m-%d"):
        print('date invalide (année-mois-jour)')
        date_dep = input('date_depart : ')

    return date_arriv, date_dep

# Affiche toutes les réservations
def afficher_resvation():
    curs.execute('select id_res,nom , prenom,numero_tel ,date_reservation,date_arriver, date_depart,etat from reservation r,client c where r.id_client = c.id_cl order by id_res')
    res = curs.fetchall()
    tableau = PrettyTable()
    tableau.field_names = ['id','nom', 'prenom','numero_tel' ,'date_reservation',' date_arriver ', 'date_depart', 'etat']
    for tuple in res:
        tableau.add_row(tuple)
    print(tableau)

# Affiche les réservations liées à un client donné (via son id)
def afficher_resvation_id_cl(id):
    curs.execute('select id_res ,nom ,prenom, numero_tel,  date_reservation, date_arriver , date_depart ,etat from reservation, client where id_client = %s order by id_res', (id,))
    res = curs.fetchall()
    tableau = PrettyTable()
    tableau.field_names = ['id ','nom' ,'prenom', 'numero_tel',  'date_reservation', ' date_arriver ', 'date_depart', 'etat']
    for tuple in res:
        tableau.add_row(tuple)
    print(tableau)
    # Renvoie la liste des ID de réservation pour réutilisation
    curs.execute('select id_res from reservation where id_client = %s ', (id,))
    res = curs.fetchall()
    return res

# Modifier l'état d'une réservation (par exemple la passer en "Annulée")
def modifier_reservation():
    afficher_resvation()
    id = input("entrer l'identifiant de la reservation :")
    while not id.isdigit():
        print("⚠️ Veuillez entrer un nombre valide 🙂.")
        id = input("entrer l'identifiant de la reservation :")
    new_etat = etat_resvation()
    curs.execute('update reservation set etat=%s where id_res= %s', (new_etat, int(id)))
    conf()
# Fonction principale pour effectuer une réservation complète (client + date + chambres)
def reserver():
    curs.execute("select id from chambre where etat = 'libre'")
    chbr = curs.fetchall()
    if chbr == []:
        print("il n'y a plus de chambre disponible !!")
        return False
    q = client()  # Demande ou récupère un client (nouveau ou existant)
    if len(q) == 1:
        # Cas client existant
        print('----reservaton----- ')
        date_arriv, date_dep = reservation()
        curs.execute(
            "insert into  reservation ( date_arriver ,date_depart ,id_client)values (%s,%s,%s)",
            (date_arriv, date_dep,  q[0])
        )
        print('------- Atribution des chambres ------')
        atribuer_chambre()  # Appelle de la fonction pour attribuer des chambres
        

    else:
        # Cas nouveau client
        nom, prenom, numero, adresse, email = q
        print('----reservaton----- ')
        date_arriv, date_dep = reservation()
        # On crée la réservation
        curs.execute(
            "insert into  reservation ( date_arriver ,date_depart )values (%s,%s)",
            (date_arriv, date_dep)
        )
        # Puis on enregistre le nouveau client
        curs.execute(
            'insert into client (nom, prenom, numero_tel, adresse, email) values (%s, %s, %s, %s, %s)',
            (nom, prenom, numero, adresse, email)
        )
        print('------- Atribution des chambres ------')
        atribuer_chambre()  # Appelle de la fonction pour attribuer des chambres
     # Récupère le dernier ID de réservation
    curs.execute("select count(id_res) from reservation")
    id_res = curs.fetchall()[0][0]
        # Récupère la somme à payer pour la réservation
    curs.execute("select sum(tarif_appliqué) from ligne_reservation where id_reservation=%s", (id_res,))
    res = curs.fetchall()
    print('vous devez payer ', res[0][0], 'f')
    a=input("vouler vous confirmer  o/n ").lower()
    rep=False
    while a not in ("o","n"):
        print('⚠️ Votre reponce est incorecte  reponder par  o  ou  n ')  
        a=input("vouler vous confirmer l'ajout o/n ").lower()
    if a=="o":
     rep=True
     print ("reservation effectuer avec succes !! ")
     curs.execute("select historiques()") # Récupère l'historique des réservations
     conn.commit()# Confirmation de l'opération
    return rep
    # Effectuer une réservation complète avec attribution des chambres
            
def historique():
    curs.execute("select * from historique ")# Récupère toutes les entrées de l'historique
    # Exécute la requête pour récupérer l'historique des réservations
    hist=curs.fetchall()
    table=PrettyTable()
    table.field_names=[ 'nom_client',  'prenom ', 'numero','dateReservation','idReservation ' , ' nombre_chambre' , 'dateArriver' ,' datedepart',
  'montant' ,  'payè']
    # Définit les noms des colonnes du tableau
    # Parcourt chaque ligne de l'historique et ajoute une ligne au tableau
    for row in hist:
        table.add_row([row[1],row[2],row[3],row[4],row[6],row[7],row[8],row[9],row[10],row[11]])
    print('----Historique des réservations------')
    # Affiche le tableau formaté
    print(table)
def rapport_jr():
    curs.execute("select * from historique where dates = CURRENT_DATE")# Sélectionne les enregistrements du jour 
    # Exécute la requête pour récupérer les réservations du jour 
    hist=curs.fetchall()
    table=PrettyTable()
    table.field_names=[ 'nom_client',  'prenom ', 'numero','dateReservation','idReservation ' , ' nombre_chambre' , 'dateArriver' ,' datedepart',
  'montant' ,  'payé' ]
    for row in hist:
        table.add_row([row[1],row[2],row[3],row[4],row[6],row[7],row[8],row[9],row[10],row[11]])
    print('----Historique des réservations du jour------')
    # Affiche le tableau formaté
    print(table)
def historique_par_date_specifique():

    # Fonction pour afficher l'historique des réservations pour une date spécifique
    date = input("entrer la date (AAAA-MM-JJ) : ")
    # Demande à l'utilisateur de saisir une date au format AAAA-MM-JJ
    # Vérifie que la date est au bon format
    while verifier_date(date):
        # Si la date est invalide, affiche un message d'erreur et redemande
        print('⚠️ Date invalide, veuillez entrer au format AAAA-MM-JJ.')
        date = input("entrer la date (AAAA-MM-JJ) : ")
    curs.execute("select * from historique where dates = %s", (date,))  # Sélectionne les enregistrements de l'historique pour une date spécifique
    hist = curs.fetchall()
    table = PrettyTable()# Création d'un tableau pour afficher les résultats
    # Définit les noms des colonnes du tableau
    table.field_names = ['nom_client', 'prenom', 'numero', 'dateReservation', 'idReservation', 'nombre_chambre', 'dateArriver', 'datedepart', 'montant', 'payé']
    for row in hist:
        table.add_row([row[1], row[2], row[3], row[4], row[6], row[7], row[8], row[9], row[10], row[11]])
    # Parcourt chaque ligne de l'historique et ajoute une ligne au tableau
    print('----Historique des réservations du',date,'------')
    print(table)
   

def historique_re():
    print('voulez vous voir l\'historique des réservations ?')
    print('0: aujourd\'hui')
    print('1: autre date')
    print('2: voir l\'historique complet')
    rep = input('votre reponse : ')
    while rep not in ('0', '1', '2'):
        print('reponse incorect ')
        rep = input('votre reponse (0 / 1 / 2): ')
    if int(rep) == 0:
        # Si l'utilisateur choisit aujourd'hui, on affiche l'historique du jour
        rapport_jr()
    elif int(rep) == 1:
        # Si l'utilisateur choisit une autre date, on demande la date et affiche l'historique pour cette date
        historique_par_date_specifique()
    else:
        # Si l'utilisateur choisit de voir l'historique complet, on affiche tout l'historique
        historique()

   