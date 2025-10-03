# Flask Notes

App sencilla en Flask + SQLite para crear, listar, editar y borrar notas.

## Requisitos
- Python 3.10+
- (Opcional) entorno virtual

## Instalación
```bash
python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecutar
```bash
export FLASK_APP=app.py         # En Windows PowerShell: $env:FLASK_APP="app.py"
export FLASK_ENV=development    # recarga en caliente
flask run
# o: python app.py
```

La app usa SQLite por defecto (`notes.db`). Puedes cambiarlo con `DATABASE_URL`.

## Estructura
```
flask_notes/
  app.py
  requirements.txt
  templates/
    base.html
    index.html
    create.html
    edit.html
  static/
    main.css
```

## Variables de entorno opcionales
- `SECRET_KEY`: clave para sesiones y flashes.
- `DATABASE_URL`: URL de la base de datos (por ej. `sqlite:///notes.db` o `postgresql://user:pass@host/db`).

## Licencia
MIT
