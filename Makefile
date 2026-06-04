simulate:
	python3 -m app.worker

api:
	uvicorn app.main:app --host 0.0.0.0 --port 8000

test:
	python3 -m unittest discover -s tests -v
