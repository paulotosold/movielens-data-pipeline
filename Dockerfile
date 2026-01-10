FROM python:3.13.5-slim

WORKDIR /work

COPY requirements.txt .

RUN pip install --upgrade pip
RUN pip install -r requirements.txt
