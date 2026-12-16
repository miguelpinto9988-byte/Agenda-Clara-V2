# Agenda Clara: iconografía con relieve

Trabajo sobre **3.15.10**. El Inicio, Tareas, Estudio, Calendario, la fecha,
la campana y Ajustes toman PNG de la **misma colección original de Mi día**.
El botón Más usa tres piezas recortadas del calendario violeta original.
Los PNG originales, de 256 × 256 px, se copian sin alterar los bytes ni
interpolar. Quedan intactos los cuatro indicadores del resumen, el ícono
vectorial de lanzamiento, WhatsApp, los cursos y los widgets. No cambia la
lógica de navegación, datos, alarmas ni integraciones.

- Local, desde una copia limpia: `bash updates/phase92/reconstruct_31510.sh`, luego
  `python3 updates/phase92/apply_iconography_3d.py`.
- Con dos árboles antes/después: `python3 updates/phase92/qa_iconography.py BASE AgendaClara`.
- Cinco PNG complementarios regenerables con Inkscape: `python3 updates/phase92/render_iconography.py`.
- El flujo de la rama reconstruye, compila con una clave temporal y prueba cinco pantallas
  en Android 15. No publica ni adjunta una APK oficial.
