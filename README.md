# Villa 19 · QuantumVault AI

Lokale FastAPI für einen gemeinsamen Tresor. Python ab 3.11 in einer virtuellen Umgebung verwenden.

```sh
python3 -m pip install -r requirements.txt
make test
export QUANTUM_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
umask 077
python3 -m uvicorn src.main:app --host 127.0.0.1
```

Die interaktive API unter http://127.0.0.1:8000/docs zeigt die Eingabefelder.
GET / bestätigt nur den Prozessstart. Alle Fachrouten erwarten X-Quantum-Key.
Für dauerhaften Betrieb den Schlüssel aus einem Secret-Speicher setzen.

* POST /api/v1/storage speichert ciphertext und optionale metadata unverändert in QUANTUM_DB (Standard vault.sqlite3). Die zurückgegebene id für GET /api/v1/storage/{id} aufbewahren.
* Vor dem Senden selbst verschlüsseln. Metadaten liegen im Klartext vor. Jeder mit dem gemeinsamen Schlüssel kann jede bekannte ID lesen. Es gibt keine Prüfung der Verschlüsselung oder eines Zero-Knowledge-Beweises. Daher ist zk_verified immer false.
* POST /api/v1/audit prüft prompt anhand einzelner deutscher und englischer Muster. LOW garantiert keine sichere Eingabe.

Vor öffentlichem Betrieb fehlen unter anderem Mandantentrennung, TLS am Gateway, Anfragelimits vor dem Parsen und ein Löschkonzept. Abrechnung und Quantenverfahren sind nicht implementiert.
Die alten Kopien unter opt/ gehören nicht zum Build. Maßgeblich sind src/main.py und die Prüfungen im Projektstamm.
