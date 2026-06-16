# Importation de la connexion à la base de données
from conecte import *
# Importation des fonctions de paiement
from paiement import*
# Importation des fonctions liées aux réservations
from reservation import *
# Importation de la gestion d’ajout/suppression de chambres
from chambre import aj_ou_sup_chbr

# Création d’un curseur pour les requêtes SQL
curs = conn.cursor()

# Fonction qui affiche le menu principal et récupère un choix valide de l'utilisateur
def interface():
    print("  _______MENU______")
    print("0 : quitter le système ")
    print("1 : réserver une chambre")
    print("2 : enregistrer un paiement")
    print("3 : modifier une réservation")
    print("4 : voir le calendrier de réservation")
    print("5 : voir les détails d’une réservation")
    print("6 : voir les réservations d’un client")
    print("7 : ajouter ou supprimer une chambre")
    print("8 : l\'historique des reservations ")
    
    rep = input('votre réponse : ')
    # Vérifie que la réponse est bien dans la liste autorisée
    while rep not in ('0', '1', '2', '3', '4', '5', '6', '7', '8'):
        print('réponse incorrecte entrer (0 ,1,2 à 8)')
        rep = input('votre réponse : ')
    return int(rep)

# Fonction principale qui lance l’interface et active les fonctionnalités selon le choix de l’utilisateur
def activation():
    print("""
          
  ___ ___         __         .__   
 /   |   \  _____/  |_  ____ |  |  
/    ~    \/  _ \   __\/ __ \|  |  
\    Y    (  <_> )  | \  ___/|  |__
 \___|_  / \____/|__|  \___  >____/
       \/                  
       
       """)
    print("    ")
    a = interface()  # Récupère le choix initial

    # Tant que l'utilisateur ne choisit pas de quitter (0), on répète le menu
    while a != 0:
        if a == 1:
            rep=reserver()  # Effectuer une réservation complète
            if rep:
                paiement_directe() # Proposer un paiement immédiat après la réservation
        elif a == 2:
            enregistrement_p()      # Enregistrer un paiement à postériori
        elif a == 3:
            modifier_reservation()  # Modifier l’état d’une réservation
        elif a == 4:
            afficher_resvation()    # Voir toutes les réservations
        elif a == 5:
            detail_reservation()    # Voir les détails (chambres, ligne) d’une réservation
        elif a == 6:
            reservation_client()    # Voir toutes les réservations d’un client
        elif a == 7:
            aj_ou_sup_chbr()        # Ajouter ou supprimer une chambre
        elif a==8:
            historique_re()
        # Re-demande à l'utilisateur une nouvelle action
        a = interface()
    
    # À la fin, on ferme la connexion à la base
    conn.close()

# Lancement automatique du programme
activation()
