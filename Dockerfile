FROM node:22-bookworm-slim AS frontend
WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 INKWELL_CLOUD=1
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend/ ./backend/
COPY database/schema.sql ./database/schema.sql
COPY run.py ./
COPY --from=frontend /build/dist ./frontend/dist
EXPOSE 10000
CMD ["python", "run.py"]
