## использовал
Flask 3.0
PostgreSQL 15
Bootstrap 5
Docker + Docker Compose

## как запустить:

### требования
- установленный Docker Desktop - https://www.docker.com/products/docker-desktop/

### шаги запуска
**1. запустить через Docker Compose используя терминал**
```bash
docker-compose up --build
```

**2. открыть в браузере и войти в систему**
http://localhost:5000 > http://localhost:5000/auth/login
http://localhost:5000/auth/setup - используйте эту страницу для регистрации нового админа, если он не был создан

логин - admin, пароль - admin
в будущем создать нового админа нельзя, поскольку это по сути и не нужно. однако далее в реализации финального продукта это допустимо.

### остановка (если требуется)
```bash
docker-compose down         # остановить
docker-compose down -v      # остановить + удалить данные БД
```