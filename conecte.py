import psycopg2
#con=psycopg2.connect("host= localhost user=dadja dbname=hotel  password=godwin10")
#curs=con.cursor()
def conect():
   con=psycopg2.connect("host= localhost user=godwin dbname=hotelss  password=g@dwin_")
   return con
conn=conect()

def conf():
    a=input("vouler vous confirmer  o/n ").lower()
    while a not in ("o","n"):
        print('⚠️ Votre reponce est incorecte  reponder par  o  ou  n ')  
        a=input("vouler vous confirmer l'ajout o/n ").lower()
    if a=="o":
      print ("opperation confirmer")
      conn.commit()
      
      