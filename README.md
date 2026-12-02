A Flask-based backend application built with Python. This project is used to practice API development, database management, and application configuration.   



## Running with Docker Compose

1. Make sure Docker Desktop is installed and running.
2. Open a terminal in the project folder.
3. Run this command to build and start the application:

   ```bash
   docker compose up --build
   ```

4. This starts the Flask application and the PostgreSQL database.
5. The application connects to the database using the DATABASE_URL in the Compose file. The database hostname is db.
6. Once everything is running, open http://localhost:8000 to access the application.

To stop the application, press Ctrl + C or run:

```bash
docker compose down
```

The database uses a volume named db_data to save its data when the containers are stopped.
