import os


def env(name, default=None, cast=str):
    value = os.getenv(name, default)
    if value is None:
        raise RuntimeError(f"Missing required environment variable {name}")
    return cast(value)


def postgres_dsn():
    return (
        f"host={env('DB_HOST', 'localhost')} port={env('DB_PORT', '5432')} "
        f"dbname={env('POSTGRES_DB')} user={env('POSTGRES_USER')} password={env('POSTGRES_PASSWORD')}"
    )
