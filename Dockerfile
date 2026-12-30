FROM python:3.12-slim
WORKDIR /app
COPY *.py *.nova ./
CMD ["python", "tests.py"]
