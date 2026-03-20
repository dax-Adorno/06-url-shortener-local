import sqlite3
import string
import random


DB_NAME = "shortener.db"
BASE_URL = "http://acortadordewebs.ly/"


def conectar_db() -> sqlite3.Connection:
    return sqlite3.connect(DB_NAME)


def crear_tabla() -> None:
    conexion = conectar_db()
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS links (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_url TEXT NOT NULL,
            short_code TEXT NOT NULL UNIQUE
        )
    """)

    conexion.commit()
    conexion.close()


def generar_codigo(longitud: int = 6) -> str:
    caracteres = string.ascii_letters + string.digits
    return "".join(random.choice(caracteres) for _ in range(longitud))


def codigo_existe(short_code: str) -> bool:
    conexion = conectar_db()
    cursor = conexion.cursor()

    cursor.execute("SELECT 1 FROM links WHERE short_code = ?", (short_code,))
    resultado = cursor.fetchone()

    conexion.close()
    return resultado is not None


def generar_codigo_unico() -> str:
    while True:
        codigo = generar_codigo()
        if not codigo_existe(codigo):
            return codigo


def buscar_codigo_por_url(original_url: str) -> str | None:
    conexion = conectar_db()
    cursor = conexion.cursor()

    cursor.execute(
        "SELECT short_code FROM links WHERE original_url = ?",
        (original_url,)
    )
    resultado = cursor.fetchone()

    conexion.close()

    if resultado:
        return resultado[0]
    return None


def acortar_url(original_url: str) -> tuple[str, bool]:
    codigo_existente = buscar_codigo_por_url(original_url)
    if codigo_existente:
        return BASE_URL + codigo_existente, False

    short_code = generar_codigo_unico()

    conexion = conectar_db()
    cursor = conexion.cursor()

    cursor.execute(
        "INSERT INTO links (original_url, short_code) VALUES (?, ?)",
        (original_url, short_code)
    )

    conexion.commit()
    conexion.close()

    return BASE_URL + short_code, True


def buscar_url_por_codigo(short_code: str) -> str | None:
    conexion = conectar_db()
    cursor = conexion.cursor()

    cursor.execute(
        "SELECT original_url FROM links WHERE short_code = ?",
        (short_code,)
    )
    resultado = cursor.fetchone()

    conexion.close()

    if resultado:
        return resultado[0]
    return None


def listar_links() -> None:
    conexion = conectar_db()
    cursor = conexion.cursor()

    cursor.execute("SELECT original_url, short_code FROM links ORDER BY id DESC")
    resultados = cursor.fetchall()

    conexion.close()

    if not resultados:
        print("\nNo hay enlaces guardados todavía.")
        return

    print("\n--- ENLACES GUARDADOS ---")
    for original_url, short_code in resultados:
        print(f"Original: {original_url}")
        print(f"Corta:    {BASE_URL}{short_code}")
        print("-" * 40)


def solicitar_url() -> str:
    while True:
        url = input("Ingresa la URL que deseas acortar: ").strip()
        if url.startswith("http://") or url.startswith("https://"):
            return url
        print("URL inválida. Debe comenzar con http:// o https://")


def menu() -> None:
    print("\n" + "=" * 45)
    print("         ACORTADOR LOCAL DE URLs")
    print("=" * 45)
    print("1. Acortar una URL")
    print("2. Buscar URL original por código")
    print("3. Listar enlaces guardados")
    print("4. Salir")


def main() -> None:
    crear_tabla()

    while True:
        menu()
        opcion = input("Elige una opción: ").strip()

        if opcion == "1":
            url = solicitar_url()
            url_corta, creada = acortar_url(url)

            if creada:
                print("\nURL acortada correctamente.")
            else:
                print("\nLa URL ya existía. Se recuperó el código corto guardado.")

            print("Short code generado (simulación local):")
            print(url_corta)
            print("\nNota: esta URL corta no es navegable en internet.")
            print("Debes usar la opción 2 del menú para recuperar la URL original.")

        elif opcion == "2":
            codigo = input("Ingresa el código corto: ").strip()
            url_original = buscar_url_por_codigo(codigo)

            if url_original:
                print("\nURL original encontrada:")
                print(url_original)
            else:
                print("\nNo se encontró ninguna URL con ese código.")

        elif opcion == "3":
            listar_links()

        elif opcion == "4":
            print("\nGracias por usar este proyecto.")
            print("Portfolio: https://dax-adorno.github.io/")
            break

        else:
            print("Opción inválida. Intenta nuevamente.")


if __name__ == "__main__":
    main()