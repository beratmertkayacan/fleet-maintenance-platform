from fastapi import FastAPI

app = FastAPI(title="Fleet Maintenance Platform")


@app.get("/health")
def health():
    # Uygulama ayakta mı diye bakılan adres.
    # Veritabanına bilerek dokunmaz, yoksa veritabanı yavaşken uygulama da çökmüş görünür.
    return {"status": "ok"}
