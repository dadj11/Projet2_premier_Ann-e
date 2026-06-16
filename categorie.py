# Importation de la connexion à la base de données depuis le module conecte
from conecte import *
# Importation de PrettyTable pour l'affichage des tableaux en mode texte
from prettytable import PrettyTable

# Création d'un curseur pour exécuter les requêtes SQL
curs=conn.cursor()

# Fonction pour demander les informations d'une catégorie à l'utilisateur
def categorie():
    nom=input('Nom : ')  # Demande du nom
    description=input('description : ')  # Demande de la description
    tarif=input('tarif : ')  # Demande du tarif
    # Boucle de validation pour s'assurer que le tarif est un nombre
    while  not tarif.isdigit():
            print("⚠️ Veuillez entrer un nombre valide 🙂.")
            tarif=input('tarif : ')
    # Retourne les données saisies sous forme de tuple
    return nom ,description,tarif

# Fonction pour insérer une nouvelle catégorie dans la base de données
def enregistrer_categorie():
    curs.execute('insert into categorie (nom,descriptions ,tarif_cat) values(%s,%s,%s)',(categorie()))

# Fonction pour afficher toutes les catégories enregistrées
def afficher_categorie():
    curs.execute('select * from categorie ')  # Exécution de la requête
    tabeau=PrettyTable()  # Création de la table pour affichage
    ch=curs.fetchall()  # Récupération des résultats
    tabeau.field_names=['id','nom','description','tarif']  # Définition des en-têtes
    # Boucle pour ajouter chaque ligne dans la table
    for tuple in ch :
        tabeau.add_row([tuple[0],tuple[1],tuple[2],tuple[3]])
    print(tabeau)  # Affichage de la table

# Fonction pour demander à l'utilisateur si la catégorie existe déjà
def demande_presonce():
     print("la categorie existe deja ??")
     print("1 : oui")
     print("2 : non")
     rep=input("votre reponse : ")  # Réponse utilisateur
     # Validation de la réponse
     while rep not in ('1','2'):
        print('reponse incorect ')
        rep=input('votre reponse (1 / 2): ')
     if int(rep)==1:
          return 1  # Retourne 1 si oui
     return 0  # Sinon retourne 0

# Fonction pour demander et valider un identifiant de catégorie existante
def id_categorie(nbr):
        id =input("entrer l'identifient de la categorie choisie :")  # Demande d'ID
        # Vérifie que l'entrée est bien un nombre
        while  not id.isdigit():
            print("⚠️ Veuillez entrer un nombre valide 🙂.")
            id =input("entrer l'identifient de la categorie choisie :")
        t=False  # Booléen pour contrôle de validité
        # Vérifie si l'ID existe dans la liste des catégories
        if (int(id),)not in nbr:
                print ("Cette categorie n'existe pas ")
                print ("reesayer ....")
                id =input("entrer l'identifient de la categorie choisie :")
                t=False
        # Deuxième vérification si l'ID n'existe toujours pas
        if( int(id),) not in nbr :
             t=True
        return (id ,t)  # Retourne l'ID et un booléen d'erreur

# Fonction principale pour le choix ou la création d'une catégorie
def chois_categorie():
     afficher_categorie()  # Affiche les catégories existantes
     curs.execute('select id from categorie')  # Récupère les IDs des catégories
     nbr=curs.fetchall()  # Résultat sous forme de liste de tuples [(1,), (2,), ...]
     i=demande_presonce()  # Demande si la catégorie existe
     if i :
        id=id_categorie(nbr)  # Demande l'ID si elle existe
        while id[1] :  # Tant que l'ID est invalide, redemande
            id=id_categorie(nbr)
        return int(id[0])  # Retourne l'ID valide
     else:
          enregistrer_categorie()  # Enregistre une nouvelle catégorie
          cf=False  # Variable de confirmation
          id_cat=0  # Initialisation de l'ID retourné
          a=input("vouler vous confirmer  o/n ").lower()  # Demande confirmation
          # Validation de la réponse
          while a not in ("o","n"):
                print('⚠️ Votre reponce est incorecte  reponder par  o  ou  n ')  
                a=input("vouler vous confirmer l'ajout o/n ").lower()
          if a=="o":
            print ("opperation confirmer")
            cf=True  # Confirmation de l'opération
            conn.commit()  # Validation de l'insertion dans la base
            afficher_categorie()  # Affichage après ajout
          if cf:
            curs.execute("select count(id) from categorie")  # Compte total des catégories
            id=curs.fetchall()  # Récupère le dernier ID
            id_cat=id[0][0]  # Extraction du nombre
            return id_cat  # Retourne l'ID de la nouvelle catégorie
          return False