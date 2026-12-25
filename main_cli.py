from backend.server import NavalServer
from backend.client import NavalClient
from backend.config import set_username, get_username

def main():
    username=get_username()
    if username:
        print("Press:\n1. Host\n2. Connect\n3. Rename")
        choice=int(input("Enter the what you want to do: "))
        if choice==1:
            NavalServer(get_username()).start()
        elif choice==2:
            NavalClient(get_username()).run()
        elif choice==3:
            new_username=input("Enter your NEW username")
            set_username(new_username)
            main()
    else:
        print("Press:\n1. Host\n2. Connect")
        choice=int(input("Enter the what you want to do: "))
        if choice==1:
            username=input("Enter your username: ").strip()
            set_username(username)
            NavalServer(username).start()
        else:
            username=input("Enter your username: ").strip()
            set_username(username)
            NavalClient(username).run()
            
if __name__=="__main__":
    main()
    
