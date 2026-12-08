# Accuknox Django Trainee Assignment

This repository contains a Django project for the three Django Signals questions
and a separate Python package for the `Rectangle` iterable.

## 1. Setup

Use Python 3.10+.

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
python manage.py makemigrations signals_demo
python manage.py migrate
```

## 2. Run the signal demonstrations

Run all three:

```bash
python manage.py verify_signals
```

Run one question at a time:

```bash
python manage.py verify_signals --case sync
python manage.py verify_signals --case thread
python manage.py verify_signals --case transaction
```

### Question 1 — synchronous by default

`ProbeRecord.objects.create()` emits `post_save`. The registered receiver sleeps
for 1.25 seconds. The command measures the duration of `objects.create()`.

Because the receiver is a normal synchronous receiver, the call does not return
until the receiver has completed. The measured duration therefore includes the
receiver's delay.

### Question 2 — same thread by default

The command captures `threading.current_thread().ident` immediately before
saving the model. The receiver independently captures its own thread identity
and stores it in `SignalAudit`. Matching IDs demonstrate that this synchronous
receiver ran in the caller's thread.

This demonstration deliberately uses a normal synchronous receiver. Django
also supports asynchronous receivers in modern versions, so do not generalize
the same-thread conclusion to custom async execution or work explicitly
delegated to another thread.

### Question 3 — transaction behavior

The command wraps the model save in `transaction.atomic()`. The `post_save`
receiver creates a `SignalAudit` row using the same database alias (`using`)
as the model save. The command confirms the audit exists inside the atomic
block, then raises an intentional exception.

After rollback, both the original `ProbeRecord` and receiver-created
`SignalAudit` are absent. This demonstrates that database work performed by
the receiver participates in the active transaction when it uses the same
database connection/alias.

Important qualification: Django's default autocommit mode means that an
operation performed outside an explicit `atomic()` block is not automatically
part of one large transaction covering arbitrary caller code. Transaction
behavior also depends on database aliases and transaction boundaries.

## 3. Run automated tests

```bash
python manage.py test signals_demo
```

The tests check that the receiver's database side-effect exists after save,
that the receiver thread ID matches the calling thread, and that the receiver's
database write rolls back with an enclosing `atomic()` block.

## 4. Run the Rectangle example

From the project root:

```bash
python -m rectangle_demo.demo
```

Expected output:

```text
Rectangle(length=10, width=5)
{'length': 10}
{'width': 5}
Second pass: [{'length': 10}, {'width': 5}]
```

`Rectangle.__iter__()` returns a generator. Each iteration yields exactly two
dictionaries in the required order. It is re-iterable because each call to
`iter(rectangle)` creates a new generator.

The constructor validates integer dimensions and rejects booleans, non-integers,
zero, and negative values.

## 5. Optional HTTP entry point

After migrations, start the server:

```bash
python manage.py runserver
```

The demo can also be triggered with POST requests:

```bash
curl -X POST http://127.0.0.1:8000/signals/run/sync/
curl -X POST http://127.0.0.1:8000/signals/run/thread/
curl -X POST http://127.0.0.1:8000/signals/run/transaction/
curl -X POST http://127.0.0.1:8000/signals/run/all/
```

The detailed evidence is printed in the server console. These endpoints are
intended only as a local demonstration interface, not as production endpoints.

## Project layout

```text

accuknox_assignment/
├── manage.py
├── requirements.txt
├── accuknox_assignment/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── signals_demo/
│   ├── apps.py
│   ├── models.py
│   ├── signals.py
│   ├── views.py
│   ├── urls.py
│   ├── tests.py
│   └── management/commands/verify_signals.py
└── rectangle_demo/
    ├── rectangle.py
    └── demo.py

```
