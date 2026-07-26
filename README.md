# ConnectFour AI

This project now includes a deployable Flask web version of your Connect Four game, based on the same adversarial-search idea as the reference repository you shared.

## Project Structure

- `app.py` - Flask web application and routes
- `player.py` - board helpers, AI player, and random player logic
- `wsgi.py` - production entry point for Gunicorn
- `render.yaml` - Render deployment config
- `templates/` - HTML pages
- `static/main.css` - styling for the browser game
- `main folder/code/ConnectFour.py` - your original Tkinter assignment version
- `main folder/code/Player.py` - your original AI implementation

## Local Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the web app:

```bash
python app.py
```

Then open `http://127.0.0.1:5000`.

Difficulty options in the web app:

- `easy` - shallow search plus frequent imperfect moves, so it is easier to beat
- `medium` - moderate search with occasional imperfect moves
- `hard` - deep search with no intentional random mistakes
- `random depth` - chooses a random search depth from 1 to 5 on each AI turn

## Render Deployment

This repo includes `render.yaml`, so you can deploy it on Render as a Python web service.

Start command used by Render:

```bash
gunicorn wsgi:app
```

## Original Desktop Version

If you still want to run the old Tkinter version locally:

```bash
python "main folder/code/ConnectFour.py" ai random
```
