# Agenda Clara: iconografía con relieve

Borrador de trabajo sobre **3.15.10**. Añade doce dibujos con piezas y colores separados:
cinco pestañas, símbolos de Más, cabecera y Estudio, en PNG RGBA de 512 × 512 px exportados directamente del vector.
El ícono original de lanzamiento queda intacto y vectorial. El PNG de WhatsApp se reutiliza tal cual. Se conservan los
dibujos de cursos y de widgets, los indicadores ya ilustrados y los controles de
accesibilidad. No cambia la lógica de navegación, datos, alarmas ni integraciones.

- Local, desde una copia limpia: `bash updates/phase92/reconstruct_31510.sh`, luego
  `python3 updates/phase92/apply_iconography_3d.py`.
- Con dos árboles antes/después: `python3 updates/phase92/qa_iconography.py BASE AgendaClara`.
- PNG regenerable con Inkscape: `python3 updates/phase92/render_iconography.py`.
- El flujo de la rama reconstruye, compila con una clave temporal y prueba cinco pantallas
  en Android 15. No publica ni adjunta una APK oficial.
