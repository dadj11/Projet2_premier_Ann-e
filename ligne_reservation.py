# Importation de la fonction chambre_dispo pour afficher les chambres disponibles
from chambre import chambre_dispo
# Importation de PrettyTable pour afficher des tableaux lisibles dans le terminal
from prettytable import PrettyTable
# Connexion à la base de données
from conecte import *

# Création du curseur pour l’exécution des requêtes SQL
curs = conn.cursor()

# Fonction pour demander à l'utilisateur le nombre de personnes dans une chambre
def nb_pers():
    nb_perso = input('nombre de personne dans la chambre : ')
    # Vérifie que la valeur entrée est bien un nombre
    while not nb_perso.isdigit():
        print("⚠️ Veuillez entrer un nombre valide 🙂.")
        nb_perso = input('nombre de personne dans la chambre : ')
    return nb_perso  # Retourne la valeur sous forme de chaîne (peut être convertie plus tard)

# Fonction pour demander à l'utilisateur combien de chambres il veut attribuer

def nbr_chambre():
    nb_chbr=input('nombre de chambre:')
    while  not nb_chbr.isdigit():
            print("⚠️ Veuillez entrer un nombre valide 🙂.")
            nb_chbr=input('nombre de chambre:')
    curs.execute("select count(id) from chambre where etat = 'libre'")
    chbr=curs.fetchall()
    while int(nb_chbr)>chbr[0][0]:
         print('chambre insuffisente il n y a que ',chbr[0][0],'chambre')
         nb_chbr=input('nombre de chambre:')
    return nb_chbr  # Retourne le nombre de chambres (en texte)

# Fonction pour afficher toutes les lignes de réservation (toutes les chambres réservées)
# def aficher_ln_r():
#     curs.execute("select * from ligne_reservation")  # Récupère toutes les lignes de réservation
#     res = curs.fetchall()
#     tableau = PrettyTable()
#     tableau.field_names = ['id', 'nombre_de personne', 'tarif_applique', 'id_chambre', 'id_reservation']
#     # Affiche chaque enregistrement dans une ligne du tableau
#     for tuple in res:
#         tableau.add_rows([tuple[0], tuple[1], tuple[2], tuple[3], tuple[4]])
#     print(tableau)

# Fonction pour afficher les lignes de réservation liées à un ID de réservation spécifique
def aficher_ln_r_id_res(id):
    curs.execute("select * from ligne_reservation where id_reservation = %s", (id,))
    # Exécute la requête pour récupérer les lignes de réservation associées à l'ID de la réservation
    res = curs.fetchall()
    # Création d'un tableau pour afficher les résultats
    tableau = PrettyTable()
    tableau.field_names = [ 'nombre_de personne', 'tarif_applique', 'Numero_chambre']
    for tuple in res:
        tableau.add_row([ tuple[1], tuple[2], tuple[3]])
    print(tableau)

# Fonction pour attribuer des chambres à une réservation (en demandant à l'utilisateur)
def atribuer_chambre():   
    a=True
    nbr_chbr=1
    while a:
        print('chambre',nbr_chbr)
        chambre_dispo()  # Affiche les chambres disponibles
          # Récupère les numeros des chambres disponibles
        curs.execute("select numero from chambre where etat = 'libre'")
        chbr = curs.fetchall()
        if chbr ==[]:
            print("il n'y a plus de chambre disponible !!")
            return("")
        num = input('entre le numero de la chambre : ')
        # Vérifie que le numero fait bien partie des chambres disponibles
        # print(chbr)
        while (num,) not in chbr:
            print("Cette chambre n'existe pas ")
            print("Reesayer ....")
            num = input('entre le numero de la chambre : ')         
        # Demande le nombre de personnes pour cette chambre
        nb_prs = nb_pers()
        # Insertion dans la table ligne_reservation 
        curs.execute(
            'insert into ligne_reservation (nombre_personne, numero_chambre) values (%s, %s)',
            (nb_prs,num ) )
        print ('chambre attribuer avec succes !!')
        # Demande à l'utilisateur s'il veut ajouter une autre chambre
        b=input("vouler vous ajouter une chambre  o/n ").lower()
        while b not in ("o","n"):
            print('⚠️ Votre reponce est incorecte  reponder par  o  ou  n ')  
            b=input("vouler vous confirmer l'ajout o/n ").lower()
        if b=="n":
            nbr_chbr+=1
            a=False
    
      
        # confirmation de l'insertion 