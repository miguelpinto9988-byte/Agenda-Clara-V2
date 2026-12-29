#!/usr/bin/env python3
"""Capture the first full-screen review pass on a connected Android phone."""
from __future__ import annotations

import json
import os
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path

OUT = Path(os.environ.get("AGENDA_REVIEW_OUT") or (Path(os.environ.get("RUNNER_TEMP", ".")) / "agenda-usability-review"))
OUT.mkdir(parents=True, exist_ok=True)
PACKAGE = os.environ.get("AGENDA_REVIEW_PACKAGE", "pe.agendaclara.app.review")
ADB = os.environ.get("ADB", "adb")
checks: list[dict[str, object]] = []


def adb(*args: str) -> bytes:
    return subprocess.check_output((ADB, *args), timeout=45)


def snapshot() -> list[ET.Element]:
    for _ in range(5):
        try:
            adb("shell", "uiautomator", "dump", "/sdcard/agenda-review.xml")
            xml = adb("exec-out", "cat", "/sdcard/agenda-review.xml")
            (OUT / "ultima-ventana.xml").write_bytes(xml)
            return list(ET.fromstring(xml).iter("node"))
        except (ET.ParseError, subprocess.SubprocessError):
            time.sleep(0.8)
    raise AssertionError("No se pudo leer la jerarquía Android")


def labels(nodes: list[ET.Element]) -> str:
    return " ".join(
        " ".join(node.get(key, "") for key in ("text", "content-desc", "hint"))
        for node in nodes
    )


def find(nodes: list[ET.Element], word: str) -> ET.Element | None:
    wanted = word.casefold()
    for node in nodes:
        for key in ("text", "content-desc", "hint"):
            text = node.get(key, "").strip().casefold()
            if text == wanted or text.startswith(wanted + ",") or text.startswith(wanted + " ·"):
                return node
    return None


def tap(node: ET.Element) -> None:
    left, top, right, bottom = map(int, re.findall(r"\d+", node.get("bounds", "")))
    adb("shell", "input", "tap", str((left + right) // 2), str((top + bottom) // 2))


def wait(required: list[str]) -> list[ET.Element]:
    for _ in range(12):
        nodes = snapshot()
        current = labels(nodes).casefold()
        if all(term.casefold() in current for term in required):
            return nodes
        time.sleep(0.6)
    raise AssertionError(f"Faltan {required}; visibles: {labels(nodes)}")


def capture(filename: str, required: list[str]) -> None:
    nodes = wait(required)
    data = adb("exec-out", "screencap", "-p")
    assert data.startswith(bytes.fromhex("89504e470d0a1a0a")), filename
    (OUT / filename).write_bytes(data)
    checks.append({"capture": filename, "required": required, "visible": labels(nodes)})


def scroll_find(word: str, rounds: int = 12) -> ET.Element:
    size = adb("shell", "wm", "size").decode("utf-8", "replace")
    width, height = list(map(int, re.findall(r"\d+", size)))[-2:]
    for _ in range(rounds):
        nodes = snapshot()
        match = find(nodes, word)
        if match is not None:
            return match
        adb("shell", "input", "swipe", str(width // 2), str(int(height * .72)),
            str(width // 2), str(int(height * .34)), "420")
    raise AssertionError(f"No se encontró {word}; visibles: {labels(nodes)}")


def open_home() -> None:
    adb("shell", "am", "force-stop", PACKAGE)
    adb("shell", "am", "start", "-W", "-n", PACKAGE + "/.MainActivity")
    wait(["Inicio"])


def open_tab(name: str) -> None:
    nodes = snapshot()
    node = find(nodes, name + ", abrir pestaña")
    if node is None:
        node = find(nodes, name)
    assert node is not None, f"No se encontró la pestaña {name}: {labels(nodes)}"
    tap(node)
    wait([name])


def main() -> None:
    open_home()
    capture("01-inicio.png", ["Inicio"])
    open_tab("Tareas")
    capture("02-tareas.png", ["Tareas"])
    open_tab("Estudio")
    capture("03-estudio.png", ["Estudio"])
    open_tab("Calendario")
    capture("04-calendario.png", ["Calendario"])

    open_tab("Más")
    capture("05-mas.png", ["Más opciones", "Organización"])
    tap(scroll_find("Propuestas y notificaciones"))
    capture("06-propuestas.png", ["Propuestas"])

    open_home()
    open_tab("Más")
    tap(scroll_find("Gestionar categorías"))
    capture("07-categorias.png", ["categor"])

    open_home()
    open_tab("Más")
    tap(scroll_find("Mi horario de clases"))
    capture("08-horario.png", ["Horario"])

    open_home()
    open_tab("Más")
    tap(scroll_find("Calendarios conectados"))
    capture("09-calendarios-conectados.png", ["Calendario"])

    open_home()
    open_tab("Más")
    tap(scroll_find("Ajustes y privacidad"))
    capture("10-ajustes.png", ["Opciones"])

    open_home()
    open_tab("Más")
    tap(scroll_find("Hábitos"))
    capture("11-habitos.png", ["Hábitos", "Hoy"])

    open_home()
    open_tab("Más")
    tap(scroll_find("Listados"))
    capture("12-listados.png", ["Listados", "Nuevo listado"])

    open_home()
    tap(scroll_find("Nueva tarea"))
    capture("13-nueva-tarea.png", ["Nombre de la tarea", "Dictar por voz"])
    tap(scroll_find("Más opciones"))
    capture("14-opciones-tarea.png", ["Repetición del aviso", "Duración del evento"])

    open_home()
    tap(scroll_find("Nueva nota"))
    capture("15-nueva-nota.png", ["Título de la nota", "Dictar por voz"])
    tap(scroll_find("Apariencia de la nota"))
    capture("16-apariencia-nota.png", ["Personalizar nota", "Color de la nota", "Vista previa"])

    (OUT / "revision.json").write_text(
        json.dumps({"version": os.environ.get("AGENDA_REVIEW_VERSION", "3.15.15-review"), "checks": checks}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"PASS_UI: {len(checks)} capturas de pestañas, apartados y editores")


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        try:
            (OUT / "error.png").write_bytes(adb("exec-out", "screencap", "-p"))
            (OUT / "error.xml").write_bytes(adb("exec-out", "uiautomator", "dump", "/dev/tty"))
        except Exception:
            pass
        raise
