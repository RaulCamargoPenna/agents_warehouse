# Agents Warehouse:

This project is focused on create agents defining providers, model, instructions and other features. The goal here is to create an Django based Backend to manage few agents that can help with products information, create product description, make sales analyzes, etc.

### To run this project:

By now only MariaDb is running on docker, to run you need to configure you .env using the .env.example format and have docker installed on you machine.

``` 
git clone https://github.com/RaulCamargoPenna/agents_warehouse.git
cd backend
uv sync
cd .. 
docker compose up -d
cd backend
.venv/scripts/activate
python manage.py migrate
python manage.py runserver
```