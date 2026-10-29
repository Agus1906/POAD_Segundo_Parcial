from view.dashboard import app

def main():
    print("Iniciando servidor del Dashboard en http://127.0.0.1:8050 ...")
    app.run(debug=False)

if __name__ == "__main__":
    main()
