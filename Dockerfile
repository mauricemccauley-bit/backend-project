FROM python:3.12-slim  

WORKDIR /app 

COPY requirements.txt . 

RUN pip install -r requirements.txt 

COPY . /app 

CMD ["gunicorn", "-b", "0.0.0.0:8000", "wsgi:app"] 
