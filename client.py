# Importation de l'objet de connexion à la base de données depuis le module 'conecte'
from conecte import conn
# Importation de PrettyTable pour un affichage en tableau lisible dans le terminal
from prettytable import PrettyTable

# Création du curseur pour exécuter les requêtes SQL
curs = conn.cursor()

# Fonction pour enregistrer un client ou récupérer son ID s'il existe déjà
def client():
        print('-----RECHERCHE DU client :----- ')
        n=rechercher_client_nom()
        if n:
            print('-----Info du client :----- ')
                # Saisie du nom, avec vérification que ce champ n'est pas vide
            nom = input(' Nom  :')
            while len(nom) == 0:
                nom = input(' Nom  :')

            # Saisie du prénom, avec vérification que ce champ n'est pas vide
            prenom = input(' Prenom : ')
            while len(prenom) == 0:
                prenom = input(' Prenom : ')

            # Saisie du numéro de téléphone, non vide et numérique uniquement
            numero = input(' Numero :')
            while len(numero) == 0:
                numero = input(' Numero :')
            while not numero.isdigit():
                print("⚠️ Veuillez entrer un numero valide 🙂.")
                numero = input('Numero :')

            # Saisie de l'adresse e-mail et postale (pas de vérification ici, à ajouter si nécessaire)
            email = input(' email : ')
            adresse = input(' Adresse :')

            # # Vérifie si un client avec même nom, prénom et numéro existe déjà
            # curs.execute(
            #     'select count(id_cl) from client where nom = %s and prenom = %s and numero_tel= %s',
            #     (nom, prenom, numero)
            # )
            # nb = curs.fetchall()

            # # Si le client existe déjà, on retourne son identifiant existant
            # if nb[0][0] > 0:
            #     curs.execute(
            #         'select id_cl from client where nom = %s and prenom = %s and numero_tel= %s',
            #         (nom, prenom, numero)
            #     )
            #     id = curs.fetchall()
            #     return (id[0][0],)  # Retourne l'ID du client déjà enregistré (tuple à 1 élément)
            # Si c'est un nouveau client, retourne les informations saisies
            return (nom, prenom, int(numero), adresse, email)
        id_cl= input("entrer l'identifiant du client : ")
        # Vérifie que l'ID est un nombre
        while not id_cl.isdigit():
            print("⚠️ Veuillez entrer un identifiant valide 🙂.")
            id_cl = input("entrer l'identifiant du client : ")
        # Exécute une requête pour vérifier si l'ID existe dans la base de données
        curs.execute("select id_cl from client where id_cl = %s", (int(id_cl),))
        res = curs.fetchall()
        # Si l'ID n'existe pas, demande à l'utilisateur de saisir un ID
        while len(res) == 0:
            print("⚠️ Cet identifiant n'existe pas dans la base de données.")
            id_cl = input("entrer l'identifiant du client : ")
            # Vérifie à nouveau que l'ID est un nombre
            while not id_cl.isdigit():
                print("⚠️ Veuillez entrer un identifiant valide 🙂.")
                id_cl = input("entrer l'identifiant du client : ")
            # Exécute la requête pour vérifier l'existence de l'ID
            curs.execute("select id_cl from client where id_cl = %s", (int(id_cl),))
            res = curs.fetchall()
        # Retourne l'ID du client sous forme de tuple
        return (int(id_cl),)

# Fonction pour rechercher un ou plusieurs clients à partir du nom (partiel possible)
def rechercher_client_nom():
    nom = input("nom du client : ")
    while len(nom) == 0:
        nom = input(' Nom  :')

    nom = nom + '%'  # Permet de rechercher tous les clients dont le nom commence par la chaîne saisie

    curs.execute("select * from client where nom like %s", (nom,))
    slt = curs.fetchall()  # Récupère les résultats de la requête
    if len(slt) == 0:
        print("⚠️ Aucun client trouvé avec ce nom.")
        return True
   # Affichage des résultats dans un tableau
    tableau = PrettyTable()
    tableau.field_names = ['id ', 'Nom', 'prenom ', 'numero', 'Adresse', 'email']
    for tuple in slt:
        tableau.add_row([tuple[0], tuple[1], tuple[2], tuple[3], tuple[4], tuple[5]])
    print(len(slt), "client(s) trouvé(s) avec ce nom.")
    print(tableau)
    a=input("le client existe deja ?  o/n ").lower()
    while a not in ("o","n"):
        print('⚠️ Votre reponce est incorecte  reponder par  o  ou  n ')  
        a=input("le client existe deja ? o/n ").lower()
    if a=="o":
       return False
    elif len(slt) == 0:
        print("⚠️ Aucun client trouvé avec ce nom.")
        return True
    return True
def rechercher_client():
    nom = input("nom du client : ")
    nom = nom + '%'  # Permet de rechercher tous les clients dont le nom commence par la chaîne saisie

    curs.execute("select * from client where nom like %s", (nom,))
    slt = curs.fetchall()  # Récupère les résultats de la requête

    # Affichage des résultats dans un tableau
    # tableau = PrettyTable()
    # tableau.field_names = ['id ', 'Nom', 'prenom ', 'numero', 'Adresse', 'email']
    # for tuple in slt:
    #     tableau.add_row([tuple[0], tuple[1], tuple[2], tuple[3], tuple[4], tuple[5]])
    
    # print(tableau)
    return (len(slt), nom)  # Retourne le nombre de clients trouvés et le nom utilisé pour la recherche

# Fonction pour rechercher un ou plusieurs clients à partir du nom **et** du prénom
def rechercher_client_pre(nom):
    prenom = input("prenom du client : ")
    prenom = prenom + '%'  # Recherche sur les prénoms commençant par la chaîne saisie

    curs.execute(
        "select * from client where nom like %s and prenom like %s",
        (nom, prenom)
    )
    slt = curs.fetchall()  # Récupère les résultats de la requête

    # Affichage dans un tableau structuré
    # tableau = PrettyTable()
    # tableau.field_names = ['id ', 'Nom', 'prenom ', 'numero', 'Adresse', 'email']
    # for tuple in slt:
    #     tableau.add_row([tuple[0], tuple[1], tuple[2], tuple[3], tuple[4], tuple[5]])
    
    # print(tableau)
    return (len(slt), prenom)  # Retourne le nombre de clients trouvés et le prénom utilisé
