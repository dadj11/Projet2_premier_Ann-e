# Importation de la connexion à la base de données
from conecte import *
# Importation de la fonction chois_categorie depuis le module categorie
from categorie import chois_categorie
# Importation de PrettyTable pour l'affichage en tableau
from prettytable import PrettyTable

# Création d’un curseur pour exécuter les requêtes SQL
curs=conn.cursor()

# Fonction pour demander à l'utilisateur l'état de la chambre
def etat_chambre():
        print('1: libre')
        print('2: occupée')
        print('3: En maintenence')
        print('Quel est l etat de la chambre')
        rep=input('reponse : ')
        # Vérifie que la réponse est bien 1, 2 ou 3
        while rep not in ('1','2','3'):
            print('reponse incorecte (1,2 ou 3)')
            rep=input('reponse : ')
        return int(rep)  # Retourne la réponse sous forme d'entier

# Fonction pour traduire l’état numérique en texte (libre, occupée, maintenance)
def atri_etat_chambre():
    etat=etat_chambre()
    if etat==1:
        etatnw='libre'
    elif etat==2:
        etatnw='occupée'
    else:
        etatnw='en maintenence' 
    return etatnw         

# Fonction pour saisir les informations d'une chambre
def chambres():
   # etat=atri_etat_chambre()  # Appelle la fonction pour déterminer l'état
    id_categorie=chois_categorie()  # Appelle la fonction pour choisir une catégorie
    while id_categorie == False:
       return
    return id_categorie  # Retourne les infos sous forme de tuple

# Fonction pour enregistrer une nouvelle chambre dans la base
def enregistre_chambre():
    curs.execute("insert into chambre (id_categorie)values(%s)",(chambres(),))
    conf()  # Appel à une fonction de confirmation (supposée définie ailleurs)

# Fonction pour afficher uniquement les chambres disponibles
def chambre_dispo():
    curs.execute("select numero,etat ,tarif_par_nuit,nom,descriptions  from chambre ch,categorie cat where ch.id_categorie=cat.id and etat = 'libre' order by numero")
    reslt=curs.fetchall()
    tableau=PrettyTable()
    tableau.field_names=['numero','etat','tarif-par-nuit','categorie','description']
    for tuple in reslt:
        tableau.add_row(tuple)
    print('----liste des chambres------')
    print(tableau)

# Fonction pour compter le nombre total de chambres
def nombre_chbr():
    curs.execute("select count(id) from chambre ")
    res=curs.fetchall()
    return res  # Retourne un tuple contenant le nombre total de chambres

# Menu pour ajouter ou supprimer une chambre
def aj_ou_sup_chbr():
    print("1:ajouter")
    print("2:suprimer")
    print("3:sortir")
    reponse=input("reponce : ")
    # Vérifie que la réponse est bien l'une des options proposées
    while reponse not in ('1','2','3'):
        print("reponse incorecte entrer(1,2 ou 3)")
        reponse=input("reponce : ")
    if int(reponse)!=3:  # Si on ne veut pas quitter
        if int(reponse)==1:
            enregistre_chambre()  # Ajout de chambre
        elif int(reponse)==2:
            aficher_chambre()  # Affiche toutes les chambres
            id=input ("id de la chambre : ")
            # Vérifie que l'id est numérique
            while not id.isdigit():
                print("⚠️ Veuillez entrer un id valide 🙂.")
                id=input ("id de la chambre : ")
            # Vérifie que l'id existe
            while int(id) > nombre_chbr()[0][0]:
                print('cette chambre n existe pas ')
                id=input ("id de la chambre : ")
            curs.execute("update  chambre set etat='suprimée' where id = %s",(id))  # Suppression
            conf()  # Appel à la fonction de confirmation

# Fonction pour afficher toutes les chambres enregistrées
def aficher_chambre() :
     curs.execute("select * from chambre")  
     ch=curs.fetchall()
     table=PrettyTable()
     table.field_names=['id','numero','etat','prix-par-nuit']
     # Parcourt chaque tuple de la liste ch et ajoute une ligne au tableau
     for tuple in ch:
        table.add_row([tuple[0],tuple[1],tuple[2],tuple[3]])
     print(table)
