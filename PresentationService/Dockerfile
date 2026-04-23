FROM python:3.9-slim
WORKDIR /app
RUN pip config set global.index-url https://mirrors.aliyun.com/pypi/simple/
RUN pip install flask requests
COPY app.py .
CMD ["python", "app.py"]