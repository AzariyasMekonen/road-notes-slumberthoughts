# Road Notes — slumberthoughts

Static travel-journal web container.

## Running Locally

```bash
python3 build.py
python3 serve.py
```

## Docker

```bash
docker build -t road-notes-slumberthoughts .
docker run -p 8080:8080 -e CHALLENGE_FLAG="AdwaCTF{example}" road-notes-slumberthoughts
```
