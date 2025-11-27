from app import create_app

app = create_app()

if __name__ == "__main__":
    # ⚠️ Ne pas activer debug=True en production !
    app.run(debug=True, host="0.0.0.0", port=5040)

