#!/usr/bin/env python3
"""Lanza la liberación del Bankai (animación + sonido). Se apaga en efectos.txt."""
import re, subprocess, sys, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import tema as J
import sonido

EFECTOS = J.CONF / "efectos.txt"

def opciones():
    if not EFECTOS.exists():
        EFECTOS.write_text("; Efectos del tema japonés: cambia si por no para apagarlos.\nanimacion = si\nsonido = si\n")
    op = dict(re.findall(r"^\s*(\w+)\s*=\s*(\w+)", EFECTOS.read_text(), re.M))
    return op.get("animacion", "si") != "no", op.get("sonido", "si") != "no"


CAPA = AQUI / "liberacion/shell.qml"


def ipc(*orden):
    return subprocess.run(["qs", "-p", str(CAPA), "ipc", "call", "bankai", *orden], capture_output=True, timeout=5).returncode == 0


def servir():
    """Deja la animación cargada y en espera (si no lo está ya)."""
    if ipc("estado"):
        return True
    sonido.crear_todos()
    if not (AQUI / "liberacion/config.json").exists():
        c = J.resolver(J.leer_colores())
        J.preparar_liberacion(c, J.poner_fondo(c))
    subprocess.run(["qs", "-n", "-d", "-p", str(CAPA)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(40):
        time.sleep(0.1)
        if ipc("estado"):
            return True
    return False


def parar():
    subprocess.run(["qs", "-p", str(CAPA), "kill"], capture_output=True)


def main():
    opciones()
    orden = sys.argv[1] if len(sys.argv) > 1 else "ver"
    if orden == "parar":
        parar()
    elif servir():
        if orden == "entrar":
            ipc("entrar")
        elif orden != "servir":
            ipc("liberar", "")


if __name__ == "__main__":
    main()
