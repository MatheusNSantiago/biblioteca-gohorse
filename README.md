Para rodar o sistema, faça o build do docker usando esse comando:
```bash
docker build -t biblioteca-gohorse .
```

E depois inicie o container com o comando:
```language
docker run -p 8000:8000 -v "$(pwd)/biblioteca.db:/app/biblioteca.db" --name biblioteca-app biblioteca-gohorse
```
