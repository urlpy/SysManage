from utils.ventana_login import LoginWindow

if __name__ == "__main__":
    login = LoginWindow(on_login=lambda u, p: print(u, p))
    login.mainloop()