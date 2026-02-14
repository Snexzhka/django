FROM python:3.12

ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN pip install --upgrade pip "poetry==2.3.2"
RUN poetry config virtualenvs.create false --local

COPY pyproject.toml poetry.lock* ./
RUN poetry install --no-root
RUN pip install gunicorn


COPY mysite .

#CMD ["python", "manage.py", "runserver"]

CMD ["gunicorn", "mysite.wsgi:application", "--bind", "0.0.0.0:8080"]