# Ronda 1 · Simplificación visual de Agenda Clara

La ronda parte de la APK oficial 3.15.14. Conserva el azul/violeta, los cinco destinos
de navegación y las funciones actuales. El primer pase compacta Inicio y los editores
de tareas/notas usando los parches de QA ya guardados en el repositorio.

La captura automatizada recorre Inicio, Tareas, Estudio, Calendario, Más, Conexiones,
Hábitos, Listados, creación de tarea, opciones avanzadas, creación de nota y apariencia
de nota. Comprueba textos de acceso principales y guarda capturas en el artefacto CI.

La build de revisión usa el identificador `pe.agendaclara.app.review`, como una app
separada. Permite instalarla junto a la Agenda Clara normal sin reemplazarla ni tocar sus
datos. CI construye el APK; las capturas se hacen en el teléfono conectado por ADB.

El resultado de esta ronda es una propuesta para revisión visual; una captura automatizada
no sustituye una prueba de usabilidad con una persona.
