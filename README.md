# Notes Planner

A simple notes app. Each note is called a "task". A task can have its own stages.

## What works now
* Create, see, edit and delete a task
* Tasks are saved after a restart
* Pick one of 6 colors for a task
* Pin a task so it stays at the top
* Checklist: add, tick, edit and remove items
* Links: add, open and remove links. Only http and https links are allowed.
* The card shows up to 4 checklist items and the link count

## How to run (Windows)
Run these in the app folder:

```
python -m venv .venv
.venv\Scripts\python -m pip install flask
.venv\Scripts\python app.py
```

Then open http://127.0.0.1:5000

The database file notes.db is made on the first run.

## Tools
* Python Flask
* SQLite
* HTML and JavaScript
* pytest (coming later)

## Coming next
* Stages and drag and drop
* Tests and GitHub Actions
* Images

Status : Step 4 is in progress 
