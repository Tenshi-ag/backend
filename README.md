# Customer API

Python 3.12 y SQLite. Ejecuta desde este directorio. Crea el entorno con `python -m venv .venv`. Actívalo con `.venv\Scripts\Activate.ps1` en PowerShell o `source .venv/bin/activate` en Bash. Puedes copiar .env.example a .env para personalizar la ruta SQLite o el origen permitido.

```sh
python -m pip install -r requirements.txt
alembic upgrade head
python -m pytest -q
uvicorn app.main:app --reload
```

Abre [Swagger](http://localhost:8000/docs) y usa Try it out. La base inicia vacía. En Bash sustituye 1 por el id devuelto.

```sh
url=http://localhost:8000
curl "$url/health"
curl -i "$url/customers" -H 'Content-Type: application/json' -d '{"name":"Juan Pérez","email":"juan@example.com"}'
curl "$url/customers"
curl "$url/customers/1"
curl -X PATCH "$url/customers/1/status" -H 'Content-Type: application/json' -d '{"status":"ACTIVE"}'
curl "$url/customers?status=ACTIVE"
```

POST devuelve 201 y PENDING. PATCH acepta ACTIVE, PENDING o BLOCKED sin restricciones de transición. Fechas UTC. Los errores devuelven detail con Customer not found (404), Email already exists (409) o Invalid request (422). Se recortan espacios y se convierte el correo completo a minúsculas. Se admite un subconjunto ASCII habitual con dominio y extensión, sin direcciones entrecomilladas ni dominios internacionales sin codificar.

Pydantic valida la entrada. El servicio gestiona transacciones y la restricción única en SQLite evita carreras. Una sesión por petición permite sustituir la base en pruebas. SQLite evita administrar otro servidor para esta carga pequeña. No hay autenticación ni paginación. Health comprueba que el proceso responde.

## Docker

```sh
docker build -t customer-api .
docker run --rm -p 8000:8000 -v customers:/data -e DATABASE_URL=sqlite:////data/customers.db customer-api
```

El contenedor aplica las migraciones al iniciar. Para cambios locales usa alembic revision --autogenerate -m descripcion y revisa el SQL antes de migrar. El downgrade inicial elimina la tabla.

## Datos de demostración opcionales

Después de `alembic upgrade head`, ejecuta `python -m app.seed` desde la raíz del proyecto con el entorno activo. En Docker usa `docker exec <contenedor> python -m app.seed` con el contenedor en marcha.

Se insertan hasta 12 clientes ficticios de los tres estados en la base SQLite configurada (SQLite 3.35 o posterior). Si un correo ya existe, se conserva el registro completo. Puedes repetir el comando sin duplicar datos. El arranque normal deja la carga a elección del usuario. Actualiza la lista en el dashboard después de ejecutarlo.

## Eliminar un cliente

`DELETE /customers/{customer_id}` elimina definitivamente el registro. Devuelve 204 sin cuerpo o 404 si el id no existe. Para probarlo, usa el id de un cliente temporal en Swagger o en Bash con `curl -i -X DELETE "$url/customers/$id"`. El seeder vuelve a insertar los ejemplos eliminados si se ejecuta otra vez.

SQLAlchemy accede al archivo local customers.db. Alembic usa la misma DATABASE_URL. Consulta la revisión con `alembic current`. Estas operaciones no requieren otro servidor.
