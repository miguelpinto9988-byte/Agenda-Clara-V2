# Rediseño de los cinco widgets

Desde la raíz del repositorio, en un árbol limpio y con Pillow instalado:

```bash
bash updates/phase92/reconstruct_31510.sh
bash updates/phase94/apply_design.sh
```

La receta compartida instala la iconografía aprobada y los cinco widgets. Horario y evaluaciones recorre los cursos de hoy y abre listas separadas de tareas y evaluaciones. El flujo de compilación de main usa esta misma receta. La actividad con datos de ejemplo se añade aparte solo para el emulador de pruebas; no forma parte de la compilación normal.
